"""DISCOVERY ONLY (floats): near-contacts vertex->edge in E1V, wedge angles and available lengths."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'struct-void'))
import vb_geom as g
sq = g.load_e1v()
L = float(g.V)
P = {q['i']: [(float(x), float(y)) for x, y in g.verts(q)] for q in sq}
def ang(d):
    return math.degrees(math.atan2(d[1], d[0]))
out = []
for j, Q in P.items():            # vertex owner Y
    for k, v in enumerate(Q):
        for i, R in P.items():    # edge owner X
            if i == j: continue
            for e in range(4):
                A, B = R[e], R[(e + 1) % 4]
                d = (B[0] - A[0], B[1] - A[1])
                t = ((v[0] - A[0]) * d[0] + (v[1] - A[1]) * d[1])
                if not (-1e-9 < t < 1 + 1e-9): continue
                foot = (A[0] + t * d[0], A[1] + t * d[1])
                dist = math.hypot(v[0] - foot[0], v[1] - foot[1])
                if 1e-3 <= dist < 0.12:
                    # Y edges at v
                    f1 = (Q[(k + 1) % 4][0] - v[0], Q[(k + 1) % 4][1] - v[1])
                    f2 = (Q[(k - 1) % 4][0] - v[0], Q[(k - 1) % 4][1] - v[1])
                    def rel(f):
                        c = abs(f[0] * d[0] + f[1] * d[1]); return math.degrees(math.acos(min(1, c)))
                    out.append((j, k, i, e, dist, t, rel(f1), rel(f2)))
for r in out:
    j, k, i, e, dist, t, a1, a2 = r
    print(f'vertex {k} of sq{j:2d} on edge {e} of sq{i:2d}: gap {dist:.2e}, pos t={t:.4f} (avail {t:.3f}/{1-t:.3f}); wedge angles {a1:.2f}, {a2:.2f}')
# walls
for j, Q in P.items():
    for k, v in enumerate(Q):
        for name, val in (('x=0', v[0]), ('x=L', L - v[0]), ('y=0', v[1]), ('y=L', L - v[1])):
            if val < 1e-3:
                print(f'vertex {k} of sq{j:2d} on wall {name}: gap {val:.2e}  vertex=({v[0]:.4f},{v[1]:.4f})')
