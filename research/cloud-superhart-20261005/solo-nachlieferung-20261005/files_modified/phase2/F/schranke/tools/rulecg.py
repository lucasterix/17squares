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
    if os.environ.get('RR_COMPACT', '0') == '1':
        # Verdichtung (03.10.2026): inaktive CG-Punkte und Regeln (w = 0) vor der Runde entfernen; die Basis bleibt das exakte
        # Präfix.  Mit Bibliotheks-Import (RR_IMPORT) kommen gebrauchte Spalten über den Vorfilter zurück.  Gültigkeit
        # unberührt (Spalten mit Gewicht 0 tragen nichts bei).
        _w = np.asarray(st['vertex']['w']); _nb = st['nbase']
        _P = list(st['cg_orbits']) + list(st.get('new_points', [])); _R = list(st.get('rules', []))
        _keep = _w > 0
        _rct = os.environ.get('RR_COMPACT_RC')
        if _rct:
            # RR_COMPACT_RC (04.10.2026, 02:19): auch Spalten mit w = 0, aber rc < RR_COMPACT_RC unter der gespeicherten Dualen
            # behalten (Messung f9_c3 r.1 PR13L: 313 Spalten mit w > 0, aber 374 mit w = 0 und rc < 0, 1 367 mit rc < 0.02;
            # das Rundenende nach einer Auffrischung prüft die rc nicht mehr).  Sie kommen nur in die Auffrischungsmenge.
            tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
            _S0, _, _ = sysbuild.build_system(tbnb.G['S'], _P, _R)
            _mu0 = np.asarray(st['vertex']['mu']); _pl0 = st['placements']; _acc = np.zeros(len(_S0.orbits))
            for _r in np.nonzero(_mu0 > 1e-9)[0]:
                if _r < len(_pl0):
                    _ci, _p, _b = _pl0[_r]; _ix, _vv = _S0.row_sparse(_p, _b); _acc[_ix] += _mu0[_r] * _vv
            _rc0 = _S0.cost * (1 + float(st['vertex'].get('lam', 0.0))) - _acc
            _add = np.nonzero((~_keep) & (_rc0[:len(_w)] < float(_rct)))[0]
            _cm = int(os.environ.get('RR_COMPACT_MAX', '0'))   # 04.10. 07:28: höchstens _cm Spalten mit w = 0 (kleinste rc)
            if _cm > 0 and len(_add) > _cm:                    # (große Importe: sonst 17 000 von 27 700 Spalten)
                _add = _add[np.argsort(_rc0[_add])[:_cm]]
            _keep = _keep.copy(); _keep[_add] = True
            del _S0
        _jp = [j for j in range(len(_P)) if _keep[_nb + j]]; _jr = [j for j in range(len(_R)) if _keep[_nb + len(_P) + j]]
        st = dict(st); st['vertex'] = dict(st['vertex'])
        st['cg_orbits'] = [_P[j] for j in _jp]; st['new_points'] = []; st['rules'] = [_R[j] for j in _jr]
        st['vertex']['w'] = np.concatenate([_w[:_nb], _w[_nb + np.asarray(_jp, dtype=np.int64)] if _jp else np.zeros(0),
                                            _w[_nb + len(_P) + np.asarray(_jr, dtype=np.int64)] if _jr else np.zeros(0)])
        print('Verdichtung: Punkte %d -> %d, Regeln %d -> %d' % (len(_P), len(_jp), len(_R), len(_jr)), flush=True)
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
        if os.environ.get('PR_CLUSTER', '0') == '1':
            # Bündel um die Maxima (Ausweichen um Splitterbreite verhindern; tools/evasion_probe.py)
            extra = pricing.cluster_points(Q, tree, cands, lam, maxper=int(os.environ.get('PR_CLUSTER_PER', '4')),
                                           total=int(os.environ.get('PR_CLUSTER_MAX', str(3 * a.npts))))
            rec.update(n_cluster=len(extra))
            cands = list(cands) + extra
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
    if os.environ.get('RR_IMPORT'):
        # Spalten-Import (03.10.2026): Punkt- und Regel-Bahnen eines Zustands derselben Familie (gleiche Basis, gleiches
        # natives Gitter) als zusätzliche Kandidaten; behalten werden wie bei der Bepreisung nur die mit rc < 0
        npi = nri = 0; nsc_p = nsc_r = 0
        keys2 = set(ro.canon_key(r['spec']) for r in rob_cur) | set(ro.canon_key(sp) for sp in new_rules)
        thr_imp = float(os.environ.get('RR_IMPORT_THR', '1.0'))      # Vorfilter: nur Spalten mit Tiefe/Masse > thr·(1+lam)
        for fimp in os.environ['RR_IMPORT'].split(','):
            imp = pickle.load(open(fimp, 'rb'))
            # gleiche Basis für alle Familien (tbnb.init_worker: kopt.scaled_system(LF), unabhängig vom Rundir), gleiches natives Gitter
            P = [o for o in list(imp['cg_orbits']) + list(imp.get('new_points', []))]
            if P and os.environ.get('RR_IMPORT_SCREEN', '1') == '1':
                # geometrischer Vorfilter mit der symmetrisierten Dualen: rc < 0 genau dann, wenn Tiefe > 1 + lam
                xy = np.array([ro.t_units(*orb[0]) for orb in P])
                dep = pricing.depth_at(Q, tree, xy)
                P = [o for o, d in zip(P, dep) if d > thr_imp * (1 + lam)]
                nsc_p += len(P)
            for orb in P:
                o = [tuple(int(v) for v in p) for p in orb]
                if any(p in existing or p in taken for p in o):
                    continue
                taken.update(o); new_pts.append([list(p) for p in o]); npi += 1
            R = list(imp.get('rules', []))
            if R and os.environ.get('RR_IMPORT_SCREEN', '1') == '1':
                keepR = []
                for sp in R:
                    S3 = np.array([ro.t_units(*pp) for pp in sp['native']])
                    c3 = S3.mean(0); rr = 0.5 * 1.4142135623730951 + float(np.max(np.hypot(*(S3 - c3).T))) + 1e-9
                    near = tree.query_ball_point(c3, rr)
                    if not near:
                        continue
                    near = np.array(near); Cm = gl.contains(Q[near], S3)
                    if sp['kind'] == 'mask':
                        fired = np.zeros(len(near), bool)
                        for mk in sp['masks']:
                            sel = [b_ for b_ in range(len(S3)) if (mk >> b_) & 1]
                            fired |= Cm[:, sel].all(1)
                        bud = 1
                    else:
                        co = np.asarray(sp['coeffs'], float)
                        fired = (Cm * co[None, :]).sum(1) >= sp['k'] - 1e-9
                        bud = int(sum(sp['coeffs']) // sp['k'])
                    if float(Q[near, 4][fired].sum()) > thr_imp * bud * (1 + lam):
                        keepR.append(sp)
                R = keepR; nsc_r += len(R)
            for sp in R:
                k = ro.canon_key(sp)
                if k in keys2 or any(tuple(p) in existing for p in sp['native']):
                    continue
                keys2.add(k); new_rules.append(sp); nri += 1
        rec.update(import_from=os.environ['RR_IMPORT'].split(','), import_points=npi, import_rules=nri, import_screened=[nsc_p, nsc_r])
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
    keep_p = np.argsort(rc_pts)[:int(os.environ.get('PR_NPTS_KEEP', str(a.npts)))]; keep_p = [int(i) for i in keep_p if rc_pts[i] < -1e-4]
    keep_r = np.argsort(rc_rules)[:int(os.environ.get('PR_NRULES_KEEP', str(a.nrules)))]; keep_r = [int(i) for i in keep_r if rc_rules[i] < -1e-4]
    rec.update(n_new_points=len(keep_p), n_new_rules=len(keep_r),
               rc_pts_min=float(rc_pts.min()) if npo else 0.0, rc_rules_min=float(rc_rules.min()) if nro else 0.0)
    new_pts = [new_pts[i] for i in sorted(keep_p)]; new_rules = [new_rules[i] for i in sorted(keep_r)]
    # Spaltenpool (RR_POOL=1, 03.10.2026): das LP dieser Runde enthält nur die alten Spalten mit w > 0 im Eingangszustand
    # oder negativen reduzierten Kosten unter der Eingangsdualen, dazu alle neuen.  Die übrigen alten Spalten bleiben im
    # Zustand (Gewicht 0); Zustandsformat, Export und exakte Prüfer sind unverändert.
    keep_cols = None
    if os.environ.get('RR_POOL', '0') == '1':
        K0 = len(S_cur.orbits); w_in = np.asarray(st['vertex']['w'])
        acc0 = np.zeros(K0)
        for r in sup:
            ci, p, b = pl[r]
            idx, vals = S_cur.row_sparse(p, b)
            acc0[idx] += mu[r] * vals
        rc0 = S_cur.cost * (1 + lam) - acc0
        win = w_in[:K0] if len(w_in) >= K0 else np.concatenate([w_in, np.zeros(K0 - len(w_in))])
        actm = (win > 0) | (rc0 < -1e-6)
        nx = int(os.environ.get('RR_POOL_EXTRA', '0'))      # zusätzlich die nx inaktiven Spalten mit kleinsten rc
        if nx > 0:
            ina = np.nonzero(~actm)[0]
            actm[ina[np.argsort(rc0[ina])[:nx]]] = True
        if os.environ.get('RR_POOL_BASE', '0') == '1':     # Basisbahnen immer vollständig
            actm[:nb] = True
        act0 = np.nonzero(actm)[0]
        n_np_new = len(new_pts); n_pt_old_end = nb + len(pts_old)
        keep_cols = [int(i) if i < n_pt_old_end else int(i) + n_np_new for i in act0]
        keep_cols += list(range(n_pt_old_end, n_pt_old_end + n_np_new))
        keep_cols += list(range(K0 + n_np_new, K0 + n_np_new + len(new_rules)))
        rec.update(pool_old_active=int(len(act0)), pool_old_total=int(K0), pool_rc_neg=int((rc0 < -1e-6).sum()))
    if keep_cols is None:
        del S_cur
    S_new, rob_new, reg_new = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules, keep=keep_cols)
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
    if keep_cols is not None:
        # Pool-Schließung: alte Spalten außerhalb des Pools mit negativen reduzierten Kosten unter der neuen Dualen
        # nachladen, neu aufbauen und lösen, bis keine mehr fehlt (höchstens RR_POOL_PASSES Durchgänge)
        n_np_new = len(new_pts); n_pt_old_end = nb + len(pts_old); K0 = len(S_cur.orbits)
        to_new = lambda i: int(i) if i < n_pt_old_end else int(i) + n_np_new
        kset = set(keep_cols)
        inpool = np.array([to_new(i) in kset for i in range(K0)])
        lam1 = float(abs(lp.h.getSolution().row_dual[0]))
        added = []
        for ps in range(int(os.environ.get('RR_POOL_PASSES', '3'))):
            mu1 = lp.mu; acc1 = np.zeros(K0)
            for r in np.nonzero(mu1 > 1e-9)[0]:
                ci, p, b = lp.placements[r]
                idx, vals = S_cur.row_sparse(p, b)
                acc1[idx] += mu1[r] * vals
            rc1 = S_cur.cost * (1 + lam1) - acc1
            neg = np.nonzero((~inpool) & (rc1 < -1e-6))[0]
            if len(neg) == 0:
                break
            inpool[neg] = True; added.append(int(len(neg)))
            keep_cols = sorted(kset | set(to_new(i) for i in neg)); kset = set(keep_cols)
            rows_now = list(lp.placements)
            del lp
            S_new, rob_new, reg_new = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules, keep=keep_cols)
            lp = TiedCappedLP(S_new, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
            lp.add_rows(rows_now)
            M_first = lp.solve(); lam1 = float(abs(lp.h.getSolution().row_dual[0]))
        rec.update(pool_added=added, pool_cols=len(keep_cols))
        if os.environ.get('RR_POOL_SHRINK', '0') == '1':
            # nach dem ersten Lösen nur die Spalten mit w > 0 behalten (Optimum unverändert, kleineres LP für die
            # Neu-Separation); fehlende alte Spalten holt die Prüfung am Rundenende zurück, fehlende neue der Import der
            # nächsten Runde
            act = sorted(set(int(S_new.full_index[i]) for i in range(lp.K) if lp.w[i] > 0))
            if len(act) < 0.8 * len(keep_cols):
                n_before = len(keep_cols); keep_cols = act; kset = set(keep_cols)
                inpool = np.array([to_new(i) in kset for i in range(K0)])
                rows_now = list(lp.placements)
                del lp
                S_new, rob_new, reg_new = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules, keep=keep_cols)
                lp = TiedCappedLP(S_new, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
                lp.add_rows(rows_now)
                M_first2 = lp.solve()
                rec.update(pool_shrink=[n_before, len(keep_cols)], M_first_shrink=M_first2)
                print('  Pool verkleinert: %d -> %d Spalten, M %.6f -> %.6f' % (n_before, len(keep_cols), M_first, M_first2), flush=True)
    rec.update(rows_start=len(rows), M_first=M_first, gap_first=M_first - need, t_first=round(time.time() - tf, 1))
    print('FIRST ' + json.dumps(rec), flush=True)
    if a.screen:
        rec.update(wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
                   rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
        print('RESULT ' + json.dumps(rec), flush=True)
        return
    # --- volle Runde
    tr = time.time()
    refresh_it = int(os.environ.get('RR_REFRESH_IT', '0'))
    if keep_cols is not None and refresh_it > 0:
        # Auffrischung während der Runde (03.10.2026): run_capped in Abschnitten von RR_REFRESH_IT Iterationen; danach die
        # reduzierten Kosten ALLER Spalten dieser Runde (alt + neu, volles System S_all) unter der aktuellen Dualen; fehlende
        # mit rc < -RR_POOL_RC_MIN werden nachgeladen (Neuaufbau mit allen Zeilen).  Ende: Ausschluss, Zeitbudget, NODE_MAXIT
        # oder konvergiert/flach ohne fehlende Spalten.  Gültigkeit unberührt (jede Spaltenwahl ergibt ein gültiges w).
        import pool_lp
        S_all, _, _ = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules)
        refreshes = []; it_tot = 0; maxit_all = int(os.environ.get('NODE_MAXIT', '400'))
        rcmin = float(os.environ.get('RR_POOL_RC_MIN', '0.02'))
        status, M, info = 'budget', M_first, dict(it=0)
        mode = 'chunk'     # chunk: Abschnitte von refresh_it Iterationen; full: bis zur Konvergenz (Schrittweiten 16, 4, 1)
        n_degen = 0        # 04.10. 23:00: Auffrischungen in Folge mit M exakt auf need (entartet)
        n_near = 0         # 05.10. 16:10: Abschnitte, die flach in der toten Zone endeten (run_capped NEAR_FLAT)
        while True:
            t_left = a.tbudget - (time.time() - tr)
            if t_left <= 60:
                status = 'budget'; break
            mi = refresh_it if mode == 'chunk' else max(1, maxit_all - it_tot)
            status, M, info = run_capped(lp, need, maxit=mi, eps_split=None, t_budget=t_left, verbose=True, every=5,
                                         cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
            it_tot += info.get('it') or 0
            if status == 'excluded' or info.get('stopped') or info.get('zero_stuck'):   # RR_STOP_FILE / RR_ZERO_STOP: Runde beenden, Zustand sichern
                break
            chunk_done = mode == 'chunk' and status == 'budget' and (info.get('it') or 0) >= refresh_it and time.time() - tr < a.tbudget - 60
            rc_all = pool_lp.reduced_costs(lp, S_all)
            inp = np.zeros(len(S_all.orbits), bool); inp[np.asarray(keep_cols, dtype=np.int64)] = True
            neg = np.nonzero((~inp) & (rc_all < -rcmin))[0]
            _mx = int(os.environ.get('RR_REFRESH_MAXADD', '0'))     # 04.10. 04:16: höchstens die _mx Spalten mit kleinstem rc
            if _mx > 0 and len(neg) > _mx:                          # (große Importe: sonst +12 000 Spalten nach It. 8)
                neg = neg[np.argsort(rc_all[neg])[:_mx]]
            if len(neg):
                # beim ohnehin nötigen Neuaufbau: Spalten im LP mit w = 0 und klar positiven reduzierten Kosten weglassen
                drop_rc = float(os.environ.get('RR_DROP_RC', '0.3'))
                wfull = pool_lp.full_w(lp.S, lp.w)
                drop = set(int(i) for i in keep_cols if wfull[i] <= 0 and rc_all[i] > drop_rc)
                keep_cols = sorted((set(keep_cols) - drop) | set(int(i) for i in neg))
                _lm = int(os.environ.get('RR_LP_MAXCOLS', '0'))   # 04.10. 10:58: harte Obergrenze der LP-Spalten
                if _lm > 0 and len(keep_cols) > _lm:              # (w > 0 immer, Rest nach kleinstem rc; Rest bleibt in S_all)
                    _kc = np.asarray(keep_cols, dtype=np.int64)
                    _pos = _kc[wfull[_kc] > 0] if len(wfull) >= len(S_all.orbits) else _kc[:0]
                    _oth = np.setdiff1d(_kc, _pos)
                    _oth = _oth[np.argsort(rc_all[_oth])[:max(0, _lm - len(_pos))]]
                    keep_cols = sorted(set(_pos.tolist()) | set(_oth.tolist()))
                # nur Stützzeilen und fast bindende Zeilen mitnehmen (Schlupf < RR_ROW_SLACK); weit entfernte Zeilen kommen bei
                # Bedarf über die Separation zurück.  Hält das LP klein (sonst Simplex-Zeitgrenze bei > 10 000 Zeilen)
                rs = float(os.environ.get('RR_ROW_SLACK', '0.05'))
                mu_r = np.asarray(lp.mu); rv = np.asarray(lp.rowval)
                rows_now = [pl_ for r_, pl_ in enumerate(lp.placements)
                            if r_ >= min(len(mu_r), len(rv)) or mu_r[r_] > 1e-9 or rv[r_] - lp.margin < rs]
                del lp
                S_new = pool_lp.reduced_system(S_all, keep_cols)
                lp = TiedCappedLP(S_new, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
                lp.add_rows(rows_now)
                M_re = lp.solve()
                refreshes.append(dict(it=it_tot, added=int(len(neg)), dropped=len(drop), rc_min=float(rc_all[neg].min()), M_before=float(M), M_after=float(M_re)))
                print('  Auffrischung nach It. %d: +%d / -%d Spalten (rc min %.4f), M %.5f -> %.5f, Spalten %d, Zeilen %d' % (
                    it_tot, len(neg), len(drop), float(rc_all[neg].min()), M, M_re, len(keep_cols), len(rows_now)), flush=True)
                # kleine Auffrischung (M ändert sich kaum): weiter bis zur Konvergenz statt in Abschnitten (sonst endet die
                # Runde nie, weil fast immer ein paar Spalten nachkommen)
                # 04.10. 23:00 (Übernahme): exakt entartet (M = need bei RR_DEGEN_STOP Auffrischungen in Folge) -> Rundenende;
                # Anlass f9_c4 r.0.5.3.0 PR1: 400 Iterationen bei M = 5,00000 über 13 Auffrischungen (17 CPU-min ohne Wirkung).
                # Nur Suche; Ausschluss weiter nur über true_check und die exakte Prüfung
                _st = float(os.environ.get('SAT_TOL', '1e-6'))
                n_degen = n_degen + 1 if (abs(M - need) < _st and abs(M_re - need) < _st) else 0
                if n_degen >= int(os.environ.get('RR_DEGEN_STOP', '2')):
                    print('  entartet: M = need bei %d Auffrischungen in Folge, Rundenende' % n_degen, flush=True)
                    status = 'not_excluded'; M = M_re
                    break
                # 05.10. 16:10 (Übernahme): Abschnitt endete flach in der toten Zone (run_capped NEAR_FLAT) -> nach RR_NEAR_STOP solchen
                # Abschnitten Rundenende (der Treiber rundet weiter oder teilt).  Anlass f10_c3 r.0.4.3.2 PR2: nach jeder Auffrischung
                # sinkt M um 0,0005-0,005 (weniger Zeilen) und steigt mit den Schnitten wieder auf 5,0000-5,0013.  Nur Suche
                n_near += 1 if info.get('near_flat') else 0
                if n_near >= int(os.environ.get('RR_NEAR_STOP', '3')):
                    print('  %d Abschnitte flach in der toten Zone (M %.5f -> %.5f), Rundenende' % (n_near, M, M_re), flush=True)
                    status = 'not_excluded'; M = M_re; rec['near_stop'] = n_near
                    break
                mode = 'full' if abs(M - M_re) < float(os.environ.get('RR_REFRESH_DM', '0.002')) else 'chunk'
                M = M_re
                if it_tot >= maxit_all:
                    break
                if info.get('round_flat') and M >= need + float(os.environ.get('ROUND_FLAT_MARGIN', '0.005')):
                    # flache Runde über der Grenze: nach dieser einen Auffrischung beenden (die nächste Runde importiert neu)
                    status = 'not_excluded'
                    break
                continue
            if chunk_done and it_tot < maxit_all:
                mode = 'full'          # keine fehlenden Spalten: jetzt bis zur Konvergenz (oder flach/Budget)
                continue
            break
        info = dict(info, it=it_tot)
        rec.update(refreshes=refreshes, pool_cols_end=len(keep_cols))
        del S_cur, S_all
    else:
        status, M, info = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                     verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
    if keep_cols is not None and refresh_it <= 0:
        # Pool-Schließung am Rundenende (RR_POOL): ohne Ausschluss die alten Spalten außerhalb des Pools gegen die Duale am
        # Ende prüfen; fehlen welche (rc < 0), nachladen, mit allen Zeilen neu aufbauen und weiterrechnen (höchstens
        # RR_POOL_RESTARTS mal).  Ausschluss braucht das nicht (jede Einschränkung der Spalten bleibt gültig).
        restarts = []
        while status != 'excluded' and len(restarts) < int(os.environ.get('RR_POOL_RESTARTS', '1')):
            sol = lp.h.getSolution(); lam1 = float(abs(sol.row_dual[0])); mu1 = lp.mu; acc1 = np.zeros(K0)
            for r in np.nonzero(mu1 > 1e-9)[0]:
                ci, p, b = lp.placements[r]
                idx, vals = S_cur.row_sparse(p, b)
                acc1[idx] += mu1[r] * vals
            rc1 = S_cur.cost * (1 + lam1) - acc1
            neg = np.nonzero((~inpool) & (rc1 < -1e-6))[0]
            if len(neg) == 0 or float(rc1[neg].min()) > -float(os.environ.get('RR_POOL_RC_MIN', '0.02')):
                break
            inpool[neg] = True
            keep_cols = sorted(set(keep_cols) | set(to_new(i) for i in neg))
            rows_now = list(lp.placements); t_left = a.tbudget - (time.time() - tr)
            print('  Pool: %d Spalten nachgeladen (rc min %.4f), Neustart mit %d Zeilen' % (len(neg), float(rc1[neg].min()), len(rows_now)), flush=True)
            del lp
            S_new, rob_new, reg_new = sysbuild.build_system(tbnb.G['S'], pts_old + new_pts, rules_old + new_rules, keep=keep_cols)
            lp = TiedCappedLP(S_new, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
            lp.add_rows(rows_now)
            M_re = lp.solve()
            restarts.append(dict(added=int(len(neg)), M_before=float(M), M_restart=float(M_re)))
            if t_left <= 60:
                status, M, info = 'budget', M_re, dict(it=info.get('it'))
                break
            status, M, info2 = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=t_left,
                                          verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
            info = dict(info2, it=(info.get('it') or 0) + (info2.get('it') or 0))
        rec.update(pool_restarts=restarts, pool_cols_end=len(keep_cols))
        del S_cur
    sol = lp.h.getSolution(); lam2 = float(abs(sol.row_dual[0]))
    j_np = nb + len(pts_old); j_r = j_np + len(new_pts); n_r = len(rules_old) + len(new_rules)
    if keep_cols is not None:
        w_out = np.zeros(S_new.K_full); w_out[S_new.full_index] = lp.w
    else:
        w_out = lp.w.copy()
    rec.update(status=status, M=M, gap=M - need, it=info.get('it'), rows_end=lp.nrows, t_lp=round(time.time() - tr, 1),
               active_new_points=int((w_out[j_np:j_r] > 0).sum()), active_rules=int((w_out[j_r:j_r + n_r] > 0).sum()),
               active_new_rules=int((w_out[j_r + len(rules_old):j_r + n_r] > 0).sum()), lam_out=lam2, lp_cols=int(lp.K))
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
                     vertex=dict(M=M, mu=lp.mu.copy(), w=w_out, G=lp.G.copy(), status=lp.status, lam=lam2),
                     cg_orbits=st['cg_orbits'], new_points=list(st.get('new_points', [])) + new_pts,
                     rules=rules_old + new_rules, nbase=st['nbase'], hist=hist)
    out = os.path.join(os.environ.get('NODE_INIT_OUTDIR') or os.path.join(SDIR, 'state'), '%s_%s_%s.pkl' % (fam, nid, a.tag))
    pickle.dump(new_state, open(out, 'wb'))
    rec.update(state_out=out, wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
               rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
