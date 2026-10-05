"""Diagnose (F/schranke, 03.10.2026): wie viel D4-symmetrisierte Dualmasse fangen allgemeine Regeln auf 4–6 Sites
(maximale Schnittfamilien, Budget 1; k-aus-n-Schwellen, Budget floor(n/k)) gegenüber den 2-aus-3-Regeln der
Bepreisung?  NUMERISCH, nur lesend.

usage: source env.sh; python3 tools/rule_probe.py STATE.pkl [--ntrip 100] [--rad 1.0]
Gültigkeit der Regeltypen: Kerne einer Packung sind disjunkt, also liegt jede Site in höchstens einem Kern.  Eine
Familie U von Site-Teilmengen, die eine Ober-Menge ist und aus jedem Komplementpaar genau eine Menge enthält, ist
schneidend (A, B in U disjunkt => B ⊆ A^c => A^c in U, Widerspruch); also feuern höchstens ein Kern (Budget 1).
"""
import os, sys, math, pickle, argparse, time
import numpy as np
from scipy.spatial import cKDTree
SDIR = os.environ['S']
sys.path.insert(0, os.path.join(SDIR, 'tools'))
import geomlib as gl
import pricing


def maximal_intersecting_families(n):
    """alle Ober-Mengen U ⊆ 2^[n] mit genau einer Menge je Komplementpaar (= maximale schneidende Familien).
    Rückgabe: bool-Matrix [Familien, 2^n]."""
    full = (1 << n) - 1
    sup = [[B for B in range(1 << n) if B & A == A] for A in range(1 << n)]
    out = []

    def assign(val, A, v):
        """val[A] = v mit Fortpflanzung; None bei Widerspruch"""
        val = val.copy()
        stack = [(A, v)]
        while stack:
            X, x = stack.pop()
            if val[X] == x:
                continue
            if val[X] != -1:
                return None
            val[X] = x
            if x == 1:
                for B in sup[X]:
                    if val[B] != 1:
                        stack.append((B, 1))
                stack.append((full ^ X, 0))
            else:
                stack.append((full ^ X, 1))
                for B in range(1 << n):
                    if B & X == B and val[B] != 0:
                        stack.append((B, 0))
        return val

    order = sorted(range(1 << n), key=lambda A: (bin(A).count('1'), A))

    def rec(val):
        for A in order:
            if val[A] == -1:
                for v in (1, 0):
                    nv = assign(val, A, v)
                    if nv is not None:
                        rec(nv)
                return
        out.append(val == 1)

    v0 = np.full(1 << n, -1, dtype=np.int8)
    v0 = assign(v0, 0, 0)          # leere Menge nie
    rec(v0)
    return np.array(out, dtype=bool)


def minimal_masks(fam_row, n):
    U = [A for A in range(1 << n) if fam_row[A]]
    return [A for A in U if not any(B != A and B & A == B for B in U)]


def trace_mass(Q, tree, S, rad_extra):
    c = S.mean(0); r = 0.5 * math.sqrt(2) + float(np.max(np.hypot(*(S - c).T))) + 1e-9
    near = tree.query_ball_point(c, r)
    m = np.zeros(1 << len(S))
    if not near:
        return m
    near = np.array(near)
    Cm = gl.contains(Q[near], S)
    idx = (Cm * (1 << np.arange(len(S)))[None, :]).sum(1)
    np.add.at(m, idx, Q[near, 4])
    return m


