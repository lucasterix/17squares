"""HiGHS-Optionen gegen Lösezeit am realistischen Runden-LP (F/schranke, 04.10.2026).  NUMERISCH, nur Messung.

LP wie nach einer Auffrischung: Spalten mit w > 0 oder rc < 0.05 unter der gespeicherten Dualen, alle Zeilen des Zustands
außer 3 x NADD zurückgehaltenen Stützzeilen.  Je Variante (HIGHS_OPTS-Zeichenkette): kaltes Lösen, dann 3 warme
Wiederlösungen nach Zugabe von je NADD zurückgehaltenen Zeilen.  CPU je Schritt, Simplex-Iterationen, M.
usage: source env.sh; python3 tools/lp_speed2.py STATE.pkl NADD VARIANTE [VARIANTE ...]   (VARIANTE z. B. "-" oder
       "simplex_dual_edge_weight_strategy=1")
"""
import os, sys, time, pickle
import numpy as np
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'code')); sys.path.insert(0, os.path.join(SDIR, 'tools'))


def main():
    src, nadd, variants = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    import tbnb, sysbuild, pool_lp
    from tied_lp import TiedCappedLP
    st = pickle.load(open(src, 'rb'))
    tbnb.init_worker(os.path.join(SDIR, 'data', 'tbnb_' + st['meta']['fam']))
    classes, order, width = st['classes'], st['order'], st['width']
    fcs = [tbnb.fclass(classes[i], width) for i in order]
    pts = list(st['cg_orbits']) + list(st.get('new_points', [])); rules = list(st.get('rules', []))
    S_all, _, _ = sysbuild.build_system(tbnb.G['S'], pts, rules)
    w = np.asarray(st['vertex']['w']); mu = np.asarray(st['vertex']['mu']); lam = float(st['vertex'].get('lam', 0.0))
    P = list(st['placements'])
    acc = np.zeros(len(S_all.orbits))
    for r in np.nonzero(mu > 1e-9)[0]:
        ci, p, b = P[r]; ix, vv = S_all.row_sparse(p, b); acc[ix] += mu[r] * vv
    rc = S_all.cost * (1 + lam) - acc
    kmax = int(os.environ.get('KEEP_MAX', '0'))
    cand = np.nonzero((w > 0) | (rc[:len(w)] < 0.05))[0]
    if kmax and len(cand) > kmax:          # w > 0 immer, Rest nach kleinstem rc (wie ein Runden-LP)
        pos = cand[w[cand] > 0]; rest = cand[w[cand] <= 0]
        cand = np.concatenate([pos, rest[np.argsort(rc[rest])[:max(0, kmax - len(pos))]]])
    keep = sorted(set(cand.tolist()))
    S = pool_lp.reduced_system(S_all, keep)
    sup = np.nonzero(mu > 1e-9)[0]
    rng = np.random.default_rng(7)
    held = rng.choice(sup, size=min(3 * nadd, len(sup)), replace=False); hs = set(held.tolist())
    base = [P[i] for i in range(len(P)) if i not in hs]
    print('Spalten %d (von %d), Zeilen %d + 3 x %d' % (len(keep), len(S_all.orbits), len(base), nadd), flush=True)
    for var in variants:
        os.environ['HIGHS_OPTS'] = '' if var == '-' else var
        lp = TiedCappedLP(S, tbnb.LF, fcs, cap=120.0, wmax=2.0)
        lp.add_rows(base)
        c0 = time.process_time(); M = lp.solve(); tc = time.process_time() - c0
        out = ['%s: kalt %.1f s M %.6f' % (var, tc, M)]
        for k in range(3):
            lp.add_rows([P[i] for i in held[k * nadd:(k + 1) * nadd]])
            c0 = time.process_time(); M = lp.solve(); tw = time.process_time() - c0
            out.append('warm %.1f s (%d It.) M %.6f' % (tw, lp.h.getInfo().simplex_iteration_count, M))
        print(' | '.join(out), flush=True)
        del lp


if __name__ == '__main__':
    main()
