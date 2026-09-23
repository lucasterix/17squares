# SUPERSEDED (kept for provenance): vertex-based contact detection over-constrains at vertex-vertex
# contacts; use dlocal3.py (Minkowski-difference contacts) and dlocal4.py (tilts free).  dlocal.py still
# provides simplex_phase1 and dist_poly used by dlocal3/dlocal4.
# DISCOVERY ONLY: find a first-order descent direction (Farkas alternative) for the packing constraints
# of E1 with fixed tilts, and test it numerically by moving along it.
import sys, math
import dlocal as DL, dwall as D
sys.path.insert(0, '..')
import wall_core as W

Ld, sqd = D.load_e1()
sq = [W.Sq(x, y, c, s) for (x, y, c, s) in sqd]
L = Ld
C = DL.contacts(L, sq)
n = len(sq)
rows = []   # gradient rows g_k: (coef over 2n+1)
for c in C:
    col = [0.0] * (2 * n + 1)
    if c[0] == 'wall':
        _, j, axis, sgn, v = c
        col[2 * j + axis] = float(sgn); col[2 * n] = 1.0 if sgn < 0 else 0.0
    else:
        _, i, nrm, j, v = c
        col[2 * i] -= nrm[0]; col[2 * i + 1] -= nrm[1]; col[2 * j] += nrm[0]; col[2 * j + 1] += nrm[1]
    rows.append(col)
# unknowns: y+ (2n+1), y- (2n+1), s (K);  equations: rows_k . (y+ - y-) - s_k = 0 ; y+_L - y-_L = -1
K = len(rows); N = 2 * n + 1
A = []
bb = []
for k in range(K):
    A.append(rows[k] + [-x for x in rows[k]] + [(-1.0 if kk == k else 0.0) for kk in range(K)])
    bb.append(0.0)
A.append([0.0] * (N - 1) + [1.0] + [0.0] * (N - 1) + [-1.0] + [0.0] * K)
bb.append(-1.0)
# bound the direction: sum y+ + y- <= 100 via slack
A.append([1.0] * (2 * N) + [0.0] * K + [])
bb.append(100.0)
for r in A[:-1]:
    r.append(0.0)
A[-1].append(1.0)
sol = DL.simplex_phase1(A, bb)
if sol is None:
    print('no descent direction (LP)'); sys.exit()
y = [sol[k] - sol[N + k] for k in range(N)]
print('descent direction found: dL =', y[-1])
for i in range(n):
    if abs(y[2*i]) + abs(y[2*i+1]) > 1e-9:
        print('  sq %2d d = (%.4f, %.4f)' % (i, y[2*i], y[2*i+1]))
# test: move by t
for t in (1e-3, 1e-4, 1e-5):
    sq2 = [W.Sq(s.cx + t * y[2*i], s.cy + t * y[2*i+1], s.C, s.S) for i, s in enumerate(sq)]
    L2 = L + t * y[-1]
    ok1, m1 = W.check_R1(L2, sq2)
    worst = 0; who = None
    for i in range(n):
        for j in range(i + 1, n):
            I = W.intersect(sq2[i].vertices(), sq2[j].vertices())
            if len(I) >= 3:
                a = W.area2(I) / 2
                if a > worst: worst, who = a, (i, j)
    print('t=%g: L=%.10f R1 %s (%.2e) max overlap area %.2e at %s' % (t, L2, ok1, m1, worst, who))
