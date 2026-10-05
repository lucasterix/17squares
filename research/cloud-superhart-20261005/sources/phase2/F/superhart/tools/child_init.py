"""Tiefen-Test: Kinder einer Teilung eines Regel-CG-Zustands mit Vererbung (F/schranke, 01.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/child_init.py STATE_PARENT --split I DIM CUT --k K [--all] [--tbudget S] [--rss_gb G]
Kind k: Klassen = tbnb.split_children_tied(Elternklassen, (I, DIM, CUT))[k] (Produktionsregel, Knotenreihenfolge).
Orbitsystem: Basis + vererbte Punkt- und Regel-Bahnen des Elternzustands; Standard nur die aktiven (Gewicht > 1e-9,
wie INHERIT_ACTIVE), --all alle.  Zeilen: alle Elternzeilen, je Drehung jeder passenden Kindklasse zugeordnet (gültige
Zeilen), dazu 120 Zufallszeilen je Klasse (wie tbnb).  run_capped bis zur Konvergenz (eps_split=None).
Ergebnis: Zeile 'RESULT {...}' und Zustand state/<fam>_<kind-id>_I0.pkl (Format wie restore_root/rulecg) für weitere
PR-Runden mit rulecg.py.
"""
import os, sys, json, time, pickle, argparse, resource
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np
from rulecg import watchdog


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('state'); ap.add_argument('--split', nargs=3, required=True); ap.add_argument('--k', type=int, required=True)
    ap.add_argument('--all', action='store_true'); ap.add_argument('--tbudget', type=float, default=7200)
    ap.add_argument('--rss_gb', type=float, default=3.0)
    a = ap.parse_args()
    watchdog(a.rss_gb, 'child')
    t0 = time.time(); c0 = time.process_time()
    import tbnb, sysbuild
    from tied_lp import TiedCappedLP
    from capped_lp import run_capped
    st = pickle.load(open(a.state, 'rb'))
    meta = st['meta']; fam = meta['fam']
    rundir = os.path.join(SDIR, 'data', 'tbnb_' + fam)
    tbnb.init_worker(rundir)
    spl = (int(a.split[0]), a.split[1], a.split[2])
    kids = tbnb.split_children_tied(st['classes'], spl)
    classes = kids[a.k]
    cid = '%s.%d' % (meta['id'], a.k)
    order = sorted(range(len(classes)), key=lambda i: -classes[i]['n'])
    width = st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]; need = fcs[0]['n']
    # vererbte Bahnen
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    w = np.asarray(st['vertex']['w']); nb = len(tbnb.G['S'].orbits)
    assert len(w) == nb + len(pts) + len(rules)
    if a.all:
        pk = pts; rk = rules
    else:
        pk = [o for j, o in enumerate(pts) if w[nb + j] > 1e-9]
        rk = [r for j, r in enumerate(rules) if w[nb + len(pts) + j] > 1e-9]
    S, rob, reg = sysbuild.build_system(tbnb.G['S'], pk, rk)
    lp = TiedCappedLP(S, tbnb.LF, fcs, cap=float(os.environ.get('CAP', '120')), wmax=float(os.environ.get('WMAX', '2')))
    fbo = [tbnb.fbox(classes[i]) for i in order]
    seen = set(); batch = []
    for (ci0, p0, b0) in st['placements']:
        for p in tbnb.rot_points(p0):
            for j, i in enumerate(order):
                if tbnb.contains(classes[i], fbo[j], p):
                    bb, th = tbnb._b_of(fcs[j], p[2])
                    if bb is None:
                        continue
                    key = (j, round(float(p[0]), 12), round(float(p[1]), 12), round(float(th), 12))
                    if key not in seen:
                        seen.add(key); batch.append((j, (float(p[0]), float(p[1]), float(th)), float(bb)))
    nwarm = len(batch)
    rng = np.random.default_rng(len(cid) + nwarm)
    for j, fc in enumerate(fcs):
        box = fc['box']
        for _ in range(120):
            iv = fc['intervals'][rng.integers(len(fc['intervals']))]; r = iv['rf']
            x0, x1, y0, y1 = max(r, box[0]), min(tbnb.LF - r, box[1]), max(r, box[2]), min(tbnb.LF - r, box[3])
            if x0 <= x1 and y0 <= y1:
                batch.append((j, (rng.uniform(x0, x1), rng.uniform(y0, y1), iv['theta']), iv['b']))
    lp.add_rows(batch)
    M_first = lp.solve()
    status, M, info = run_capped(lp, need, maxit=int(os.environ.get('NODE_MAXIT', '400')), eps_split=None, t_budget=a.tbudget,
                                 verbose=True, every=5, cap_rows=2000, stall_it=8, purge_min=int(os.environ.get('PURGE_MIN', '12000')))
    sol = lp.h.getSolution(); lam = float(abs(sol.row_dual[0]))
    rec = dict(fam=fam, id=cid, parent=meta['id'], split=list(spl), k=a.k,
               classes=[(c['name'], c['n']) for c in classes], need=need, inherited_points=len(pk), inherited_rules=len(rk),
               warm_rows=nwarm, M_first=M_first, status=status, M=M, gap=M - need, it=info.get('it'), surplus=info.get('surplus'),
               rows_end=lp.nrows, lam=lam)
    try:
        class SW: pass
        sw = SW(); sw.S = S; sw.L = tbnb.LF
        W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
        gam = [tbnb.class_min_tied(fc, W, 1, sw) for fc in fcs]
        cw = float(lp.S.cost @ lp.w)
        rec['UB'] = (cw - sum(fc['n'] * g for fc, g in zip(fcs[1:], gam[1:]))) / gam[0] if gam[0] > 0 else None
    except Exception as e:
        rec['UB_error'] = repr(e)
    meta2 = dict(meta); meta2.update(id=cid, need=need, parent=meta['id'])
    new_state = dict(meta=meta2, classes=classes, order=order, width=width, fcs=[dict(n=fc['n'], box=fc['box']) for fc in fcs],
                     placements=list(lp.placements),
                     vertex=dict(M=M, mu=lp.mu.copy(), w=lp.w.copy(), G=lp.G.copy(), status=lp.status, lam=lam),
                     cg_orbits=pk, new_points=[], rules=rk, nbase=st['nbase'], hist=[dict(rec)])
    out = os.path.join(SDIR, 'state', '%s_%s_I0.pkl' % (fam, cid))
    pickle.dump(new_state, open(out, 'wb'))
    rec.update(state_out=out, wall=round(time.time() - t0, 1), cpu=round(time.process_time() - c0, 1),
               rss_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1e9 if sys.platform == "darwin" else 1e6), 2))
    print('RESULT ' + json.dumps(rec), flush=True)


if __name__ == '__main__':
    main()
