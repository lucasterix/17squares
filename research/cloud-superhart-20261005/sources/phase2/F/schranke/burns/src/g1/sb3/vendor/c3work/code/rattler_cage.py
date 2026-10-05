"""Numerical exploration: how far can the E1 rattler (square 7) move away from the top wall?"""
import json, math
import numpy as np
fn = '/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/astra/astra/20260927/workspace/baseline-solo/phase2/G/g5-kkt-enum/data/basins_all.json'
d = json.load(open(fn)); b = d[0]; L = float(b['L'])
sq = [tuple(s) for s in b['sq']]

def corners(x, y, t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[x + c * u - s * v, y + s * u + c * v] for u, v in ((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))])

def sep(P, Q):
    # separating axis test for convex polygons; returns max separation (>0 means disjoint)
    best = -1e9
    for poly in (P, Q):
        for i in range(4):
            e = poly[(i + 1) % 4] - poly[i]; n = np.array([-e[1], e[0]]); n /= np.linalg.norm(n)
            a = P @ n; bq = Q @ n
            best = max(best, max(bq.min() - a.max(), a.min() - bq.max()))
    return best

others = [corners(*s) for i, s in enumerate(sq) if i != 7]
def feasible(x, y, t):
    P = corners(x, y, t)
    if P[:, 0].min() < -1e-12 or P[:, 0].max() > L + 1e-12 or P[:, 1].min() < -1e-12 or P[:, 1].max() > L + 1e-12:
        return False
    return all(sep(P, Q) >= -1e-9 for Q in others)

x7, y7, t7 = sq[7]
print('rattler at', x7, y7, math.degrees(t7), 'top-wall distance', L - y7, 'feasible', feasible(x7, y7, t7))
best = None
for t in np.radians(np.linspace(-45, 45, 181)):
    for x in np.linspace(x7 - 0.6, x7 + 0.6, 121):
        for y in np.linspace(y7 - 0.6, y7 + 0.1, 71):
            if feasible(x, y, t):
                dist = min(x, L - x, y, L - y)
                if best is None or dist > best[0]:
                    best = (dist, x, y, math.degrees(t))
print('max wall distance reachable (grid search):', best)
