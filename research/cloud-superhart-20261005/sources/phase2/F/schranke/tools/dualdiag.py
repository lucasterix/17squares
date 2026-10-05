"""A0: Diagnose der Dualpackung einer rekonstruierten Wurzel (F/schranke, 01.10.2026).  NUMERISCH.

usage: source env.sh; python3 tools/dualdiag.py state/<fam>_<id>_s0.pkl [vertex|central]
Kennzahlen (alle über die D4-symmetrisierte Stütze, Kerne mit Halbseite b am Mittelwinkel):
 1. Splitter: Konfliktpaare gewichtet mit dem Massenprodukt; Anteil mit Eindringtiefe < 0,002/0,01/0,05;
    Masse auf Paaren, die als Einheitsquadrate, nicht aber als Kerne überlappen.
 2. Punkt-Tiefe: Gitter h = 0,01 (Produktions-Pricing), 0,004, 0,002, 0,001; lokale Verfeinerung (h = 1e-4) um die
    200 besten 0,001-Zellen.
 3. Cliquen (gierig ab den 300 schwersten Lagen) für Kern-Schrumpfung eps in {0, 1e-3, 5e-3, 1e-2}; gemeinsamer
    Punkt per LP.
 4. 2-aus-3-Regeln: Tripelsuche über lokale Überdeckungsmaxima (Gitter 0,004).
 5. (für B) Masse je (Wandabstand, Neigung).
"""
import os, sys, json, time, pickle, math
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
import numpy as np
from scipy.spatial import cKDTree
import geomlib as gl


