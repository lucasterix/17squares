"""
Exact symbolic verification (no sympy available; own tiny polynomial algebra)
of   d/dt [ (1+w(t-d)) / (2 w(t)) ]  =  (2 sin d - cos t + sin t) / (2 w(t)^2)
for w(u)=cos u+sin u on the range where cos,sin of u are positive (u in [0,pi/2]).

Symbols: c=cos t, s=sin t, C=cos d, S=sin d.   cos(t-d)=cC+sS,  sin(t-d)=sC-cS.
Quotient rule: f = N/D with N=1+w(t-d), D=2w(t):
   f' = (N' D - N D') / D^2,  N' = w'(t-d) = cos(t-d)-sin(t-d),  D' = 2(c-s).
Claim:  N' D - N D'  ==  2*(2S - c + s)   as polynomials modulo c^2+s^2-1, C^2+S^2-1.
"""
from fractions import Fraction as F
from itertools import product

# polynomial = dict {(ec,es,eC,eS): coeff}
def P(d): return {k: F(v) for k, v in d.items() if v != 0}
def add(p, q):
    r = dict(p)
    for k, v in q.items(): r[k] = r.get(k, 0) + v
    return {k: v for k, v in r.items() if v != 0}
def mul(p, q):
    r = {}
    for (k1, v1), (k2, v2) in product(p.items(), q.items()):
        k = tuple(a + b for a, b in zip(k1, k2)); r[k] = r.get(k, 0) + v1 * v2
    return {k: v for k, v in r.items() if v != 0}
def sc(p, a): return {k: a * v for k, v in p.items()}
def reduce(p):
    """rewrite s^2 -> 1-c^2 and S^2 -> 1-C^2 repeatedly (canonical form with s,S degree <=1)"""
    changed = True
    while changed:
        changed = False; r = {}
        for (ec, es, eC, eS), v in p.items():
            if es >= 2:
                r = add(r, {(ec, es - 2, eC, eS): v, (ec + 2, es - 2, eC, eS): -v}); changed = True
            elif eS >= 2:
                r = add(r, {(ec, es, eC, eS - 2): v, (ec, es, eC + 2, eS - 2): -v}); changed = True
            else:
                r = add(r, {(ec, es, eC, eS): v})
        p = r
    return p

one = P({(0, 0, 0, 0): 1}); c = P({(1, 0, 0, 0): 1}); s = P({(0, 1, 0, 0): 1})
C = P({(0, 0, 1, 0): 1}); S = P({(0, 0, 0, 1): 1})
cos_td = add(mul(c, C), mul(s, S)); sin_td = add(mul(s, C), sc(mul(c, S), -1))
N = add(one, add(cos_td, sin_td)); Np = add(cos_td, sc(sin_td, -1))
D = sc(add(c, s), 2); Dp = sc(add(c, sc(s, -1)), 2)
lhs = reduce(add(mul(Np, D), sc(mul(N, Dp), -1)))
rhs = reduce(sc(add(sc(S, 2), add(sc(c, -1), s)), 2))
print("N'D - N D'  (reduced) =", lhs)
print("2(2S - c + s) (reduced) =", rhs)
assert lhs == rhs, "IDENTITY FAILS"
print("IDENTITY HOLDS exactly: f'(t) = (2 sin d - cos t + sin t) / (2 w(t)^2)   [since D^2 = 4 w^2]")

# independent numerical spot check with exact rationals: finite difference of f using the
# rigorous enclosures from my_kernel, at delta=1/2 deg, t=6.5 deg, h=1e-4 deg
import sys
sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/audit-typed-cell")
from my_kernel import w_enclosure, sin_deg, cos_deg, rad_enclosure, eye
d = F(1, 2); t = F(13, 2); h = F(1, 10**4)
def f_lo(t): return (1 + w_enclosure(t - d)[0]) / (2 * w_enclosure(t)[1])
def f_hi(t): return (1 + w_enclosure(t - d)[1]) / (2 * w_enclosure(t)[0])
fd_lo = (f_lo(t + h) - f_hi(t - h)) / (2 * h)   # per degree
fd_hi = (f_hi(t + h) - f_lo(t - h)) / (2 * h)
# formula, per radian, then per degree via pi/180
num_lo = 2 * sin_deg(d)[0] - cos_deg(t)[1] + sin_deg(t)[0]
num_hi = 2 * sin_deg(d)[1] - cos_deg(t)[0] + sin_deg(t)[1]
wt = w_enclosure(t)
fp_lo = num_lo / (2 * wt[0] ** 2) if num_lo < 0 else num_lo / (2 * wt[1] ** 2)
fp_hi = num_hi / (2 * wt[1] ** 2) if num_hi < 0 else num_hi / (2 * wt[0] ** 2)
rl, rh = rad_enclosure(1)
print("finite difference df/dt (per degree) in [%s, %s] (eye)" % (eye(fd_lo, 8), eye(fd_hi, 8)))
print("formula        df/dt (per degree) in [%s, %s] (eye)" % (eye(fp_lo * rl, 8), eye(fp_hi * rh, 8)))
assert max(fd_lo, fp_lo * rl) <= min(fd_hi, fp_hi * rh) + F(1, 10**6), "formula and finite difference disagree"
print("consistent (overlap within the O(h^2) truncation)")
