#!/usr/bin/env python3
"""Exact checks for the resolution of objection O1 (xaudit-area-scope) on TEAM-A-R06-UG corollary (ii).

Resolver: xaudit-area-scope-f0 (own code; nothing imported from area-scope or xaudit-area-scope).
Arithmetic: fractions.Fraction and exact Q(sqrt2) numbers (a + b*sqrt2, a, b rational). No floats anywhere.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 uf_check.py   (never with -O)
Expected last line: UF CHECK PASS
"""
from fractions import Fraction as F
from math import isqrt
import json, os, sys

# ---------------------------------------------------------------- exact Q(sqrt2)
class Q2:
    """a + b*sqrt(2) with rational a, b."""
    __slots__ = ("a", "b")
    def __init__(self, a, b=0):
        self.a = F(a); self.b = F(b)
    def __add__(s, o): o = q2(o); return Q2(s.a + o.a, s.b + o.b)
    __radd__ = __add__
    def __sub__(s, o): o = q2(o); return Q2(s.a - o.a, s.b - o.b)
    def __rsub__(s, o): return q2(o) - s
    def __mul__(s, o): o = q2(o); return Q2(s.a*o.a + 2*s.b*o.b, s.a*o.b + s.b*o.a)
    __rmul__ = __mul__
    def __truediv__(s, o):
        o = q2(o); n = o.a*o.a - 2*o.b*o.b
        assert n != 0
        return s * Q2(o.a/n, -o.b/n)
    def __neg__(s): return Q2(-s.a, -s.b)
    def sign(s):
        a, b = s.a, s.b
        if a >= 0 and b >= 0: return 0 if (a == 0 and b == 0) else 1
        if a <= 0 and b <= 0: return -1
        if a > 0:   # b < 0: compare a with |b| sqrt2
            t = a*a - 2*b*b
            return 1 if t > 0 else (-1 if t < 0 else 0)
        t = 2*b*b - a*a  # a < 0 < b
        return 1 if t > 0 else (-1 if t < 0 else 0)
    def __lt__(s, o): return (s - o).sign() < 0
    def __le__(s, o): return (s - o).sign() <= 0
    def __gt__(s, o): return (s - o).sign() > 0
    def __ge__(s, o): return (s - o).sign() >= 0
    def __eq__(s, o): return (s - o).sign() == 0
    def __repr__(s): return f"({s.a} + {s.b}*sqrt2)"

def q2(x): return x if isinstance(x, Q2) else Q2(x)

R = Q2(0, F(1, 2))        # r = 1/sqrt2 = sqrt2/2 exactly
assert (R*R - F(1, 2)).sign() == 0 and R.sign() > 0

# ---------------------------------------------------------------- admissibility (as stated in claim_ug.json)
def adm(L, s):
    """Exact test of the UG hypotheses for rational or Q(sqrt2) L, s:
    d = L - 4s > 0, 2d^2 < 1, h = s - d > 0, 2h^2 < 1, 5s > L."""
    L = q2(L); s = q2(s)
    d = L - 4*s; h = s - d
    return (d.sign() > 0 and (2*d*d - 1).sign() < 0 and h.sign() > 0
            and (2*h*h - 1).sign() < 0 and (5*s - L).sign() > 0)

def in_interval(L, s):
    """Membership of s in I(L) = (max((L-r)/4, L/5), min(L/4, (L+r)/5)), decided exactly in Q(sqrt2)."""
    L = q2(L); s = q2(s)
    return (s > (L - R)/4 and s > L/5 and s < L/4 and s < (L + R)/5)

def probe_counts(L, s):
    """Number of points of each corner lattice (p + sZ^2) in the OPEN square (0,L)^2, p in {d,s}^2; plus distinctness."""
    L = F(L); s = F(s); d = L - 4*s
    X = {}
    for ph in (d, s):
        pts = []
        for k in range(-3, 12):
            x = ph + k*s
            if 0 < x < L: pts.append(x)
        X[ph] = pts
    counts = {}
    allpts = set()
    for px in (d, s):
        for py in (d, s):
            P = [(x, y) for x in X[px] for y in X[py]]
            counts[(px, py)] = len(P)
            allpts.update(P)
    return counts, len(allpts)

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg); print("FAIL:", msg)

