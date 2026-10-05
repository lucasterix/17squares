"""Eine Runde Spaltengenerierung an einer Wurzel (F/schranke, 01.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/rulecg.py STATE_IN TAG --variant G|P|PR [--npts N] [--nrules R] [--screen]
                                              [--dual vertex|central] [--tbudget S] [--rss_gb 4.5]
Varianten (gleiches Spaltenbudget):
  G  : Produktions-Pricing (tbnb_cg.price_points, Gitter 0,01), npts Punkte          – Kontrolle der Grenze
  P  : exakte Punkt-Bepreisung (pricing.price_points_exact), npts Punkte             – Kontrolle „Gitterartefakt“
  PR : exakte Punkte (npts) + 2-aus-3-Regeln (nrules)                                – Kandidat A
Ablauf: Bepreisen auf der Dualen des Eingangszustands -> exakte Prüfung der reduzierten Kosten mit dem neuen
OrbitSystem auf den Stützzeilen (rc < -1e-4) -> expand()-Prüfung der Regel-Bahnen -> LP mit Stützzeilen + 25 %
-> M_first (untere Schranke der Runde).  --screen: hier Ende.  Sonst run_capped bis zur Konvergenz, dann neuer
Zustand state/<fam>_<id>_<TAG>.pkl (Basis für die nächste Runde).
"""
import os, sys, json, time, pickle, argparse, threading, subprocess, resource
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np


