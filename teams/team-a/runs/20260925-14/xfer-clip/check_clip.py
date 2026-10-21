#!/opt/homebrew/bin/python3
"""Independent exact checker for lem:clip / prop:localq (A-027 lens 1, xfer-clip).

Written by the non-author worker xfer-clip; does NOT import or reuse the
author's check_transfer.py.  Standard library only, Fraction/integer exact.

Part A: polynomial identities (coefficientwise, exact) in side-squared
        variables a,b,c (and shifted variables t).
Part B: normalization check on rational-coordinate triangles: q(T) computed
        from its DEFINITION (signed cot = dot/cross at the vertex, exact
        rationals) equals N/(16*Delta), and q>=1/2 whenever sides>=1 and
        some side>=sqrt2.  (Finite exact spot checks, not a continuum proof.)
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-14/xfer-clip/check_clip.py
"""
from fractions import Fraction as F
import random

# ---------- tiny exact multivariate polynomial arithmetic ----------
# variables: index 0=a, 1=b, 2=c, 3=t
NV = 4
def P(d):  # normalise
    return {k: v for k, v in d.items() if v != 0}
def const(x): return P({(0,) * NV: F(x)})
def var(i):
    e = [0] * NV; e[i] = 1
    return {tuple(e): F(1)}
def add(p, q):
    r = dict(p)
    for k, v in q.items(): r[k] = r.get(k, 0) + v
    return P(r)
def neg(p): return {k: -v for k, v in p.items()}
def sub(p, q): return add(p, neg(q))
def mul(p, q):
    r = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = tuple(x + y for x, y in zip(k1, k2))
            r[k] = r.get(k, 0) + v1 * v2
    return P(r)
def sc(x, p): return P({k: F(x) * v for k, v in p.items()})
def subst(p, i, q):
    """substitute variable i by polynomial q"""
    r = {}
    for k, v in p.items():
        term = const(v)
        for j, e in enumerate(k):
            base = q if j == i else var(j)
            for _ in range(e): term = mul(term, base)
        r = add(r, term)
    return r
def eq(p, q): return sub(p, q) == {}

a, b, c, t = var(0), var(1), var(2), var(3)
two, four = const(2), const(4)

# side-squared forms
Xa = sub(add(b, c), a)   # b+c-a  (= 4*Delta*cot alpha_a)
Xb = sub(add(a, c), b)
Xc = sub(add(a, b), c)
H = sub(sc(2, add(add(mul(a, b), mul(b, c)), mul(c, a))),
        add(add(mul(a, a), mul(b, b)), mul(c, c)))
ok = True
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name)
    ok = ok and cond

# A0: sum l^2 * (4 Delta cot) = H = 16 Delta^2  => Delta = (1/4) sum l^2 cot
check("A0 a*Xa+b*Xb+c*Xc == H", eq(add(add(mul(a, Xa), mul(b, Xb)), mul(c, Xc)), H))

# ---------- Case 1: 1<=a<=b<=2<=c, clip only c;  c = 2+t ----------
N1 = add(add(mul(a, Xa), mul(b, Xb)), mul(two, Xc))          # min(c,2)=2
s = add(a, b); d = sub(a, b)
H0 = sub(sub(sc(4, s), four), mul(d, d))
N1t = subst(N1, 2, add(two, t)); Ht1 = subst(H, 2, add(two, t))
check("C1 N == H0+(s-2)t", eq(N1t, add(H0, mul(sub(s, two), t))))
check("C1 H == H0+2(s-2)t-t^2", eq(Ht1, sub(add(H0, sc(2, mul(sub(s, two), t))), mul(t, t))))
dec1 = add(add(mul(H0, sub(H0, four)), sc(2, mul(mul(sub(s, two), sub(H0, four)), t))),
           mul(add(mul(sub(s, two), sub(s, two)), four), mul(t, t)))
check("C1 N^2-4H == H0(H0-4)+2(s-2)(H0-4)t+((s-2)^2+4)t^2",
      eq(sub(mul(N1t, N1t), sc(4, Ht1)), dec1))
