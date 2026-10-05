"""Lokaler Hüllentest der Dualpackung (F/schranke, 03.10.2026).  NUMERISCH, nur lesend.

Frage: Liegt die D4-symmetrisierte Dualpackung mu, eingeschränkt auf die Lagen in einem Fenster, in der konvexen Hülle
der lokalen Packungen (unabhängige Mengen des Konfliktgraphen „Kerne überlappen“)?  Jede gültige lokale Ungleichung
(Cliquen, ungerade Kreise, beliebige Rangungleichungen, also alles, was Regeln auf Sites im Fenster ausdrücken können)
gilt für diese Hülle.  Test: gewichtete fraktionale Färbung
    chi = min Σ_I lam_I  s.t.  Σ_{I ∋ p} lam_I >= mu_p,  lam >= 0   (I unabhängig),
Spaltengenerierung mit MIP-Bepreisung (max Σ_{p∈I} pi_p).  mu liegt genau dann in der Hülle (nach unten abgeschlossen),
wenn chi <= 1.  chi - 1 misst die größte lokale Verletzung; daneben die größte Punkttiefe im Fenster (Gitter 0,002),
also der Anteil, den Punkt-Sites allein schon sehen.
usage: python3 tools/local_hull.py STATE.pkl [--rad 0.7] [--step 0.6] [--minmass 1e-4] [--maxn 450]
"""
import os, sys, math, pickle, argparse, time
import numpy as np
from scipy.spatial import cKDTree
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
import geomlib as gl
import highspy


def mwis(nodes_w, edges, tlim=60.0):
    n = len(nodes_w)
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('threads', 1)
    h.setOptionValue('time_limit', tlim); h.setOptionValue('mip_rel_gap', 1e-6)
    inf = highspy.kHighsInf
    h.addVars(n, np.zeros(n), np.ones(n))
    h.changeColsIntegrality(n, np.arange(n, dtype=np.int32), np.full(n, highspy.HighsVarType.kInteger))
    h.changeColsCost(n, np.arange(n, dtype=np.int32), -np.asarray(nodes_w, float))
    for a, b in edges:
        h.addRow(-inf, 1.0, 2, np.array([a, b], np.int32), np.ones(2))
    h.run()
    x = np.array(h.getSolution().col_value)
    return -h.getInfo().objective_function_value, np.nonzero(x > 0.5)[0], h.modelStatusToString(h.getModelStatus())


def frac_color(mu, edges, maxit=400, tol=1e-6):
    n = len(mu)
    nbr = [set() for _ in range(n)]
    for a, b in edges:
        nbr[a].add(b); nbr[b].add(a)
    # Start: gierige unabhängige Mengen, die jede Lage überdecken
    cols = []
    order = np.argsort(-mu)
    left = set(range(n))
    while left:
        I = []; blocked = set()
        for p in order:
            if p in left and p not in blocked:
                I.append(p); blocked |= nbr[p]
        cols.append(I); left -= set(I)
    val = None
    for it in range(maxit):
        m = highspy.Highs(); m.setOptionValue('output_flag', False); m.setOptionValue('threads', 1)
        inf = highspy.kHighsInf
        K = len(cols)
        m.addVars(K, np.zeros(K), np.full(K, inf))
        m.changeColsCost(K, np.arange(K, dtype=np.int32), np.ones(K))
        memb = [[] for _ in range(n)]
        for k, I in enumerate(cols):
            for p in I:
                memb[p].append(k)
        for p in range(n):
            m.addRow(float(mu[p]), inf, len(memb[p]), np.array(memb[p], np.int32), np.ones(len(memb[p])))
        m.run()
        val = m.getInfo().objective_function_value
        pi = np.array(m.getSolution().row_dual)
        pv, I, stt = mwis(pi, edges)
        if pv <= 1 + tol:
            return val, it, 'konvergiert'
        cols.append(list(I))
    return val, maxit, 'maxit'


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--rad', type=float, default=0.7)
    ap.add_argument('--step', type=float, default=0.6); ap.add_argument('--minmass', type=float, default=1e-4)
    ap.add_argument('--maxn', type=int, default=450)
    a = ap.parse_args()
    t0 = time.time()
    st = pickle.load(open(a.state, 'rb'))
    Q = gl.symmetrize(st['placements'], np.asarray(st['vertex']['mu']))
    Q = Q[Q[:, 4] >= a.minmass]
    tree = cKDTree(Q[:, :2])
    T = gl.T
    print('Zustand %s: M %.5f, Lagen (sym., Masse >= %g) %d' % (os.path.basename(a.state), st['vertex']['M'], a.minmass, len(Q)), flush=True)
    res = []
    cs = np.arange(a.rad, T / 2 + 1e-9, a.step)
    for cx in cs:
        for cy in cs:
            if cy > cx + 1e-9:        # Fundamentalbereich der D4-Symmetrie (Dualpackung ist symmetrisiert)
                continue
            idx = np.array(tree.query_ball_point((cx, cy), a.rad))
            if len(idx) < 3:
                continue
            if len(idx) > a.maxn:
                idx = idx[np.argsort(-Q[idx, 4])[:a.maxn]]
            P = Q[idx]
            # Konflikte: Kerne überlappen (Trennachsen-Überlappung > 1e-9)
            n = len(P); edges = []
            I, J = np.triu_indices(n, 1)
            close = np.hypot(P[I, 0] - P[J, 0], P[I, 1] - P[J, 1]) < 2 * 0.5 * math.sqrt(2) + 1e-9
            I, J = I[close], J[close]
            pen = gl.penetration(P[I], P[J])
            sel = pen > 1e-9
            edges = list(zip(I[sel].tolist(), J[sel].tolist()))
            chi, it, how = frac_color(P[:, 4], edges)
            # größte Punkttiefe im Fenster (Gitter 0,002 um die schwersten Überlappungen ist teuer; hier Gitter 0,01)
            # größte Punkttiefe (alle Lagen, nicht nur die im Fenster) auf dem Gitter 0,004 im Fenster
            g = np.arange(cx - a.rad, cx + a.rad, 0.004)
            G = np.stack(np.meshgrid(g, np.arange(cy - a.rad, cy + a.rad, 0.004), indexing='ij'), -1).reshape(-1, 2)
            G = G[np.hypot(G[:, 0] - cx, G[:, 1] - cy) <= a.rad]
            near = np.array(tree.query_ball_point((cx, cy), a.rad + 0.75))
            dep = 0.0
            for k0 in range(0, len(G), 4000):
                Gk = G[k0:k0 + 4000]
                dep = max(dep, float((Q[near, 4][:, None] * gl.contains(Q[near], Gk)).sum(0).max()))
            res.append((chi, cx, cy, n, len(edges), dep, it, how))
            print('  Fenster (%.2f, %.2f): Lagen %4d, Konflikte %6d, chi %.4f (%s, %d It.), max. Punkttiefe %.4f  [%.0f s]' % (
                cx, cy, n, len(edges), chi, how, it, dep, time.time() - t0), flush=True)
    res.sort(reverse=True)
    print('größte lokale Verletzungen: ' + ', '.join('(%.2f,%.2f) chi %.4f tiefe %.4f' % (r[1], r[2], r[0], r[5]) for r in res[:8]))


if __name__ == '__main__':
    main()