def watchdog(limit_gb, tag):
    pid = os.getpid()

    def run():
        while True:
            time.sleep(10)
            try:
                rss = int(subprocess.run(['ps', '-o', 'rss=', '-p', str(pid)], capture_output=True, text=True).stdout.strip()) / 1e6
            except Exception:
                continue
            if rss > limit_gb:
                print('WATCHDOG: RSS %.2f GB > %.2f GB, Abbruch (%s)' % (rss, limit_gb, tag), flush=True)
                os._exit(3)
    threading.Thread(target=run, daemon=True).start()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('state'); ap.add_argument('tag')
    ap.add_argument('--variant', required=True, choices=['G', 'P', 'PR'])
    ap.add_argument('--npts', type=int, default=300); ap.add_argument('--nrules', type=int, default=300)
    ap.add_argument('--screen', action='store_true'); ap.add_argument('--dual', default='vertex')
    ap.add_argument('--tbudget', type=float, default=7200); ap.add_argument('--rss_gb', type=float, default=4.5)
    ap.add_argument('--keep', type=float, default=0.25)
    ap.add_argument('--pricing', default='v1', choices=['v1', 'v2'])   # v2: 3 Paare je Anker, Dedup 0,005, 3R verbessern
    a = ap.parse_args()
    watchdog(a.rss_gb, a.tag)
    t0 = time.time(); c0 = time.process_time()
    import tbnb, tbnb_cg, pricing, geomlib as gl, rule_orbits as ro, sysbuild
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    from scipy.spatial import cKDTree
    st = pickle.load(open(a.state, 'rb'))
    meta = st['meta']; fam, nid = meta['fam'], meta['id']
    rundir = os.path.join(SDIR, 'data', 'tbnb_' + fam)
    tbnb.init_worker(rundir)
    classes, order, width = st['classes'], st['order'], st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]; need = fcs[0]['n']
    pl = st['placements']; dual = st[a.dual]; mu = np.asarray(dual['mu']); lam = float(st['vertex'].get('lam', 0.0))
    pts_old = [o for o in st['cg_orbits']] + list(st.get('new_points', []))
    rules_old = list(st.get('rules', []))
    hist = list(st.get('hist', []))
    rec = dict(fam=fam, id=nid, tag=a.tag, variant=a.variant, dual=a.dual, pricing=a.pricing, M_in=float(st['vertex']['M']), gap_in=float(st['vertex']['M']) - need,
               lam=lam, n_points_in=len(pts_old), n_rules_in=len(rules_old))
    # --- Bepreisung
    tp = time.time()
    Q = gl.symmetrize(pl, mu); tree = cKDTree(Q[:, :2])
    S_cur, rob_cur, reg_cur = sysbuild.build_system(tbnb.G['S'], pts_old, [r for r in rules_old])
    existing = set(reg_cur.pts)
    new_pts = []; new_rules = []
    if a.variant == 'G':
        n = min(len(pl), len(mu))
        cands, covmax, ncand = tbnb_cg.price_points(pl[:n], mu[:n], a.npts, float(os.environ.get('CG_MINDIST', '0.03')))
        rec.update(cov_max_grid=covmax, n_cand=ncand)
    else:
        cands, covmax, ncand = pricing.price_points_exact(pl, mu, Q, tree, lam, a.npts)
        rec.update(cov_max_grid1e3=covmax, n_cand=ncand, depth_top=[round(c[2], 4) for c in cands[:5]])
    taken = set()
    for x, y, v in cands:
        X, Y = ro.native(x, y); orb = ro.d4_points(X, Y)
        if any(p in existing or p in taken for p in orb):
            continue
        taken.update(orb); new_pts.append([list(p) for p in orb])
    if a.variant == 'PR':
        C4, g4 = gl.coverage_grid(pl, mu, 1169)
        if a.pricing == 'v2':
            trip, ncan, best0 = pricing.price_triples(Q, tree, C4, g4, lam, a.nrules, improve_top=3 * a.nrules, top_pairs=3, dedup=0.005)
        else:
            trip, ncan, best0 = pricing.price_triples(Q, tree, C4, g4, lam, a.nrules)
        keys = set(ro.canon_key(r['spec']) for r in rob_cur)
        for r in trip:
            sp = ro.spec_from_float(r)
            if sp is None:
                continue
            k = ro.canon_key(sp)
            if k in keys:
                continue
            if any(tuple(p) in existing for p in sp['native']):
                continue
            keys.add(k); new_rules.append(sp)
            if len(new_rules) >= 3 * a.nrules:
                break
        rec.update(n_triple_anchors=ncan, triple_best_raw=best0, triple_best=trip[0]['mass'] if trip else 0.0, n_triples=len(trip))
    rec['t_price'] = round(time.time() - tp, 1)
    # --- neues System, exakte reduzierte Kosten auf den Stützzeilen
    S_new, rob_new, reg_new = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules)
    if rob_new:
        ro.validate_with_expand(rob_new)
    K_old = len(S_cur.orbits); K_new = len(S_new.orbits)
    acc = np.zeros(K_new)
    sup = np.nonzero(mu > 1e-9)[0]
    for r in sup:
        ci, p, b = pl[r]
        idx, vals = S_new.row_sparse(p, b)
        acc[idx] += mu[r] * vals
    rc = S_new.cost * (1 + lam) - acc
    npo = len(new_pts); nro = len(new_rules)
    # Spaltenindizes: Basis + alte Punkte | neue Punkte | alte Regeln | neue Regeln
    nb = len(tbnb.G['S'].orbits); i_np = nb + len(pts_old); i_ro = i_np + npo; i_nr = i_ro + len(rules_old)
    rc_pts = rc[i_np:i_np + npo]; rc_rules = rc[i_nr:i_nr + nro]
    keep_p = np.argsort(rc_pts)[:a.npts]; keep_p = [int(i) for i in keep_p if rc_pts[i] < -1e-4]
    keep_r = np.argsort(rc_rules)[:a.nrules]; keep_r = [int(i) for i in keep_r if rc_rules[i] < -1e-4]
    rec.update(n_new_points=len(keep_p), n_new_rules=len(keep_r),
               rc_pts_min=float(rc_pts.min()) if npo else 0.0, rc_rules_min=float(rc_rules.min()) if nro else 0.0)
    new_pts = [new_pts[i] for i in sorted(keep_p)]; new_rules = [new_rules[i] for i in sorted(keep_r)]
    del S_cur
    S_new, rob_new, reg_new = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules)
    if rob_new:
        rec['expand_budget_units'] = ro.validate_with_expand(rob_new)
    # --- LP: Stützzeilen + keep-Anteil der übrigen
    rng = np.random.default_rng(len(pl))
    # Zustände aus einem am Budget gestoppten LP haben mehr Zeilen als Duale (Zeilen nach dem letzten Solve): solche
    # Zeilen nur per Zufallsauswahl (wie tbnb)
    mthr = 1e-6 * max(1.0, float(mu.max()) if len(mu) else 1.0)
    rows = [pl[r] for r in range(len(pl)) if (r < len(mu) and mu[r] > mthr) or rng.random() < a.keep]
    lp = TiedCappedLP(S_new, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    lp.add_rows(rows)
    tf = time.time(); M_first = lp.solve()
    rec.update(rows_start=len(rows), M_first=M_first, gap_first=M_first - need, t_first=round(time.time() - tf, 1))
    print('FIRST ' + json.dumps(rec), flush=True)
    if a.screen:
        rec.update(wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
                   rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
        print('RESULT ' + json.dumps(rec), flush=True)
        return
    # --- volle Runde
    tr = time.time()
    status, M, info = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                 verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
    sol = lp.h.getSolution(); lam2 = float(abs(sol.row_dual[0]))
    j_np = nb + len(pts_old); j_r = j_np + len(new_pts); n_r = len(rules_old) + len(new_rules)
    rec.update(status=status, M=M, gap=M - need, it=info.get('it'), rows_end=lp.nrows, t_lp=round(time.time() - tr, 1),
               active_new_points=int((lp.w[j_np:j_r] > 0).sum()), active_rules=int((lp.w[j_r:j_r + n_r] > 0).sum()),
               active_new_rules=int((lp.w[j_r + len(rules_old):j_r + n_r] > 0).sum()), lam_out=lam2)
    if status == 'excluded':
        rec['surplus'] = info.get('surplus')
    # obere Schranke aus vollen Klassenminima (Float)
    try:
        class SW: pass
        sw = SW(); sw.S = S_new; sw.L = tbnb.LF
        W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
        gam = [tbnb.class_min_tied(fc, W, 1, sw) for fc in fcs]
        cw = float(lp.S.cost @ lp.w)
        rec['UB'] = (cw - sum(fc['n'] * g for fc, g in zip(fcs[1:], gam[1:]))) / gam[0] if gam[0] > 0 else None
        rec['Gamma0'] = gam[0]
    except Exception as e:
        rec['UB_error'] = repr(e)
    hist.append({k: v for k, v in rec.items()})
    new_state = dict(meta=meta, classes=classes, order=order, width=width, fcs=st['fcs'], placements=list(lp.placements),
                     vertex=dict(M=M, mu=lp.mu.copy(), w=lp.w.copy(), G=lp.G.copy(), status=lp.status, lam=lam2),
                     cg_orbits=st['cg_orbits'], new_points=list(st.get('new_points', [])) + new_pts,
                     rules=rules_old + new_rules, nbase=st['nbase'], hist=hist)
    out = os.path.join(os.environ.get('NODE_INIT_OUTDIR') or os.path.join(SDIR, 'state'), '%s_%s_%s.pkl' % (fam, nid, a.tag))
    pickle.dump(new_state, open(out, 'wb'))
    rec.update(state_out=out, wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
               rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