# dH0/da = 4-2d, dH0/db = 4+2d (checked by exact finite difference identity:
# H0 is quadratic, so H0(a+h)-H0(a) = h*(4-2d) - h^2 exactly)
h = var(3)
check("C1 H0(a+h,b)-H0 == h(4-2d)-h^2",
      eq(sub(subst(H0, 0, add(a, h)), H0), sub(mul(h, sub(four, sc(2, d))), mul(h, h))))
check("C1 H0(a,b+h)-H0 == h(4+2d)-h^2",
      eq(sub(subst(H0, 1, add(b, h)), H0), sub(mul(h, add(four, sc(2, d))), mul(h, h))))
# H0 - 4 on the square: write a=1+x, b=1+y, x,y in [0,1]:
# H0-4 = 4x+4y-(x-y)^2 ; since |x-y|<=1 and (x-y)^2<=|x-y|<=x+y: H0-4 >= 3(x+y) >= 0
x, y = var(0), var(1)
H0xy = subst(subst(H0, 0, add(const(1), x)), 1, add(const(1), y))
check("C1 H0-4 == 4x+4y-(x-y)^2 (a=1+x,b=1+y)",
      eq(sub(H0xy, four), sub(sc(4, add(x, y)), mul(sub(x, y), sub(x, y)))))

# ---------- Case 2: 1<=a<=2<=b<=c, clip b and c ----------
N2 = add(add(mul(a, Xa), mul(two, Xb)), mul(two, Xc))
S = add(b, c)
check("C2 N == a(s-a+4), s=b+c", eq(N2, mul(a, add(sub(S, a), four))))
check("C2 H == 2as-a^2-(b-c)^2", eq(H, sub(sub(sc(2, mul(a, S)), mul(a, a)), mul(sub(b, c), sub(b, c)))))
# with s = 4+t:  N = N0 + a t,  2as-a^2 = N0 + 2 a t
N0 = mul(a, sub(const(8), a))
Nt2 = mul(a, add(sub(add(four, t), a), four))
check("C2 N(s=4+t) == N0+at", eq(Nt2, add(N0, mul(a, t))))
check("C2 2a(4+t)-a^2 == N0+2at", eq(sub(sc(2, mul(a, add(four, t))), mul(a, a)), add(N0, sc(2, mul(a, t)))))
dec2 = add(add(mul(N0, sub(N0, four)), sc(2, mul(mul(a, sub(N0, four)), t))), mul(mul(a, a), mul(t, t)))
bound2 = add(N0, sc(2, mul(a, t)))
check("C2 (N0+at)^2-4(N0+2at) == N0(N0-4)+2a(N0-4)t+a^2t^2",
      eq(sub(mul(Nt2, Nt2), sc(4, bound2)), dec2))
# N0-7 = (a-1)(7-a) >= 0 on [1,2]
check("C2 N0-7 == (a-1)(7-a)", eq(sub(N0, const(7)), mul(sub(a, const(1)), sub(const(7), a))))

# ---------- Case 3: 2<=a<=b<=c, clip all ----------
N3 = add(add(mul(two, Xa), mul(two, Xb)), mul(two, Xc))
S3 = add(add(a, b), c)
check("C3 N == 2s", eq(N3, sc(2, S3)))
sq = add(add(mul(a, a), mul(b, b)), mul(c, c))
check("C3 H == s^2-2(a^2+b^2+c^2)", eq(H, sub(mul(S3, S3), sc(2, sq))))
pairs = add(add(mul(sub(a, b), sub(a, b)), mul(sub(b, c), sub(b, c))), mul(sub(c, a), sub(c, a)))
check("C3 s^2/3 - H == (2/3)[(a-b)^2+(b-c)^2+(c-a)^2]",
      eq(sub(sc(F(1, 3), mul(S3, S3)), H), sc(F(2, 3), pairs)))
check("C3 N^2-4H == (8/3)s^2 + (8/3)[pair squares]",
      eq(sub(mul(N3, N3), sc(4, H)), add(sc(F(8, 3), mul(S3, S3)), sc(F(8, 3), pairs))))

