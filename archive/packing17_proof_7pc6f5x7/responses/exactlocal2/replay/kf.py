"""K = Q[t]/(P_t) implemented on python-flint fmpq_poly (C speed), with a
certified sign test at the real root t0 in [3/8,1/2]."""
from flint import fmpq_poly, fmpq, fmpz, arb, ctx
from fractions import Fraction as F

PT_ASC = [-2,-4,-7,20,68,132,-20,-380,-360,-116,190,60,268,236,92,44,26,8,1]
P = fmpq_poly(PT_ASC)
DEG = 18

def mk(coeffs_asc):
    return fmpq_poly([fmpq(c.numerator, c.denominator) if isinstance(c,F) else fmpq(c)
                      for c in coeffs_asc]) % P
ZERO = fmpq_poly([0]); ONE = fmpq_poly([1])
def kmul(a,b): return (a*b) % P
def kadd(a,b): return a+b
def ksub(a,b): return a-b
def kneg(a): return -a
def kzero(a): return a == ZERO
def kconst(c): return fmpq_poly([fmpq(c.numerator,c.denominator) if isinstance(c,F) else fmpq(c)])
def kinv(a):
    g,s,t = a.xgcd(P)
    assert g.degree()==0 and g != ZERO, "not invertible"
    return (s / g[0]) % P
def kdiv(a,b): return kmul(a, kinv(b))

# ---------------- certified isolating interval for t0 -------------------------
def _sign_at_rational(x):
    """exact sign of P(x) for rational x, by exact Fraction Horner."""
    r = F(0)
    for c in reversed(PT_ASC): r = r*x + c
    return (r>0)-(r<0)

_LO, _HI = F(3,8), F(1,2)
assert _sign_at_rational(_LO)*_sign_at_rational(_HI) < 0
for _ in range(240):                      # bisect to width < 2^-240
    m = (_LO+_HI)/2
    s = _sign_at_rational(m)
    if s == 0: raise RuntimeError("rational root")
    if s*_sign_at_rational(_LO) > 0: _LO = m
    else: _HI = m
LO, HI = _LO, _HI                          # certified: P(LO)*P(HI)<0, unique root inside

ctx.prec = 400
T0 = arb(fmpq(LO.numerator,LO.denominator)).union(arb(fmpq(HI.numerator,HI.denominator)))

def _interval_horner(coeffs_asc, lo, hi):
    """exact rational interval Horner of sum c_i x^i over [lo,hi]; returns (min,max) bounds."""
    a, b = F(0), F(0)
    for c in reversed(coeffs_asc):
        # multiply [a,b] by [lo,hi]
        cands = [a*lo, a*hi, b*lo, b*hi]
        a, b = min(cands), max(cands)
        a += c; b += c
    return a, b

def ksign(a, _depth=0):
    """certified sign of a(t0). arb first (fast), exact rational bisection fallback."""
    if a == ZERO: return 0
    co = [fmpq(a[i]) for i in range(a.degree()+1)]
    v = arb(0)
    for c in reversed(co): v = v*T0 + arb(c)
    if v > 0: return 1
    if v < 0: return -1
    # fallback: exact rational interval Horner with bisection of the root interval
    cf = [F(int(c.p), int(c.q)) for c in co]
    lo, hi = LO, HI
    for _ in range(4000):
        A,B = _interval_horner(cf, lo, hi)
        if A > 0: return 1
        if B < 0: return -1
        m = (lo+hi)/2
        s = _sign_at_rational(m)
        if s == 0: raise RuntimeError("rational root")
        if s*_sign_at_rational(lo) > 0: lo = m
        else: hi = m
    raise RuntimeError("sign undecided (element may be zero at t0 but nonzero in K)")

def kfloat(a):
    co=[fmpq(a[i]) for i in range(a.degree()+1)] if a!=ZERO else [fmpq(0)]
    v=arb(0)
    for c in reversed(co): v=v*T0+arb(c)
    return float(v.mid())