# ---------------------------------------------------------------- Part 1: characterisation (Lemma A), transcription check
# Analytic: with h = s - d = 5s - L,  d>0 <=> s<L/4;  2d^2<1 & d>0 <=> 0<d<r <=> s>(L-r)/4;  h>0 <=> 5s>L <=> s>L/5;
# 2h^2<1 & h>0 <=> s<(L+r)/5.  So the admissible set is exactly I(L).  Grid consistency check (both sides exact):
nL = ns = 0
for L in [F(k, 20) for k in range(1, 101)] + [F(3), F(7, 2), F(4707, 1000), F(11689, 2500)]:
    lo, hi = (L - 1)/4, L/4 + F(1, 10)
    for j in range(0, 161):
        s = lo + (hi - lo)*F(j, 160)
        if s <= 0: continue
        check(adm(L, s) == in_interval(L, s), f"LemmaA L={L} s={s}")
        ns += 1
    nL += 1
print(f"[1] Lemma A (admissible set = I(L)) consistent on {nL} L-values, {ns} grid s-values")

# ---------------------------------------------------------------- Part 2: the written step, exact counterexample
# Written step: s' = (L - r)/4 + eps, eps > 0 small.  h' = 5s' - L = (L - 5r)/4 + 5eps.
# (a) L = 3, s' = 3/5: s' > (3 - r)/4 and h' = 0, so not admissible.
L0, s0 = F(3), F(3, 5)
check(q2(s0) > (q2(L0) - R)/4, "3/5 > (3-r)/4")
check((s0 - (L0 - 4*s0)) == 0, "h'(3,3/5) = 0")
check(not adm(L0, s0), "s'=3/5 inadmissible at L=3")
# (b) every s' in ((3-r)/4, 3/5] fails (h' = 5s'-3 <= 0): window length (5r-3)/20 > 0; exact samples:
win_lo = (q2(L0) - R)/4
cnt = 0
for j in range(1, 201):
    s = F(3, 5) - F(j, 200)*F(268, 10000)   # 0.0268 < (5r-3)/20 = 0.02677..? checked below
    if q2(s) > win_lo:
        check(not adm(L0, s), f"window sample s={s}")
        cnt += 1
check(cnt >= 150, "enough window samples")
# (c) general: for every L < 5r the point s' = L/5 lies in ((L-r)/4, L/5] and has h' = 0; for L >= 5r it does not.
#     L/5 > (L-r)/4  <=>  4L > 5L - 5r  <=>  L < 5r.   Exact spot checks:
for L in [F(1, 2), F(2), F(3), F(7, 2), F(35355, 10000)]:
    check(q2(L) < 5*R, f"{L} < 5r")
    check(q2(L)/5 > (q2(L) - R)/4 and not adm(L, L/5), f"L/5 in bad window at L={L}")
for L in [F(35356, 10000), F(4), F(11689, 2500)]:
    check(q2(L) > 5*R and not (q2(L)/5 > (q2(L) - R)/4), f"no bad window at L={L}")
# (d) at L = 5r exactly the written step WORKS: s' = r + eps gives d' = r - 4eps, h' = 5eps.
for eps in [F(1, 10**6), F(1, 1000), F(1, 20)]:
    check(adm(5*R, R + eps), f"written step valid at L=5r, eps={eps}")
check(not adm(5*R, R), "eps = 0 excluded at L = 5r (h'=0)")
print(f"[2] written step: exact counterexample L=3, s'=3/5 (h'=0); {cnt} window samples inadmissible; "
      f"failure set is exactly L < 5/sqrt2 (L = 5/sqrt2 itself works)")

# ---------------------------------------------------------------- Part 3: repair, nonemptiness for all 0 < L < 4 + r
# I1(L) = (max(l1,l2), min(u1,u2,u3)), l1=(L-r)/4, l2=L/5, u1=L/4, u2=(L+r)/5, u3=1.
# Each u_j - l_i is affine in L; it is > 0 on the open interval (0, 4+r) if it is >= 0 at both endpoints and not
# identically 0.  Endpoint values are exact Q(sqrt2) numbers.
def lows(L): return [(L - R)/4, L/5]
def ups(L):  return [L/4, (L + R)/5, Q2(1)]
E0, E1_ = Q2(0), Q2(4) + R
for i in range(2):
    for j in range(3):
        a = ups(E0)[j] - lows(E0)[i]
        b = ups(E1_)[j] - lows(E1_)[i]
        check(a.sign() >= 0 and b.sign() >= 0 and (a.sign() > 0 or b.sign() > 0),
              f"affine gap u{j+1}-l{i+1}: at 0 {a}, at 4+r {b}")
