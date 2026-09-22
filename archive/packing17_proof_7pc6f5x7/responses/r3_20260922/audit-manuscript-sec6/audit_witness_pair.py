#!/usr/bin/env python3
"""Exact replay of the closing-subsection obstruction pair: frame (21/29,20/29), centre
(4556719/3364000, 112277907/33640000), reflected in x = L0/2.  All arithmetic exact."""
from fractions import Fraction as F
from decimal import Decimal, getcontext
getcontext().prec = 30
def dec(x, n=12): return f"{Decimal(x.numerator)/Decimal(x.denominator):.{n}f}"

L0 = F(11689, 2500); s = F(3937, 4000); d = L0 - 4 * s; gamma = L0 - 4; D = s + d
c, sn = F(21, 29), F(20, 29)
assert c * c + sn * sn == 1
u = (c, sn); v = (-sn, c)
a1 = (F(4556719, 3364000), F(112277907, 33640000))
a2 = (L0 - a1[0], a1[1])          # reflection in x = L0/2
# reflected square: orientation theta -> pi - theta ; u' = (-c, sn), v' = (sn, c) up to signs; the square is
# symmetric, so its frame is {(-c, sn), (sn, c)}; tilt unchanged.
u2 = (-c, sn); v2 = (sn, c)

def vertices(a, u, v):
    return [(a[0] + (e1 * u[0] + e2 * v[0]) / 2, a[1] + (e1 * u[1] + e2 * v[1]) / 2)
            for e1, e2 in [(1, 1), (-1, 1), (-1, -1), (1, -1)]]

V1 = vertices(a1, u, v); V2 = vertices(a2, u2, v2)
print("containment Q1:", all(0 <= p[0] <= L0 and 0 <= p[1] <= L0 for p in V1))
print("containment Q2:", all(0 <= p[0] <= L0 and 0 <= p[1] <= L0 for p in V2))

def separated(ai, ui, vi, Vj):
    """Lemma sep (i): exists n in {+-u_i,+-v_i} with n.(P-a_i)-1/2 >= 0 for all vertices P of Q_j"""
    for n in [ui, vi, (-ui[0], -ui[1]), (-vi[0], -vi[1])]:
        g = [n[0] * (P[0] - ai[0]) + n[1] * (P[1] - ai[1]) - F(1, 2) for P in Vj]
        if all(x >= 0 for x in g):
            return n, min(g)
    return None
r = separated(a1, u, v, V2) or separated(a2, u2, v2, V1)
print("pair disjoint via exhibited axis (R3):", r)

w = c + sn
print("w = ", w, "= 41/29:", w == F(41, 29))
f = w - gamma * (w * w - 1)
print("f =", f, "~", dec(f), " f > d:", f > d, " f1+f2 =", 2 * f, " <= D:", 2 * f <= D, "(first alternative of two-angle theorem holds)")

C = [(k * s + d, (k + 1) * s) for k in range(4)]
def meets(A, Ck): return A[0] < Ck[1] and Ck[0] < A[1]
for j, a in [(1, a1), (2, a2)]:
    A = (a[0] - f / 2, a[0] + f / 2)
    print(f"A_{j} = ({dec(A[0])}, {dec(A[1])}) meets cores:", [k for k in range(4) if meets(A, C[k])])
    Ap = (a[1] - f / 2, a[1] + f / 2)
    print(f"A'_{j} = ({dec(Ap[0])}, {dec(Ap[1])}) meets cores:", [k for k in range(4) if meets(Ap, C[k])])
    for k in range(4):
        if meets(A, C[k]):
            T = (max(A[0], C[k][0]) - k * s, min(A[1], C[k][1]) - k * s)
            print(f"   T_{j} = ({dec(T[0])}, {dec(T[1])}) subset of I=({dec(d)},{dec(s)}) :", d <= T[0] and T[1] <= s)

def hchord(a, u, v, y):
    """exact horizontal chord length of the square at ordinate y"""
    Y = y - a[1]
    # |u0 X + u1 Y| <= 1/2 ,  |v0 X + v1 Y| <= 1/2
    los, his = [], []
    for (n0, n1) in (u, v):
        if n0 == 0: continue
        lo = (-F(1, 2) - n1 * Y) / n0; hi = (F(1, 2) - n1 * Y) / n0
        if lo > hi: lo, hi = hi, lo
        los.append(lo); his.append(hi)
    return max(F(0), min(his) - max(los))
y = F(59, 20)
c1 = hchord(a1, u, v, y); c2 = hchord(a2, u2, v2, y)
print("chords at y=59/20:", c1, c2, " each <= gamma:", c1 <= gamma, c2 <= gamma)
print("sum =", c1 + c2, "==511433/400000:", c1 + c2 == F(511433, 400000), " > gamma:", c1 + c2 > gamma)
print("y = 59/20 as probe: b = y - 2s =", y - 2 * s, " in I:", d < y - 2 * s < s, "-> row 2 probe")
print("is y strictly inside both y-projections:", all(abs(y - a[1]) < w / 2 for a in (a1, a2)))
# Is row 2 necessarily full?  lambda must be constant (kappa is nonconstant since A_1 meets only C_1 and A_2 only C_2),
# A'_j meets only C_3 -> r = 3, rows 0,1,2 are full.  Check A'_j meets only C_3:
for j, a in [(1, a1), (2, a2)]:
    Ap = (a[1] - f / 2, a[1] + f / 2)
    print(f"A'_{j} meets only C_3:", [k for k in range(4) if meets(Ap, C[k])] == [3])
# Chord profile check (Lemma chord) at the same y: trapezoid formula (w/2-|Y|)/(sin cos)
Y = y - a1[1]
formula = (w / 2 - abs(Y)) / (sn * c)
print("trapezoid formula chord:", formula, " equals exact chord:", formula == c1, " (|Y| in sloped range:", (c - sn) / 2 <= abs(Y) <= w / 2, ")")
print("ALL DONE")
