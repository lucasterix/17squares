"""capdef_exact_v2b.py -- one-variable Sturm certificate for the main case of region II (CAPDEF_v2 s.3).
E(t) = D^6 * [ 4c(c - cs + s^2)(c/8 - a0) - a1^2 s(1+s) ],  c=(1-t^2)/D, s=2t/D, D=1+t^2,
a0=(c-s)(1-c), a1=(1-c)+(c-s)s.  E is a polynomial of degree <= 12 in t; obtained by exact interpolation
at 13 points and confirmed at 8 further points; Sturm count on [0, 5/12] (5/12 > sqrt2 - 1).
"""
from fractions import Fraction as Fr
import json, sys
def need(c, m):
    if not c:
        raise AssertionError(m)
def Eval(t):
    D = 1 + t * t; c = (1 - t * t) / D; s = 2 * t / D
    a0 = (c - s) * (1 - c); a1 = (1 - c) + (c - s) * s
    return D ** 6 * (4 * c * (c - c * s + s * s) * (c / 8 - a0) - a1 * a1 * s * (1 + s))
N = 13
xs = [Fr(k, 3) for k in range(N)]
ys = [Eval(x) for x in xs]
# Newton interpolation -> coefficients (low->high)
coef = ys[:]
for j in range(1, N):
    for i in range(N - 1, j - 1, -1):
        coef[i] = (coef[i] - coef[i - 1]) / (xs[i] - xs[i - j])
poly = [Fr(0)]
for i in range(N - 1, -1, -1):
    # poly = poly*(x - xs[i]) + coef[i]
    new = [Fr(0)] * (len(poly) + 1)
    for k, a in enumerate(poly):
        new[k + 1] += a; new[k] -= a * xs[i]
    new[0] += coef[i]
    poly = new
while len(poly) > 1 and poly[-1] == 0:
    poly.pop()
def pev(p, x):
    v = Fr(0)
    for a in reversed(p):
        v = v * x + a
    return v
for x in [Fr(1, 7), Fr(2, 5), Fr(5, 12), Fr(-3, 2), Fr(7, 2), Fr(11, 13), Fr(9), Fr(-5)]:
    need(pev(poly, x) == Eval(x), "interpolant mismatch: degree bound wrong")
hi = [a for a in reversed(poly)]  # high->low
def pdiv(a, b):
    a = a[:]
    while len(a) >= len(b) and any(a):
        f = a[0] / b[0]
        for i in range(len(b)):
            a[i] -= f * b[i]
        a.pop(0)
    while a and a[0] == 0:
        a.pop(0)
    return a
def hev(p, x):
    v = Fr(0)
    for a in p:
        v = v * x + a
    return v
d = len(hi) - 1
seq = [hi, [hi[i] * (d - i) for i in range(d)]]
while True:
    r = pdiv(seq[-2], seq[-1])
    if not r:
        break
    seq.append([-x for x in r])
def V(x):
    vals = [v for v in (hev(q, x) for q in seq) if v != 0]
    return sum(1 for i in range(len(vals) - 1) if (vals[i] > 0) != (vals[i + 1] > 0))
lo, up = Fr(0), Fr(5, 12)
need(up * up + 2 * up - 1 > 0, "5/12 > sqrt2-1")
need(hev(hi, lo) > 0 and hev(hi, up) > 0, "endpoint sign")
roots = V(lo) - V(up)
need(roots == 0, "E has a root in [0,5/12]")
out = {"degree": d, "E(0)": str(hev(hi, lo)), "E(5/12)": str(hev(hi, up)), "roots_in_[0,5/12]": roots,
       "coeffs_low_to_high": [str(a) for a in poly], "status": "PASS"}
json.dump(out, sys.stdout, indent=1); sys.stdout.write("\n")