# explicit endpoint values for the report
v = {(i, j): (ups(E0)[j] - lows(E0)[i], ups(E1_)[j] - lows(E1_)[i]) for i in range(2) for j in range(3)}
# at L = 4 + r: l1 = 1 = u3 exactly, so no admissible s' < 1 (sharp end)
check(((E1_ - R)/4 - 1).sign() == 0, "(4+r-r)/4 = 1")
check(q2(F(5)) > E1_ and 9*R > E1_, "4+r < 5 and 4+r < 9r")
print("[3] repaired interval I(L) ∩ (-inf,1) nonempty for all 0 < L < 4+r (6 affine gaps, exact endpoint signs); "
      "empty at L = 4+r")

# ---------------------------------------------------------------- Part 4: exact rational samples of the repair
def sqrt_half_lo(k):
    """Rational r_lo < r = sqrt(1/2) with error < 10^-k."""
    n = isqrt(2*10**(2*k))          # floor(sqrt2 * 10^k)
    return F(n, 2*10**k)
rlo = sqrt_half_lo(30)
check(2*rlo*rlo < 1, "r_lo < r")
Ls = [F(k, 200) for k in range(1, 942)]                 # 941/200 = 4.705 < 4 + r
Ls += [4 + sqrt_half_lo(m) for m in range(1, 25)]        # L -> 4 + r from below (rational, < 4 + r)
Ls += [F(3), F(7, 2), F(1, 2), F(11689, 2500)]
nsamp = 0
for L in Ls:
    check(q2(L) < E1_, f"L={L} < 4+r")
    lo = max((L - rlo)/4, L/5)
    hi = min(L/4, (L + rlo)/5, F(1))
    check(lo < hi, f"rational sub-interval nonempty L={L}")
    s = (lo + hi)/2
    check(in_interval(L, s) and s < 1, f"midpoint in I(L) L={L}")
    check(adm(L, s) and s < 1, f"midpoint admissible L={L} s={s}")
    c, nd = probe_counts(L, s)
    check(all(x == 16 for x in c.values()) and nd == 64, f"16 probes per corner phase, 64 distinct, L={L}")
    nsamp += 1
print(f"[4] {nsamp} rational L in (0,4+r) (incl. 24 values approaching 4+r to within 1e-24): midpoint s' < 1 "
      f"admissible exactly, 16/16/16/16 probes, 64 distinct")

# ---------------------------------------------------------------- Part 5: corollary (i) unaffected
sV, V = F(99213, 100000), F(11689, 2500)
check(adm(V, sV) and in_interval(V, sV), "corollary (i): s'=99213/100000 admissible at L=V")
cV, ndV = probe_counts(V, sV)
check(all(x == 16 for x in cV.values()) and ndV == 64, "corollary (i) probe counts")
check(q2(V) < E1_, "V < 4 + r, so corollary (ii) also applies at L <= V")
print("[5] corollary (i): s' = 99213/100000 admissible at V (exact); V < 4 + 1/sqrt2")

# ---------------------------------------------------------------- Part 6: negative controls
# 6a. E1 (actual packing at U < V < 4+r): axis-parallel count must be <= 15 (corollary (ii)), and at s' = 99213/100000
#     the number of widths < 1/s' must be <= 15 (Theorem UG).  60-digit decimals read as exact rationals.
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."]*6))
e1p = os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")
with open(e1p) as fh:
    e1 = json.load(fh)
axis = small = 0
for sq in e1["squares"]:
    c, sn = F(sq["cos"]), F(sq["sin"])
    if c.denominator == 1 and abs(c) == 1 and sn == 0: axis += 1
    w = abs(c) + abs(sn)
    if w * sV < 1: small += 1
check(axis == 10 and small == 10, f"E1 axis={axis} small-width={small}")
check(F(e1["L"]) < V, "E1 L < V")
print(f"[6a] E1: {axis} axis-parallel squares, {small} widths < 1/s' (both <= 15): E1 not excluded")

