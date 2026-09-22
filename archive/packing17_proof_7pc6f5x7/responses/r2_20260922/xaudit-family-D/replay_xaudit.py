"""
xaudit-family-D : INDEPENDENT Fraction-only replay of every numerical claim of worker family-D.
Nothing imported from the worker's directory.  All decisions are Fraction comparisons.
Floats appear only in print statements "for the eye".
"""
from fractions import Fraction as F
import sys

DEN = 10**32
def rdn(x): return F((x.numerator * DEN) // x.denominator, DEN)
def rup(x): return -rdn(-x)

# ---------- pi : two independent Machin-type formulae, tail bounded by first omitted term ----------
def atan_recip_enc(n, terms=45):
    x = F(1, n); s = F(0)
    for k in range(terms):
        s += F((-1)**k, 2*k+1) * x**(2*k+1)
    tail = x**(2*terms+1) / (2*terms+1)          # first omitted term (alternating, decreasing)
    return s - tail, s + tail
def pi_machin():
    a, b = atan_recip_enc(5), atan_recip_enc(239)
    return rdn(16*a[0] - 4*b[1]), rup(16*a[1] - 4*b[0])
def pi_euler():
    a, b = atan_recip_enc(2, 120), atan_recip_enc(3, 120)
    return rdn(4*(a[0]+b[0])), rup(4*(a[1]+b[1]))
PM = pi_machin(); PE = pi_euler()
assert PM[0] < PE[1] and PE[0] < PM[1], "pi enclosures inconsistent"
PI_LO, PI_HI = max(PM[0], PE[0]), min(PM[1], PE[1])
assert F(3141592653589793, 10**15) < PI_LO < PI_HI < F(3141592653589794, 10**15)

def cos_enc(x, n=25):
    assert 0 <= x <= 1
    s = F(0); term = F(1)
    for k in range(n):
        s += term; term = -term * x*x / ((2*k+1)*(2*k+2))
    return rdn(s - abs(term)), rup(s + abs(term))
def sin_enc(x, n=25):
    assert 0 <= x <= 1
    s = F(0); term = x
    for k in range(n):
        s += term; term = -term * x*x / ((2*k+2)*(2*k+3))
    return rdn(s - abs(term)), rup(s + abs(term))
def rad_enc(deg):
    d = F(deg); assert 0 <= d <= 45
    return rdn(d*PI_LO/180), rup(d*PI_HI/180)
def trig_deg(deg):
    """(cos_lo, cos_hi, sin_lo, sin_hi) for a nonnegative rational degree value <= 45"""
    rlo, rhi = rad_enc(deg)
    return cos_enc(rhi)[0], cos_enc(rlo)[1], sin_enc(rlo)[0], sin_enc(rhi)[1]
def w_deg(deg):
    clo, chi, slo, shi = trig_deg(deg)
    return rdn(clo+slo), rup(chi+shi)
def w_rad(x):
    clo, chi = cos_enc(x); slo, shi = sin_enc(x)
    return rdn(clo+slo), rup(chi+shi)

V = F(11689, 2500)
U_LO = F(46755300936045509, 10**16); U_HI = F(46755300936045510, 10**16)   # from (E1)

results = []
def rec(name, ok, note=""):
    results.append((name, ok)); print("  [%s] %s %s" % ("PASS" if ok else "FAIL", name, note))

print("pi in [%.32f, %.32f]" % (float(PI_LO), float(PI_HI)))
print("=== T1/T1a/T1b : five-chain bound 2 + 3/w(b) ===")
def fivechain_enc(bdeg):
    wlo, whi = w_deg(bdeg); return 2 + 3/whi, 2 + 3/wlo
for bdeg, expV, expU in ((F(13,2),True,True),(F(7),True,True),(F(36,5),True,True),(F(186,25),True,True),
                         (F(149,20),True,True),(F(373,50),False,False),(F(15,2),False,False),(F(8),False,False)):
    lo, hi = fivechain_enc(bdeg)
    gtV = lo > V; gtU = lo > U_HI
    # for the "False" cases make sure it is provably below (hi < V) not merely undecided
    if not expV: gtV_ok = (hi < V) and (hi < U_LO)
    else: gtV_ok = gtV and gtU
    rec("five-chain b=%s deg: [%.9f, %.9f] >V:%s >U:%s" % (bdeg, float(lo), float(hi), gtV, gtU),
        gtV_ok, "(expected >V:%s)" % expV)
lo745 = fivechain_enc(F(149,20))[0]
print("  C1 margin over V = %.4e ; over U_HI = %.4e" % (float(lo745 - V), float(lo745 - U_HI)))
rec("C1: 2+3/w(7.45deg) > V", lo745 > V); rec("C1': 2+3/w(7.45deg) > U", lo745 > U_HI)
# gap-band values from TYPED_CELL_AUDIT.tex (exact terminating rationals quoted there)
gap = {"A": (F(7), F(4685136,10**6)), "B": (F(7), F(4678204,10**6)), "C": (F(36,5), F(4677880,10**6)), "D": (F(13,2), F(4682206,10**6))}
for k,(bd,gb) in gap.items():
    lo = fivechain_enc(bd)[0]
    rec("T1b domain %s: five-chain %.6f > gap-band %.6f" % (k, float(lo), float(gb)), lo > gb)
# supersession of (L2): 2+3/w(d) > 1+4/w(d) iff w(d) > 1 : check at d = 7.45 and at delta*
for d in (F(149,20), F(53116153950133, 10**13)):
    wlo, whi = w_deg(d)
    rec("2+3/w(%s) > 1+4/w(same)  (w_lo=%.6f > 1)" % (float(d), float(wlo)), wlo > 1)
# all-tilted general form (my own extension check, not claimed by D at these values): min cost on +-[a,b] = w(a)+1/w(a)+3/w(b)
def alltilted_lo(a, b):
    walo, wahi = w_deg(a); wblo, wbhi = w_deg(b)
    # w + 1/w increasing in w for w>=1 : lower bound uses walo
    return walo + 1/walo + 3/wbhi
for a,b in ((F(6),F(15,2)),(F(73,10),F(76,10)),(F(6),F(8))):
    lo = alltilted_lo(a,b)
    print("  (info) general T1 on all-tilted +-[%s,%s]: cost_min >= %.6f  >V: %s" % (a,b,float(lo), lo > V))

print("=== T2 : count-restricted corollary instances ===")
w64 = w_rad(F(1,64))
def count_lo(m, wd, wb):
    mm = min(m,3); return 2 + mm/wb[1] + (3-mm)/wd[1]
for name, wd, wb, m, exp in (("K1 d=1/64rad m=2 b=11.7", w64, w_deg(F(117,10)), 2, True),
                              ("K2 d=3deg m=2 b=10", w_deg(3), w_deg(10), 2, True),
                              ("K3 d=1deg m=2 b=11.5", w_deg(1), w_deg(F(23,2)), 2, True),
                              ("K4 CONTROL d=1/64rad m=2 b=12", w64, w_deg(12), 2, False)):
    lo = count_lo(m, wd, wb)
    if exp: ok = lo > V
    else:
        hi = 2 + min(m,3)/wb[0] + (3-min(m,3))/wd[0]; ok = hi < V
    rec("%s : bound >= %.9f  (>V expected %s)" % (name, float(lo), exp), ok)

print("=== T3 : rotated-frame variant instances ===")
def rot_excluded(a, b, L):
    a, b = F(a), F(b); phi = (a+b)/2; eta = (b-a)/2
    wa = w_deg(a); wphi = w_deg(phi); weta = w_deg(eta)
    lhs_hi = (L - wa[0]) * wphi[1]; rhs_lo = 4/weta[1]
    lhs_lo = (L - wa[1]) * wphi[0]; rhs_hi = 4/weta[0]
    return lhs_hi < rhs_lo, lhs_lo > rhs_hi, lhs_hi, rhs_lo
for name, a, b, exp in (("R1 [7.3,7.6]", F(73,10), F(76,10), True), ("R2 [3,6]", 3, 6, True), ("R3 CONTROL [6,8]", 6, 8, False)):
    exc, provably_not, lhs, rhs = rot_excluded(a, b, V)
    ok = exc if exp else provably_not
    rec("%s : (V-w(a))w(phi) <= %.6f vs 4/w(eta) >= %.6f excluded=%s (expected %s)" % (name, float(lhs), float(rhs), exc, exp), ok)

print("=== W1/W2/W2'/W3 : witness replays (my own construction) ===")
def typed_family(bdeg, L):
    """A-T-T-T-A columns, four rows. A: tilt 0 (box 1, width 1). T: tilt bdeg, box bT (upper bound), width wT (upper bound)."""
    wlo, whi = w_deg(bdeg); bT = 1/wlo; wT = whi
    xs = [F(1,2), 1 + bT/2, 1 + 3*bT/2, 1 + 5*bT/2, F(3,2) + 3*bT]
    pts = []
    for k in (0,4):
        for r in range(4): pts.append((xs[k], F(1,2)+r, F(1), F(1), 'A'))
    for k in (1,2,3):
        for r in range(4): pts.append((xs[k], wT/2 + r*bT, bT, wT, 'T'))
    return pts
def check_box(pts, L):
    n = len(pts); cont = True; pairs = 0; sep_ok = True; bad = []
    for (x,y,b,w,_) in pts:
        if not (x - w/2 >= 0 and x + w/2 <= L and y - w/2 >= 0 and y + w/2 <= L): cont = False
    for i in range(n):
        for j in range(i+1,n):
            xi,yi,bi,wi,_ = pts[i]; xj,yj,bj,wj,_ = pts[j]; s = (bi+bj)/2; pairs += 1
            if not (abs(xi-xj) >= s or abs(yi-yj) >= s): sep_ok = False; bad.append((i,j))
    return cont, sep_ok, pairs, n*(n-1)//2, bad
for name, bdeg, L, exp in (("W1 b=7.5 L=V", F(15,2), V, True), ("W1' b=7.46 L=V", F(373,50), V, True),
                           ("W2 b=7 L=4.692", F(7), F(4692,1000), True), ("W2' CONTROL b=7 L=V", F(7), V, False),
                           ("CONTROL b=7.45 L=V", F(149,20), V, False)):
    pts = typed_family(bdeg, L); cont, sep, pairs, tot, bad = check_box(pts, L)
    feas = cont and sep and pairs == tot
    rec("%s : %d pts, pairs %d/%d, containment %s, separation %s -> feasible %s (expected %s)" % (name, len(pts), pairs, tot, cont, sep, feas, exp), feas == exp)
# OVERLAP: two same-tilt squares at displacement (bT, 0): both edge-normal projections fail to separate
for bdeg in (F(15,2), F(7)):
    clo, chi, slo, shi = trig_deg(bdeg); wlo, whi = w_deg(bdeg); bT = 1/wlo
    a1 = bT*chi; a2 = bT*shi
    rec("OVERLAP b=%s : bT*cos <= %.6f <1 and bT*sin <= %.6f <1 (interiors intersect)" % (bdeg, float(a1), float(a2)), a1 < 1 and a2 < 1)
# W3: uniform five-constant relaxation, domain [-3,3] u +-[6,7], constants per TYPED_CELL_AUDIT.tex (upper bounds)
def uniform_w3(L):
    d, a, b = F(3), F(6), F(7)
    wd = w_deg(d); wbd = w_deg(b-d); wb = w_deg(b); w2a = w_deg(2*a); wa = w_deg(a)
    alpha = 1/wd[0]; beta = (1+wbd[1])/(2*wb[0]); q = 1/wb[0]; rho = (1+w2a[1])/(2*wb[0]); eps = (wa[1]-1)/2
    e = F(1,2) + eps
    pts = [(e+i*q, e+j*q, 'T') for i in range(4) for j in range(4)]
    yA = e + 3*q + beta
    pts += [(F(1,2)+k*alpha, yA, 'A') for k in range(4)]
    pts += [(yA, F(1,2)+k*alpha, 'A') for k in range(3)]
    cont = True; sep = True; pairs = 0
    for (x,y,t) in pts:
        lo = F(1,2) + (eps if t=='T' else 0); hi = L - lo
        if not (lo <= x <= hi and lo <= y <= hi): cont = False
    for i in range(len(pts)):
        for j in range(i+1,len(pts)):
            xi,yi,ti = pts[i]; xj,yj,tj = pts[j]; pairs += 1
            s = alpha if ti==tj=='A' else (q if ti==tj=='T' else beta)
            if not (abs(xi-xj) >= s or abs(yi-yj) >= s): sep = False
    # also: the gap-band theorem's own bound on this domain (must be < V, else W3 would contradict it)
    C1 = min(alpha, beta, q+eps, rho+eps); C2 = min(alpha, beta, q, rho)
    gb = 1 + 2*C1 + 2*C2
    return cont, sep, pairs, len(pts), gb, (alpha,beta,q,rho,eps)
cont, sep, pairs, n, gb, consts = uniform_w3(V)
rec("W3 uniform delta=3 band[6,7] L=V : %d pts, pairs %d/%d, containment %s, separation %s" % (n, pairs, n*(n-1)//2, cont, sep), cont and sep and pairs == n*(n-1)//2)
print("     constants(upper) alpha %.6f beta %.6f q %.6f rho %.6f eps %.6f ; gap-band bound on this domain (upper) %.6f < V: %s" % tuple([float(c) for c in consts] + [float(gb), gb < V]))

print("=== misc exact facts quoted ===")
rec("V > U_HI", V > U_HI); rec("2+3/w(7.45) - V = 5.846e-5 (D's margin) reproduced", abs((lo745 - V) - F(5846,10**8)) < F(1,10**8))

done = sum(1 for _,ok in results if ok); total = len(results)
print("DONE %d/%d checks PASS" % (done, total))
sys.exit(0 if done == total else 1)