# ---------- Part B: rational-coordinate triangles, q from definition ----------
def q_def(A, B, C):
    """q from the definition with signed cot = dot/|cross| at each vertex."""
    pts = [A, B, C]
    cross = (B[0]-A[0])*(C[1]-A[1]) - (B[1]-A[1])*(C[0]-A[0])
    area = abs(cross) / 2
    tot = F(0)
    sides = []
    for i in range(3):
        P0, P1, Q = pts[i], pts[(i+1) % 3], pts[(i+2) % 3]   # edge P0P1, opposite vertex Q
        l2 = (P0[0]-P1[0])**2 + (P0[1]-P1[1])**2
        u = (P0[0]-Q[0], P0[1]-Q[1]); v = (P1[0]-Q[0], P1[1]-Q[1])
        cot = (u[0]*v[0] + u[1]*v[1]) / abs(u[0]*v[1] - u[1]*v[0])
        tot += max(l2 - 2, F(0)) / 4 * cot
        sides.append(l2)
    return area - tot, area, sides

def q_formula(sides, area):
    A_, B_, C_ = sides
    Nv = (min(A_, 2)*(B_+C_-A_) + min(B_, 2)*(A_+C_-B_) + min(C_, 2)*(A_+B_-C_))
    return Nv / (16*area), Nv

rng = random.Random(20260925)
n_tested = n_hyp = 0; minq = None; argmin = None; bad = 0; mism = 0
def test(A, B, C):
    global n_tested, n_hyp, minq, argmin, bad, mism
    cr = (B[0]-A[0])*(C[1]-A[1]) - (B[1]-A[1])*(C[0]-A[0])
    if cr == 0: return
    qd, area, sides = q_def(A, B, C)
    qf, Nv = q_formula(sides, area)
    n_tested += 1
    if qd != qf: mism += 1
    if min(sides) >= 1 and max(sides) >= 2:
        n_hyp += 1
        if Nv <= 0 or qd < F(1, 2): bad += 1
        if minq is None or qd < minq: minq, argmin = qd, (A, B, C)

# random triangles, denominators up to 16, coordinates in [-4,4]
for _ in range(6000):
    pts = [(F(rng.randint(-64, 64), rng.choice([1, 2, 4, 8, 16])), F(rng.randint(-64, 64), rng.choice([1, 2, 4, 8, 16]))) for _ in range(3)]
    test(*pts)
# targeted families: near-degenerate obtuse (1,1,c^2->4), threshold, long edges
O = (F(0), F(0))
for k in range(1, 200):
    eps = F(1, 10**k if k < 30 else 10**30)
    test(O, (F(2), F(0)), (F(1), eps))                    # sides^2: 1+eps^2,1+eps^2,4
for k in range(1, 50):
    test(O, (F(1), F(0)), (F(0), F(1)))                   # 1,1,2 equality case
    test(O, (F(1), F(0)), (F(1, k), F(1)))                # one leg 1, obtuse/acute families
    test(O, (F(k), F(0)), (F(k, 2), F(1, k)))             # very long flat triangles
    test(O, (F(1), F(0)), (F(1) + F(1, k), F(1, 1)))
eqcase = q_def(O, (F(1), F(0)), (F(0), F(1)))[0]
check("B normalization: q_def == N/(16 Delta) on all %d rational triangles" % n_tested, mism == 0)
check("B q>=1/2 and N>0 on all %d hypothesis triangles" % n_hyp, bad == 0)
check("B right isosceles (1,1,2): q == 1/2 exactly", eqcase == F(1, 2))
print("min q over hypothesis triangles:", minq, "=", float(minq), "at", [(str(p[0]), str(p[1])) for p in argmin])
# control: hypothesis 'some side >= sqrt2' is necessary (not a packing; no packing claim)
qd, area, sides = q_def(O, (F(1), F(0)), (F(1, 2), F(7, 8)))
check("B control: sides^2 %s all in [1,2), q = %s < 1/2 (short case needs TRIANGLE-AREA)" % ([str(x) for x in sides], qd),
      min(sides) >= 1 and max(sides) < 2 and qd == F(7, 16))
print("ALL PASS" if ok else "SOME FAIL")