def main():
    path = sys.argv[1]; which = sys.argv[2] if len(sys.argv) > 2 else 'vertex'
    st = pickle.load(open(path, 'rb'))
    meta = st['meta']; pl = st['placements']; mu = st[which]['mu']; lam = st['vertex'].get('lam', 0.0)
    t0 = time.time(); R = dict(fam=meta['fam'], id=meta['id'], dual=which, M=st[which]['M'], gap=st[which]['M'] - meta['need'], lam=lam)
    Q = gl.symmetrize(pl, mu)
    R['support_rows'] = int((np.asarray(mu) > 1e-9).sum()); R['sym_poses'] = len(Q); R['mass'] = float(Q[:, 4].sum())
    tree = cKDTree(Q[:, :2])
    # 1. Splitter
    pairs = np.array(sorted(tree.query_pairs(math.sqrt(2) + 1e-9)))
    A = Q[pairs[:, 0]]; B = Q[pairs[:, 1]]; w = A[:, 4] * B[:, 4]
    pc = gl.penetration(A, B); pu = gl.penetration(A, B, half=0.5)
    conf = pc > 0
    R['pairs'] = len(pairs); R['conf_pairs'] = int(conf.sum())
    R['sliver_share'] = {str(t): float((w * conf * (pc < t)).sum() / (w * conf).sum()) for t in (0.002, 0.01, 0.05)}
    R['unit_not_core_mass'] = float((w * (pu > 0) * (~conf)).sum()); R['core_conf_mass'] = float((w * conf).sum())
    R['unit_not_core_share'] = R['unit_not_core_mass'] / max(1e-12, R['unit_not_core_mass'] + R['core_conf_mass'])
    print('1 Splitter', json.dumps({k: R[k] for k in ('pairs', 'conf_pairs', 'sliver_share', 'unit_not_core_share')}), round(time.time() - t0, 1), flush=True)
    # 2. Punkt-Tiefe
    R['cov'] = {}
    for N in (468, 1169, 2338, 4675):
        C, g = gl.coverage_grid(pl, mu, N)
        R['cov'][str(N)] = float(C.max())
        if N == 4675:
            o = np.argsort(-C, axis=None)[:200]
            cen = np.array([[g[i], g[j]] for i, j in zip(*np.unravel_index(o, C.shape))])
            ref = gl.refine_max(Q, tree, cen, 0.0012, 1e-4)
            R['cov_refined'] = float(max(d for d, _ in ref))
            R['cov_area_gt105'] = float((C > 1.05).mean())
        if N == 1169:
            C4, g4 = C, g
        del C
    print('2 Tiefe', json.dumps({'cov': R['cov'], 'cov_refined': R['cov_refined']}), round(time.time() - t0, 1), flush=True)
    # 3. Cliquen
    order = np.argsort(-Q[:, 4])
    nbr = tree.query_ball_point(Q[:, :2], math.sqrt(2) + 1e-9)
    R['cliques'] = {}
    for eps in (0.0, 1e-3, 5e-3, 1e-2):
        cache = {}

        def conflicts_of(i, eps=eps):
            if i not in cache:
                J = np.array([j for j in nbr[i] if j != i])
                cache[i] = J[gl.penetration(np.repeat(Q[i:i + 1], len(J), 0), Q[J], shrink=eps) > 1e-12].tolist() if len(J) else []
            return cache[i]
        masses = []; nocommon = 0; best_nc = 0.0
        for s in order[:300]:
            Cq = gl.greedy_clique(Q, int(s), nbr, conflicts_of)
            m = float(Q[Cq, 4].sum()); masses.append(m)
            dep = gl.common_depth(Q, Cq, shrink=eps)
            if dep is None or dep <= 1e-9:
                nocommon += 1; best_nc = max(best_nc, m)
        R['cliques'][str(eps)] = dict(max=max(masses), median=float(np.median(masses)), share_gt105=float(np.mean(np.array(masses) > 1.05)),
                                      no_common=nocommon, max_no_common=best_nc)
        print('3 Cliquen eps=%g' % eps, json.dumps(R['cliques'][str(eps)]), round(time.time() - t0, 1), flush=True)
    # 4. 2-aus-3-Regeln
    cand = gl.local_max_points(C4, g4, 0.9, 0.03, 1500)
    best = gl.triple_search(Q, tree, cand)
    vals = np.array([b[0] for b in best]) if best else np.zeros(1)
    R['triples'] = dict(n_cand=len(cand), best=float(vals.max()), n_gt105=int((vals > 1.05).sum()), n_gt115=int((vals > 1.15).sum()),
                        top_sum_viol=float(np.sort(np.maximum(vals - 1 - lam, 0))[::-1][:300].sum()))
    R['triples_top'] = [[round(v, 4), [round(float(z), 4) for z in cand[a]], [round(float(z), 4) for z in cand[b]],
                         [round(float(z), 4) for z in cand[c]]] for v, a, b, c in best[:10]]
    print('4 Tripel', json.dumps(R['triples']), round(time.time() - t0, 1), flush=True)
    # 5. Masse nach Wandabstand und Neigung (für B)
    d = np.minimum(np.minimum(Q[:, 0], Q[:, 1]), np.minimum(gl.T - Q[:, 0], gl.T - Q[:, 1]))
    tilt = np.degrees(np.abs(Q[:, 2])); tilt = np.minimum(tilt % 90, 90 - tilt % 90)
    dbins = [0, 0.8, 1.5, 9]; tb = np.arange(0, 50, 5)
    H, _, _ = np.histogram2d(d, tilt, bins=[dbins, tb], weights=Q[:, 4])
    R['mass_wall_tilt'] = dict(dbins=dbins, tbins=tb.tolist(), H=np.round(H, 4).tolist())
    R['secs'] = round(time.time() - t0, 1)
    out = os.path.join(SDIR, 'runs', 'diag_%s_%s_%s.json' % (meta['fam'], meta['id'], which))
    json.dump(R, open(out, 'w'), indent=1)
    print('RESULT ' + json.dumps({k: v for k, v in R.items() if k not in ('triples_top', 'mass_wall_tilt')}), flush=True)


if __name__ == '__main__':
    main()
