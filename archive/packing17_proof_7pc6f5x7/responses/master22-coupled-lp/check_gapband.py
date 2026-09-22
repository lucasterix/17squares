"""
STANDALONE EXACT CHECKER  --  GAP-BAND EXCLUSION THEOREM  (17 unit squares)

No floating point anywhere.  Only fractions.Fraction.  No solver, no numpy,
no producer library.  Every transcendental quantity is replaced by a rational
OUTWARD enclosure proved from an alternating series with a term-wise remainder
bound.

THEOREM CERTIFIED HERE
----------------------
Let  w(t) = |cos t| + |sin t|   (even, pi/2-periodic, increasing on [0,pi/4]).
Fix rational degree parameters  delta < a <= b  with  b <= 45  and put

    D = [-delta,delta]  u  [a,b]  u  [-b,-a]      (degrees, mod 90).

Let  Q_i = c_i + R_{th_i} Q,  Q = [-1/2,1/2]^2,  i = 1..N  with N >= 17, be an
admissible packing in [0,L]^2 (containment + pairwise disjoint interiors) whose
every tilt representative th_i in [-45,45] deg lies in D.  Then

    L  >=  1 + 2*C1 + 2*C2

for any rationals C1,C2 satisfying the eight inequalities checked below.

The four ingredients (all lower-bounded rationally):
    alpha = min over the near-axis band pairs    of p        = 1/w(delta)
    beta  = min over near-axis x tilted  pairs   of p
    gamma = min over same-sign tilted pairs      of p        = 1/w(b)
    pmp   = min over opposite-sign tilted pairs  of p
    eps   = (w(a) - 1)/2          (the wall inset enjoyed by a TILTED square)
where  p(t,t') = (1 + w(t-t')) / (2*max(w(t),w(t'))).

Run:  python3 check_gapband.py
"""
from fractions import Fraction as F

# ------------------------------------------------- outward rounding --------
# Exact fractions built from long series carry astronomically large
# denominators.  Rounding every enclosure OUTWARD to a fixed denominator keeps
# the arithmetic fast and can only WEAKEN the certificate, never strengthen it.
DEN = 10 ** 25