# 6b. Sharpness at L = 4 + r (FCUB-type actual packing, exact in Q(sqrt2)): 16 axis-parallel unit squares with a
#     central cross gap of width r, plus one 45-degree unit square (diamond) centred at (2 + r/2, 2 + r/2).
Lc = Q2(4) + R
cuts = [Q2(0), Q2(1), Q2(2) + R, Q2(3) + R]
polys = []
for x0 in cuts:
    for y0 in cuts:
        polys.append([(x0, y0), (x0 + 1, y0), (x0 + 1, y0 + 1), (x0, y0 + 1)])
cc = Q2(2) + R/2
polys.append([(cc + R, cc), (cc, cc + R), (cc - R, cc), (cc, cc - R)])
def is_unit_square(P):
    for k in range(4):
        (ax, ay), (bx, by), (cx, cy) = P[k], P[(k+1) % 4], P[(k+2) % 4]
        ux, uy, vx, vy = bx - ax, by - ay, cx - bx, cy - by
        if not ((ux*ux + uy*uy - 1).sign() == 0 and (ux*vx + uy*vy).sign() == 0): return False
    return True
def normals(P):
    out = []
    for k in range(4):
        (ax, ay), (bx, by) = P[k], P[(k+1) % 4]
        out.append((by - ay, ax - bx))
    return out
def proj(P, n):
    vals = [x*n[0] + y*n[1] for (x, y) in P]
    lo = vals[0]; hi = vals[0]
    for t in vals[1:]:
        if t < lo: lo = t
        if t > hi: hi = t
    return lo, hi
def interiors_disjoint(P, Qp):
    # sufficient: a separating edge-normal axis whose open projections are disjoint
    for n in normals(P) + normals(Qp):
        a0, a1 = proj(P, n); b0, b1 = proj(Qp, n)
        if a1 <= b0 or b1 <= a0: return True
    return False
check(len(polys) == 17 and all(is_unit_square(P) for P in polys), "17 exact unit squares")
check(all(Q2(0) <= x and x <= Lc and Q2(0) <= y and y <= Lc for P in polys for (x, y) in P), "contained in [0,4+r]^2")
check(all(interiors_disjoint(polys[i], polys[j]) for i in range(17) for j in range(i+1, 17)), "interiors disjoint")
print("[6b] exact admissible packing at L = 4 + 1/sqrt2 with 16 axis-parallel squares: corollary (ii) is sharp "
      "(its strict L < 4 + 1/sqrt2 is necessary)")

# 6b'. mutation self-tests: the exact predicates must be able to fail.
A0 = polys[0]
half = [(x + F(1, 2), y) for (x, y) in A0]
check(not interiors_disjoint(A0, half), "mutation: overlapping axis squares detected")
gap = R - F(1, 100)                     # cross gap narrower than r: the diamond must overlap an inner square
cuts2 = [Q2(0), Q2(1), Q2(2) + gap, Q2(3) + gap]
cc2 = Q2(2) + gap/2
dia2 = [(cc2 + R, cc2), (cc2, cc2 + R), (cc2 - R, cc2), (cc2, cc2 - R)]
inner = [(cuts2[2], cuts2[2]), (cuts2[2] + 1, cuts2[2]), (cuts2[2] + 1, cuts2[2] + 1), (cuts2[2], cuts2[2] + 1)]
check(not interiors_disjoint(dia2, inner), "mutation: diamond overlaps when gap < r")
check(not adm(Lc, Q2(1)) and not adm(Lc, Q2(1) - F(1, 10**9)), "mutation: no admissible s' <= 1 at L = 4 + r")
check(not is_unit_square([(Q2(0), Q2(0)), (Q2(1), Q2(0)), (Q2(1), Q2(2)), (Q2(0), Q2(2))]), "mutation: 1x2 rejected")
print("[6b'] mutation self-tests: overlaps, narrow gap, s' <= 1 at 4 + r, non-unit rectangle all rejected")

# 6c. area alternative: for L <= 5r no 17-packing exists at all (L^2 <= 25/2 < 17).
check((5*R*5*R - 17).sign() < 0, "(5r)^2 < 17")
print("[6c] (5/sqrt2)^2 = 25/2 < 17: the range where the written step fails is vacuous for 17-packings (area)")

if fails:
    print(f"UF CHECK FAIL ({len(fails)})"); sys.exit(1)
print("UF CHECK PASS")