def thr_tables(n):
    """uniforme k-aus-n-Schwellen mit Budget >= 2: (k, budget, bool[2^n])"""
    pc = np.array([bin(A).count('1') for A in range(1 << n)])
    return [(k, n // k, pc >= k) for k in range(1, n + 1) if n // k >= 2 and k >= 2]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('--ntrip', type=int, default=100)
    ap.add_argument('--rad', type=float, default=1.0); ap.add_argument('--pool', type=int, default=60)
    a = ap.parse_args()
    t0 = time.time()
    st = pickle.load(open(a.state, 'rb'))
    pl = st['placements']; mu = np.asarray(st['vertex']['mu']); lam = float(st['vertex'].get('lam', 0.0))
    Q = gl.symmetrize(pl, mu); tree = cKDTree(Q[:, :2])
    print('Zustand %s: M %.5f, Stützzeilen %d, symmetrisiert %d, lam %.3g' % (os.path.basename(a.state), st['vertex']['M'],
                                                                             int((mu > 1e-9).sum()), len(Q), lam))
    FAM = {n: maximal_intersecting_families(n) for n in (3, 4, 5, 6)}
    print('maximale Schnittfamilien: ' + ', '.join('n=%d: %d' % (n, len(F)) for n, F in FAM.items()), '(%.0f s)' % (time.time() - t0))
    FAMf = {n: F.astype(float) for n, F in FAM.items()}
    THR = {n: thr_tables(n) for n in (4, 5, 6)}
    C4, g4 = gl.coverage_grid(pl, mu, 1169)
    cand = gl.local_max_points(C4, g4, 0.85, 0.03, 2000)
    best = gl.triple_search(Q, tree, cand, fund_only=True)
    ct = cKDTree(cand)
    print('Kandidaten %d, Tripel %d, bestes Tripel %.4f (%.0f s)' % (len(cand), len(best), best[0][0], time.time() - t0))
    res = []
    seen = []
    for v, ia, ib, ic in best:
        if len(res) >= a.ntrip:
            break
        S = cand[[ia, ib, ic]].copy(); cen = S.mean(0)
        if any(np.hypot(*(cen - q)) < 0.01 for q in seen):
            continue
        seen.append(cen)
        m3 = trace_mass(Q, tree, S, 0)
        f3 = float((FAMf[3] @ m3).max())
        rec = dict(m3=f3, tri=v)
        pool = [j for j in ct.query_ball_point(cen, a.rad) if j not in (ia, ib, ic)]
        pool = sorted(pool, key=lambda j: np.hypot(*(cand[j] - cen)))[:a.pool]
        cur = [ia, ib, ic]
        for n in (4, 5, 6):
            bestv = (-1.0, None, None)
            for j in pool:
                if j in cur:
                    continue
                S2 = cand[cur + [j]]
                m = trace_mass(Q, tree, S2, 0)
                vals = FAMf[n] @ m
                k = int(vals.argmax())
                if vals[k] > bestv[0]:
                    bestv = (float(vals[k]), j, k)
            if bestv[1] is None:
                break
            cur = cur + [bestv[1]]
            S2 = cand[cur]; m = trace_mass(Q, tree, S2, 0)
            rec['m%d' % n] = bestv[0]
            rec['masks%d' % n] = len(minimal_masks(FAM[n][bestv[2]], n))
            # Schwellen mit Budget >= 2 auf denselben Sites
            tb = []
            for k, bud, ind in THR[n]:
                tb.append((float(m[ind].sum()) / bud, k, bud))
            rec['thr%d' % n] = max(tb) if tb else None
        res.append(rec)
    print('\n%d Anker-Tripel (je Zeile: Masse der besten Schnittfamilie auf 3/4/5/6 Sites; beste Schwelle mit Budget>=2, Masse/Budget)' % len(res))
    for n in (3, 4, 5, 6):
        key = 'm%d' % n
        x = np.array([r[key] for r in res if key in r])
        if len(x):
            print('  n=%d: Median %.4f, 90%% %.4f, Max %.4f, Anteil > 1.05: %.0f%%, > 1.10: %.0f%%' % (
                n, np.median(x), np.quantile(x, 0.9), x.max(), 100 * (x > 1.05).mean(), 100 * (x > 1.10).mean()))
    for n in (4, 5, 6):
        x = np.array([r['thr%d' % n][0] for r in res if r.get('thr%d' % n)])
        if len(x):
            print('  Schwelle Budget>=2, n=%d: Median Masse/Budget %.4f, Max %.4f' % (n, np.median(x), x.max()))
    for r in res[:15]:
        print('   ' + '  '.join('%s=%s' % (k, ('%.4f' % v) if isinstance(v, float) else v) for k, v in r.items()))
    print('Zeit %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main()
