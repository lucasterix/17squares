"""FLOAT: single-square slack of a shadow configuration (others fixed, side L of the configuration):
largest move in +-x, +-y (length) and +-theta (deg) keeping the square disjoint from the others and inside [0,L]^2."""
import sys, json, math
import numpy as np
from fractions import Fraction as F
d = json.load(open(sys.argv[1])); L = float(F(d['L']))
P = []
for q in d['squares']:
    P.append((float(F(q['x'])), float(F(q['y'])), math.atan2(float(F(q['sin'])), float(F(q['cos'])))))
def corners(x, y, t):
    c, s = math.cos(t) / 2, math.sin(t) / 2
    return np.array([(x + c - s, y + s + c), (x - c - s, y - s + c), (x - c + s, y - s - c), (x + c + s, y + s - c)])
def sep(A, B, tol=1e-12):
    for Q in (A, B):
        for i in range(4):
            e = Q[(i + 1) % 4] - Q[i]; n = np.array([-e[1], e[0]])
            a, b = A @ n, B @ n
            if a.max() <= b.min() + tol or b.max() <= a.min() + tol:
                return True
    return False
def ok(s, x, y, t):
    A = corners(x, y, t)
    if A[:, 0].min() < -1e-12 or A[:, 1].min() < -1e-12 or A[:, 0].max() > L + 1e-12 or A[:, 1].max() > L + 1e-12:
        return False
    return all(sep(A, corners(*P[j])) for j in range(len(P)) if j != s)
out = {}
for s in range(len(P)):
    x, y, t = P[s]; r = {}
    for name, dx, dy, dt in (('x+', 1, 0, 0), ('x-', -1, 0, 0), ('y+', 0, 1, 0), ('y-', 0, -1, 0), ('t+', 0, 0, 1), ('t-', 0, 0, -1)):
        step = 0.0005 if dt == 0 else math.radians(0.05); m = 0.0
        for k in range(1, 400):
            if ok(s, x + dx * step * k, y + dy * step * k, t + dt * step * k):
                m = step * k
            else:
                break
        r[name] = round(m if dt == 0 else math.degrees(m), 4)
    out[s] = r
    if max(r['x+'], r['x-'], r['y+'], r['y-']) > 0.004 or max(r['t+'], r['t-']) > 0.4:
        print(s, (round(x, 4), round(y, 4), round(math.degrees(t), 2)), r)
print('jammed (all slacks <= 0.004 / 0.4 deg):', [s for s in out if max(out[s]['x+'], out[s]['x-'], out[s]['y+'], out[s]['y-']) <= 0.004 and max(out[s]['t+'], out[s]['t-']) <= 0.4])
