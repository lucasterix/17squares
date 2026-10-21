#!/usr/bin/env python3
"""Exact controls for eta-estimate (A-028 optional step). Fractions only.
(1) Grid proof of the admitted case-1 identities of lem:clip: each side is a
    polynomial of degree <= 4 in each of (a, b, t); vanishing on a 5x5x5 grid
    of distinct rationals proves the identity exactly.
(2) Spot checks (NOT a proof) of Theorem A: at rational squared sides,
    q - 1/2 >= beta  <=>  N^2 >= (4 beta + 2)^2 H   (N, H > 0).
(3) Sharpness data: a=1, b=c=2 gives N = H = 7, q = sqrt7/4.
"""
from fractions import Fraction as F
import itertools

def NH(a, b, c):
    N = min(a, 2)*(b+c-a) + min(b, 2)*(a+c-b) + min(c, 2)*(a+b-c)
    H = 2*(a*b+b*c+c*a) - a*a - b*b - c*c
    return N, H

# (1) identities, case 1 formulas (valid as polynomials when min(a,2)=a, min(b,2)=b, min(c,2)=2)
pts = [F(k, 3) for k in range(5)]
ok1 = True
for a, b, t in itertools.product(pts, pts, pts):
    c = 2 + t
    N = a*(b+c-a) + b*(a+c-b) + 2*(a+b-c)
    H = 2*(a*b+b*c+c*a) - a*a - b*b - c*c
    s, d = a+b, a-b
    H0 = 4*s - 4 - d*d
    ok1 &= (N == H0 + (s-2)*t)
    ok1 &= (H == H0 + 2*(s-2)*t - t*t)
    ok1 &= (N*N - 4*H == H0*(H0-4) + 2*(s-2)*(H0-4)*t + ((s-2)**2+4)*t*t)
print("identities_grid_5x5x5:", ok1)

# (2) spot checks of Theorem A bounds on a rational grid
bad = 0; n1 = n2 = n3 = 0
g = [1 + F(k, 8) for k in range(0, 57)]   # squared sides 1 .. 8
for a in g:
    for b in g:
        if b < a: continue
        for c in g:
            if c < b: continue
            N, H = NH(a, b, c)
            if H <= 0 or c < 2: continue
            if b <= 2:
                sig, t = a+b-2, c-2
                beta = (3*sig + t*t) / (8*(10+t)); n1 += 1
            elif a <= 2:
                beta = F(4, 25); n2 += 1
            else:
                beta = F(4, 25); n3 += 1
            if not (N > 0 and N*N >= (4*beta+2)**2 * H):
                bad += 1
print("spot_checks case1/case2/case3:", n1, n2, n3, "violations:", bad)

# (3) sharpness point of case 2
print("a,b,c=1,2,2 -> N,H =", NH(F(1), F(2), F(2)))
# constants: (sqrt7-2)/4 >= 4/25  <=> 7 >= (66/25)^2
print("7 >= (66/25)^2:", F(7) >= F(66, 25)**2)
# (sqrt2-1)/pi >= (41/100)(7/22): 1.41^2 < 2 and pi < 22/7 (classical)
print("1.41^2 < 2:", F(141, 100)**2 < 2)
c = F(3, 64) * F(41, 100) * F(7, 22)
print("3(41/100)(7/22)/64 =", c, ">= 1/164:", c >= F(1, 164))