def rdown(x):
    """largest rational with denominator DEN that is <= x"""
    n, d = (x * DEN).numerator, (x * DEN).denominator
    return F(n // d, DEN)

def rup(x):
    """smallest rational with denominator DEN that is >= x"""
    return -rdown(-x)

# ----------------------------------------------------------------- pi ------
def _atan_inv(n, terms):
    """outward rational enclosure of arctan(1/n), n >= 2 integer.
    Alternating series with strictly decreasing terms => consecutive partial
    sums bracket the limit."""
    x = F(1, n)
    s = F(0)
    brackets = []
    for k in range(terms):
        s += F((-1) ** k, 2 * k + 1) * x ** (2 * k + 1)
        brackets.append(s)
    lo, hi = min(brackets[-1], brackets[-2]), max(brackets[-1], brackets[-2])
    return rdown(lo), rup(hi)

def pi_enclosure(terms=30):
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239)."""
    a5lo, a5hi = _atan_inv(5, terms)
    a239lo, a239hi = _atan_inv(239, terms)
    return rdown(16 * a5lo - 4 * a239hi), rup(16 * a5hi - 4 * a239lo)

PI_LO, PI_HI = pi_enclosure()

# ------------------------------------------------------- cos / sin ---------
def _cos_bracket(x, terms=24):
    """x rational >= 0 with x <= 1: alternating Taylor, consecutive partial
    sums bracket cos(x)."""
    assert 0 <= x <= 1
    s = F(0); fact = F(1); brackets = []
    for k in range(terms):
        if k: fact *= (2 * k - 1) * (2 * k)
        s += F((-1) ** k) * x ** (2 * k) / fact
        brackets.append(s)
    return rdown(min(brackets[-1], brackets[-2])), rup(max(brackets[-1], brackets[-2]))

def _sin_bracket(x, terms=24):
    assert 0 <= x <= 1
    s = F(0); fact = F(1); brackets = []
    for k in range(terms):
        if k: fact *= (2 * k) * (2 * k + 1)
        s += F((-1) ** k) * x ** (2 * k + 1) / fact
        brackets.append(s)
    return rdown(min(brackets[-1], brackets[-2])), rup(max(brackets[-1], brackets[-2]))

def rad(deg):
    """enclosure [lo,hi] of deg*pi/180 for rational deg >= 0"""
    d = F(deg)
    assert d >= 0
    return rdown(d * PI_LO / 180), rup(d * PI_HI / 180)

_WCACHE = {}
def w_bounds(deg):
    """outward enclosure of w(deg) = cos+sin for rational deg in [0,45].
    cos decreasing and sin increasing on [0,pi/2]."""
    d = F(deg)
    assert 0 <= d <= 45
    if d in _WCACHE: return _WCACHE[d]
    rlo, rhi = rad(d)
    clo, _ = _cos_bracket(rhi)          # cos(r) >= cos(rhi) >= clo
    _, chi = _cos_bracket(rlo)          # cos(r) <= cos(rlo) <= chi
    slo, _ = _sin_bracket(rlo)
    _, shi = _sin_bracket(rhi)
    res = (rdown(clo + slo), rup(chi + shi))    # (w_lo, w_hi)
    _WCACHE[d] = res
    return res

# ----------------------------------------------------- the certificate -----
def floor_frac(x, den=10 ** 6):
    """largest rational with denominator `den` that is <= x (never rounds up)"""
    return F((x * den).numerator // (x * den).denominator, den)


def certify(delta, a, b, L_target, C1=None, C2=None, K=64, verbose=True):
    """C1,C2 default to the largest admissible values truncated to 1e-6, so the
    certificate is never stronger than the exactly proved bounds allow."""
    delta, a, b, L_target = map(F, (delta, a, b, L_target))
    assert 0 <= delta < a <= b <= 45, "need 0 <= delta < a <= b <= 45"
    assert b + delta <= 45, "w monotone on [0,45] is used for t-s up to b+delta"
    assert 2 * b <= 90, "opposite-sign tilted difference must stay within a period"

    # ---- alpha = 1/w(delta)  (worst near-axis/near-axis pair: both at delta)
    wdlo, wdhi = w_bounds(delta)
    alpha_lo = 1 / wdhi

    # ---- gamma = 1/w(b)      (worst same-sign tilted pair: both at b)
    wblo, wbhi = w_bounds(b)
    gamma_lo = 1 / wbhi

    # ---- eps = (w(a)-1)/2    (tilted squares are inset by this much)
    walo, wahi = w_bounds(a)
    eps_lo = (walo - 1) / 2

    # ---- beta: min over t in [a,b], s in [-delta,delta] of
    #              (1 + w(t-s)) / (2 w(t)).
    # w increasing on [0,45] => the numerator is minimal at s = +delta, and on a
    # subinterval [t_k,t_{k+1}] we use  num >= 1 + w(t_k - delta),
    #                                   den <= 2 w(t_{k+1}).
    beta_lo = None
    for k in range(K):
        t0 = a + (b - a) * F(k, K)
        t1 = a + (b - a) * F(k + 1, K)
        nlo, _ = w_bounds(t0 - delta)
        _, dhi = w_bounds(t1)
        v = (1 + nlo) / (2 * dhi)
        beta_lo = v if beta_lo is None else min(beta_lo, v)

    # ---- pmp: opposite-sign tilted pair, difference t+t' in [2a, 2b] (<=90).
    # If 2b <= 45 use monotonicity of w directly; else fall back on w >= 1.
    if 2 * b <= 45:
        n2lo, _ = w_bounds(2 * a)
        pmp_lo = (1 + n2lo) / (2 * wbhi)
    else:
        pmp_lo = 1 / wbhi          # w(.) >= 1 always

    # ---- the grid half-widths --------------------------------------------
    # boundary columns/rows (index 1 and 4) may use the tilted inset eps;
    # interior columns/rows (2 and 3) may not.
    if C1 is None:
        C1 = floor_frac(min(alpha_lo, beta_lo, gamma_lo + eps_lo, pmp_lo + eps_lo))
    if C2 is None:
        C2 = floor_frac(min(alpha_lo, beta_lo, gamma_lo, pmp_lo))
    C1, C2 = F(C1), F(C2)

    checks = [
        ("C1 <= alpha            (AA pair, boundary cell)", C1 <= alpha_lo),
        ("C1 <= beta             (AT pair, boundary cell)", C1 <= beta_lo),
        ("C1 - eps <= gamma      (TT same sign, boundary)", C1 - eps_lo <= gamma_lo),
        ("C1 - eps <= pmp        (TT opp. sign, boundary)", C1 - eps_lo <= pmp_lo),
        ("C2 <= alpha            (AA pair, interior cell)", C2 <= alpha_lo),
        ("C2 <= beta             (AT pair, interior cell)", C2 <= beta_lo),
        ("C2 <= gamma            (TT same sign, interior)", C2 <= gamma_lo),
        ("C2 <= pmp              (TT opp. sign, interior)", C2 <= pmp_lo),
        ("2*C1 + 2*C2 >= L_target - 1   (grid covers)    ", 2 * C1 + 2 * C2 >= L_target - 1),
    ]
    ok = all(c for _, c in checks)
    if verbose:
        print("domain  D = [-%s,%s] u +-[%s,%s] degrees" % (delta, delta, a, b))
        print("exact rational lower bounds (printed as decimals ONLY for the eye):")
        for nm, v in (("alpha", alpha_lo), ("beta ", beta_lo), ("gamma", gamma_lo),
                      ("pmp  ", pmp_lo), ("eps  ", eps_lo)):
            print("   %s >= %s  ~ %.12f" % (nm, v.limit_denominator(10**12), float(v)))
        print("   C1 = %s  C2 = %s" % (C1, C2))
        print("   1 + 2C1 + 2C2 = %s ~ %.12f" % (1 + 2 * C1 + 2 * C2, float(1 + 2 * C1 + 2 * C2)))
        for nm, c in checks:
            print("   [%s] %s" % ("PASS" if c else "FAIL", nm))
        print("   VERDICT: %s" % ("all inequalities hold" if ok else "NOT ESTABLISHED"))
    return ok, dict(alpha=alpha_lo, beta=beta_lo, gamma=gamma_lo, pmp=pmp_lo, eps=eps_lo)


if __name__ == "__main__":
    print("pi in [%s , %s]  (width ~ %.3e)" % (PI_LO.limit_denominator(10**15),
          PI_HI.limit_denominator(10**15), float(PI_HI - PI_LO)))
    print()
    print("=" * 74)
    print("CERTIFICATE A  -- THE BRIEF'S OWN BOX (delta=1/2, band [6,7])")
    print("=" * 74)
    okA, _ = certify(delta=F(1, 2), a=6, b=7, L_target=F(46756, 10000))
    print()
    print("=" * 74)
    print("CERTIFICATE B  -- widest in a: band starts just above delta* = 5.31162")
    print("=" * 74)
    okB, _ = certify(delta=1, a=F(535, 100), b=7, L_target=F(46756, 10000))
    print()
    print("=" * 74)
    print("CERTIFICATE C  -- widest in b at delta = 1/2")
    print("=" * 74)
    okC, _ = certify(delta=F(1, 2), a=6, b=F(72, 10), L_target=F(46756, 10000))
    print()
    print("=" * 74)
    print("NEGATIVE CONTROL 1 -- must FAIL: the gap is removed (delta=5, a=5.01)")
    print("=" * 74)
    okN1, _ = certify(delta=5, a=F(501, 100), b=7, L_target=F(46756, 10000))
    print()
    print("=" * 74)
    print("NEGATIVE CONTROL 2 -- must FAIL: band pushed out to 8 degrees")
    print("=" * 74)
    okN2, _ = certify(delta=1, a=F(535, 100), b=8, L_target=F(46756, 10000))
    print()
    print("=" * 74)
    print("NEGATIVE CONTROL 3 -- must FAIL: eps credited to INTERIOR cells too")
    print("=" * 74)
    print("(re-run of certificate A with C2 raised to gamma+eps, which is the")
    print(" exact error the interior/boundary distinction forbids)")
    okN3, _ = certify(delta=F(1, 2), a=6, b=7, L_target=F(46756, 10000),
                      C1=F(9450, 10000), C2=F(9460, 10000))
    print()
    print("SUMMARY: A=%s B=%s C=%s | controls (all want False): %s %s %s"
          % (okA, okB, okC, okN1, okN2, okN3))
    assert okA and okB and okC, "A CERTIFICATE FAILED"
    assert not (okN1 or okN2 or okN3), "A NEGATIVE CONTROL WRONGLY PASSED"
    print("CHECKER SELF-TEST PASSED (3 certificates, 3 negative controls)")
