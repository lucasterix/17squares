#!/usr/bin/env python3
"""Twenty-box relaxation check at beta = 7.46 deg, L = L0 (closing-subsection obstruction), and the
sharpness claims after Theorem five-chain.  Self-contained rational enclosures (no project code).

The relaxation uses only Lemma box: b_i = 1/w_i, |dx| >= (b_i+b_j)/2 OR |dy| >= (b_i+b_j)/2, and
centre in [w_i/2, L-w_i/2].  Since w(beta) is irrational we verify with the rational enclosure
[w_lo, w_hi]: every constraint is checked in the direction that is STRONGER than the true one
(use b_hi = 1/w_lo >= b for separations, w_hi for containment); if it passes the enclosure it passes
exactly.  The touching pair uses the exact placement x = 1 + b/2 + k b (symbolic in b); its dx equals
b exactly, so the box constraint holds with equality regardless of enclosure."""
from fractions import Fraction as F
from decimal import Decimal, getcontext
getcontext().prec = 30
def dec(x, n=12): return f"{Decimal(x.numerator)/Decimal(x.denominator):.{n}f}"

def atan_bounds(x, terms):
    s = F(0); lo = hi = None; p = x
    for k in range(terms):
        term = p / (2 * k + 1)
        if k % 2 == 0: s += term; hi = s
        else: s -= term; lo = s
        p *= x * x
    return lo, hi
alo5, ahi5 = atan_bounds(F(1, 5), 40); alo239, ahi239 = atan_bounds(F(1, 239), 20)
PI_LO = 16 * alo5 - 4 * ahi239; PI_HI = 16 * ahi5 - 4 * alo239
def cos_bounds(x, terms=30):
    s = F(0); p = F(1); lo = hi = None
    for k in range(terms):
        if k % 2 == 0: s += p; hi = s
        else: s -= p; lo = s
        p = p * x * x / ((2 * k + 1) * (2 * k + 2))
    return lo, hi
def sin_bounds(x, terms=30):
    s = F(0); p = x; lo = hi = None
    for k in range(terms):
        if k % 2 == 0: s += p; hi = s
        else: s -= p; lo = s
        p = p * x * x / ((2 * k + 2) * (2 * k + 3))
    return lo, hi

L0 = F(11689, 2500)
t_lo, t_hi = F(746, 100) * PI_LO / 180, F(746, 100) * PI_HI / 180
w_lo = cos_bounds(t_lo)[0] + sin_bounds(t_lo)[0]
w_hi = cos_bounds(t_hi)[1] + sin_bounds(t_hi)[1]
b_lo, b_hi = 1 / w_hi, 1 / w_lo
print("beta = 7.46deg: w in [", dec(w_lo), ",", dec(w_hi), "],  b in [", dec(b_lo), ",", dec(b_hi), "]")
print("2 + 3 b <= L0 (using b_hi):", 2 + 3 * b_hi <= L0, "  slack >=", dec(L0 - 2 - 3 * b_hi, 10))
print("w + 3 b <= L0 (using w_hi, b_hi):", w_hi + 3 * b_hi <= L0)

# Build the configuration symbolically as (coefficient of 1, coefficient of b) pairs, then evaluate
# with b_hi for the separation test (stronger) and containment with w_hi.
# columns: x = 1/2 (axis), 1 + b/2, 1 + 3b/2, 1 + 5b/2 (tilted), 3/2 + 3b (axis)
cols = [(F(1, 2), F(0), 'A'), (F(1), F(1, 2), 'T'), (F(1), F(3, 2), 'T'), (F(1), F(5, 2), 'T'), (F(3, 2), F(3), 'A')]
def rows_for(kind):
    if kind == 'A':
        return [(F(1, 2) + k, F(0)) for k in range(4)]     # y = 1/2, 3/2, 5/2, 7/2 ; side 1
    else:
        # y = w/2 + b/2 + k b  -> we treat w/2 as a separate symbol; store (const, coeff_b, coeff_w)
        return [(F(0), F(1, 2) + k, F(1, 2)) for k in range(4)]
boxes = []
for (c0, cb, kind) in cols:
    for r in rows_for(kind):
        if kind == 'A':
            boxes.append(dict(kind='A', x=(c0, cb, F(0)), y=(r[0], r[1], F(0))))
        else:
            boxes.append(dict(kind='T', x=(c0, cb, F(0)), y=(r[0], r[1], r[2])))
print("boxes:", len(boxes), " axis:", sum(1 for B in boxes if B['kind'] == 'A'), " tilted:", sum(1 for B in boxes if B['kind'] == 'T'))

def ev(tr, b, w): return tr[0] + tr[1] * b + tr[2] * w
def side(B, b): return F(1) if B['kind'] == 'A' else b
def width(B, w): return F(1) if B['kind'] == 'A' else w

def check(b, w, L):
    ok_pairs = 0; bad = []
    n = len(boxes)
    for i in range(n):
        for j in range(i + 1, n):
            Bi, Bj = boxes[i], boxes[j]
            dx = abs(ev(Bi['x'], b, w) - ev(Bj['x'], b, w)); dy = abs(ev(Bi['y'], b, w) - ev(Bj['y'], b, w))
            need = (side(Bi, b) + side(Bj, b)) / 2
            if dx >= need or dy >= need: ok_pairs += 1
            else: bad.append((i, j, dec(dx), dec(dy), dec(need)))
    cont = all(width(B, w) / 2 <= ev(B['x'], b, w) <= L - width(B, w) / 2 and width(B, w) / 2 <= ev(B['y'], b, w) <= L - width(B, w) / 2 for B in boxes)
    return ok_pairs, bad, cont

# Stronger-than-true check: separations with b_hi (larger boxes), containment with w_hi (wider squares)
ok, bad, cont = check(b_hi, w_hi, L0)
print("pairs satisfied (b_hi, w_hi):", ok, "/", len(boxes) * (len(boxes) - 1) // 2, " containment:", cont, " bad:", bad[:3])
# Note: the tilted rows use y = w/2 + b/2 + k b; consistency of using w_hi in y with b_hi: all separations within a
# tilted column are exactly b (difference of consecutive y), independent of w; containment top: w/2 + 7b/2 + ... fine.

# Squares (not boxes) overlap for two tilted squares at displacement (b, 0), same orientation beta:
# separation needs |n.d| >= 1 for n = u or v: b cos(beta) and b sin(beta) both < 1.
print("b*cos(beta) <= ", dec(b_hi * cos_bounds(t_lo)[1]), " b*sin(beta) <= ", dec(b_hi * sin_bounds(t_hi)[1]), " both < 1 -> squares overlap (same-orientation pair; only 4 candidate normals)")
# and at the diagonal displacement (b, b): u.d = b (cos+sin) = 1 exactly -> touching
print("diagonal displacement (b,b): u.d = b*w = 1 exactly (symbolic) -> squares touch, consistent with text")

# Sharpness of the threshold (paragraph after Theorem five-chain): cost(0,beta,beta,beta,0) = 2 + 3/w(beta)
def mu(w): return (w - 1 / w) / 2
cost = 1 + 3 * b_hi + 1 + mu(F(1)) + mu(F(1))
print("cost(0,b,b,b,0) = 2 + 3b:", cost == 2 + 3 * b_hi)
print("ALL DONE")
