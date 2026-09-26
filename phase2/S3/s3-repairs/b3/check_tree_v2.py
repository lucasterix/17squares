#!/usr/bin/env python3
"""check_tree_v2.py  --  independent re-verification, version 2, of the certificate trees of
pocket_theorem.tex (phase1/B/b3-max-tilt).  Written for phase2/S3/s3-repairs (plan item S3.2).

What changed against b3's check_tree.py (v1), as demanded by the review rev-b3-pocket:
 (a) MODE-CORRECT W test.  W1 = (X_r - 1) cos(phi) + (L - 1 - Y_q) sin(phi) - 1 is evaluated with the
     L, X_r, Y_q of the tree's mode:
        chain-tight (L = f(theta)): the closed forms g2 = L-1-Y_q = 2t^2/(1-t^2), g3 = X_r-1 = t(t+1)^2/(1+t^2)
                                    are IDENTITIES here and may be used (intersected with the direct formula);
        NONTIGHT (L = U):           direct formula at L = U, chain positions u_k with the slack span [0, Sigma^+];
        EXT:                        clamped X_r^cl = max(X_r, x(V1(S0(P0))) - 1)   (Remark clamp);
        YQGEN:                      general Y_q^gen (Remark yqgen).
     v1 used the chain-tight closed forms in every mode (weaker inequality in NONTIGHT/EXT/YQGEN).
 (b) THEOREM DATA HARD-CODED: theta-domain, phi- and centre-domains, R_loc, mode flags, admissible
     certificate types and the SHA-256 of each certificate file.  The JSON header is only COMPARED with
     these values; any mismatch is a failure (exit code 1).  (v1 read domain, R_loc and modes from the JSON.)
 (c) Every leaf is rebuilt by replaying the DFS token list (bisection at (lo+hi)/2 in IEEE double, exactly as
     the generator) and re-verified; integer counts per certificate type; exit code 0 iff all verify.
 Arithmetic: numpy float64 interval arithmetic with outward rounding (nextafter) after EVERY operation.
 sin/cos are enclosed RIGOROUSLY at every float endpoint with mpmath.iv (90 bits) and extended to boxes by
 monotonicity (no libm trust; v1 used libm + a 1e-12 allowance).  sin/cos(phi - theta) via the addition
 theorem from these enclosures.  The SAT test works with rectangles in their own frame (xy or (u,v)) and
 projections on the four candidate axes; S7's own extent via half-widths.  U from an own exact rational
 isolating interval of t0 (Sturm count via sympy) -- no code shared with b3 or with the reviewer.

Usage:
  python check_tree_v2.py --tree NAME TREE.json [options]      NAME in A, B3, C, D, NT_A, NT_B, NT_C
options (negative controls / diagnostics only; the theorem run uses none of them):
  --perturb-struts D   shift the strut bounds P3, P8, P0 by D (negative control: must FAIL for D = -0.01)
  --w1-only            W certificate may use W1 only (control for the mode-blind W1)
  --w-formula blind    use v1's mode-blind chain-tight W1 in every mode (control only; never valid)
  --no-subdiv          no checker-side subdivision of leaves that do not verify directly
  --skip-hash          do not require the pinned SHA-256 (used to show that the header pinning alone
                       rejects tampered trees)
  --no-header-compare  do not compare the JSON header (used to show that the leaf test alone rejects T3)
  --summary OUT.json   write a machine-readable summary
Exit codes: 0 all verified; 1 verification failure; 2 usage / input error.
"""
import sys, os, json, hashlib, time, argparse
from fractions import Fraction as Fr
import numpy as np
import mpmath
from mpmath import iv, mp

# --------------------------------------------------------------------------------------------------
# 1. Hard-coded theorem data (pocket_theorem.tex, Lemma local, Lemma global, Lemma small, Thm nontight)
# --------------------------------------------------------------------------------------------------
TH_32DEG = 0.5585053606381855        # theta_lo = 32 deg (Lemma global)
TH_HI = 0.8761                       # theta_hi > theta_0 (Lemma global)
PHI_DOM = (-0.001, 1.5708)           # full period of S7's orientation mod 90 deg
C_DOM = (0.5, 4.2)                   # centre box (C in [1/2, L-1/2]^2, L < 4.7)
TH0F, PHI0F, CX0F, CY0F = 0.8760687339766656, 0.6392056569382095, 1.430456380947585, 3.372493861493854
R_LOC = ((TH0F - 0.01, TH0F + 0.01), (PHI0F - 0.02, PHI0F + 0.02),
         (CX0F - 0.04, CX0F + 0.04), (CY0F - 0.04, CY0F + 0.04))       # Lemma local
BASE_CERTS = ('O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH', 'C', 'W')
THEOREM_TREES = {
    'A':    dict(file='tree_A.json',   theta=(TH_32DEG, 0.75), nt=False, ext=False, yqgen=False, extra=(),
                 sha256='51cda59e5b3594c6d98a59f9296c3633c64a9ccb986e31ad1a219ada27007e86',
                 role='Lemma global (chain-tight), theta in [32 deg, 0.75]'),
    'B3':   dict(file='tree_B3.json',  theta=(0.75, TH_HI), nt=False, ext=False, yqgen=False, extra=('R',),
                 sha256='5c3650ae7ddf3de0513765ac59cddf8f17f445151fdc60dd2362e11c63311a6c',
                 role='Lemma global (chain-tight), theta in [0.75, 0.8761]'),
    'C':    dict(file='tree_C.json',   theta=(0.24, 0.40), nt=False, ext=True, yqgen=False, extra=('G',),
                 sha256='f880df37d3f817c8cd64429cb15370f87513e8c5b7b30967caad6cf160fe529e',
                 role='Lemma small (chain-tight, clamped X_r), theta in [0.24, 0.40]'),
    'D':    dict(file='tree_D.json',   theta=(0.40, TH_32DEG), nt=False, ext=True, yqgen=False, extra=('G',),
                 sha256='1d6454ff3df60e17820b18f53d411ac2ca18b7c03b1f7b3fc998db781ff23ee3',
                 role='Lemma small (chain-tight, clamped X_r), theta in [0.40, 32 deg]'),
    'NT_A': dict(file='treeNT_A.json', theta=(0.65, 0.75), nt=True, ext=False, yqgen=False, extra=('F',),
                 sha256='cd5cd5a70d4214cdc0916beb2b8886d4802e47bfdbee593afb5d455a694e2fb5',
                 role='Thm nontight, theta in [0.65, 0.75] (L = U, chain slacks)'),
    'NT_B': dict(file='treeNT_B.json', theta=(0.75, TH_HI), nt=True, ext=False, yqgen=False, extra=('F', 'R'),
                 sha256='5958f150e18a41366b0f04445739d51940cf2e749a762a0a293830fedc86ba33',
                 role='Thm nontight, theta in [0.75, 0.8761] (L = U, chain slacks)'),
    'NT_C': dict(file='treeNT_C.json', theta=(0.24, 0.45), nt=True, ext=True, yqgen=True, extra=('F',),
                 sha256='3b113419e5e5682a8d61eae3a66c3a8898404dc88720150be93fb3af725502f2',
                 role='Thm nontight, theta in [0.24, 0.45] (L = U, clamped X_r, general Y_q)'),
}
# E1's polynomial P_t (descending), copied from shared/e1_exact.json (cross-checked at run time if present)
P_T = [1, 8, 26, 44, 92, 236, 268, 60, 190, -116, -360, -380, -20, 132, 68, 20, -7, -4, -2]
TRUNC = 8.0            # truncation length of unbounded obstacles (any positive value gives subsets)
FMIN_LB = 4.5615       # lower bound of min f on (0, pi/2) (checked below with mpmath.iv)
HALFPI_DN = 1.5707963267948966       # float < pi/2 (checked below)
HALFPI_UP = 1.5707963267948968       # float > pi/2 (checked below)

# --------------------------------------------------------------------------------------------------
# 2. Outward-rounded float64 interval arithmetic on numpy arrays (intervals are tuples (lo, hi))
# --------------------------------------------------------------------------------------------------
_NINF, _PINF = -np.inf, np.inf
def dn(x): return np.nextafter(x, _NINF)
def up(x): return np.nextafter(x, _PINF)
def cst(v, n): a = np.full(n, float(v)); return (a, a.copy())
def add(a, b): return (dn(a[0] + b[0]), up(a[1] + b[1]))
def sub(a, b): return (dn(a[0] - b[1]), up(a[1] - b[0]))
def neg(a): return (-a[1], -a[0])
def addc(a, k): return (dn(a[0] + k), up(a[1] + k))
def mulc(a, k):
    if k >= 0: return (dn(a[0]*k), up(a[1]*k))
    return (dn(a[1]*k), up(a[0]*k))
def mul(a, b):
    p1 = a[0]*b[0]; p2 = a[0]*b[1]; p3 = a[1]*b[0]; p4 = a[1]*b[1]
    return (dn(np.minimum(np.minimum(p1, p2), np.minimum(p3, p4))),
            up(np.maximum(np.maximum(p1, p2), np.maximum(p3, p4))))
def div(a, b):
    if not np.all((b[0] > 0) | (b[1] < 0)):
        raise ArithmeticError("division by an interval containing 0")
    return mul(a, (dn(1.0/b[1]), up(1.0/b[0])))
def iabs(a):
    lo = np.where(a[0] >= 0, a[0], np.where(a[1] <= 0, -a[1], 0.0))
    return (lo, np.maximum(np.abs(a[0]), np.abs(a[1])))
def imax(a, b): return (np.maximum(a[0], b[0]), np.maximum(a[1], b[1]))
def imin(a, b): return (np.minimum(a[0], b[0]), np.minimum(a[1], b[1]))
def inter(a, b): return (np.maximum(a[0], b[0]), np.minimum(a[1], b[1]))   # both valid enclosures
def where(m, a, b): return (np.where(m, a[0], b[0]), np.where(m, a[1], b[1]))
def take(a, idx): return (a[0][idx], a[1][idx])

def frac_to_float_dn(q):
    f = float(q)                    # correctly rounded
    return f if Fr(f) <= q else float(np.nextafter(f, _NINF))
def frac_to_float_up(q):
    f = float(q)
    return f if Fr(f) >= q else float(np.nextafter(f, _PINF))

def iv_to_float(x):
    """mpmath.iv interval -> (lo, hi) floats with lo <= x.a, hi >= x.b (exact comparisons)."""
    a = mp.make_mpf(x._mpi_[0]); b = mp.make_mpf(x._mpi_[1])
    fa = float(a); fb = float(b)
    if mp.mpf(fa) > a: fa = float(np.nextafter(fa, _NINF))
    if mp.mpf(fb) < b: fb = float(np.nextafter(fb, _PINF))
    return fa, fb

# --------------------------------------------------------------------------------------------------
# 3. Rigorous sin/cos at float endpoints (mpmath.iv), cached; box enclosures by monotonicity
# --------------------------------------------------------------------------------------------------
iv.prec = 90
mp.prec = 90
class TrigTable:
    def __init__(self):
        self.keys = np.empty(0); self.v = np.empty((0, 4))
        self.n_eval = 0
    def _eval(self, xs):
        out = np.empty((len(xs), 4))
        for i, x in enumerate(xs):
            X = iv.mpf(float(x))
            out[i, 0:2] = iv_to_float(iv.cos(X)); out[i, 2:4] = iv_to_float(iv.sin(X))
        self.n_eval += len(xs)
        return out
    def lookup(self, x):
        u = np.unique(x)
        miss = u[~np.isin(u, self.keys)] if len(self.keys) else u
        if len(miss):
            vals = self._eval(miss)
            k = np.concatenate([self.keys, miss]); v = np.concatenate([self.v, vals])
            o = np.argsort(k, kind='stable'); self.keys = k[o]; self.v = v[o]
        idx = np.searchsorted(self.keys, x)
        if not np.all(self.keys[idx] == x):
            raise RuntimeError("trig table lookup failed")
        return self.v[idx]
TRIG = TrigTable()

def cos_sin(lo, hi):
    """rigorous enclosures of cos and sin on [lo, hi], valid for -pi/2 <= lo <= hi <= pi."""
    if not (np.all(lo >= -1.5) and np.all(hi <= 3.0) and np.all(lo <= hi)):
        raise ValueError("angle outside the supported range")
    A = TRIG.lookup(lo); B = TRIG.lookup(hi)
    # cos: increasing on [-pi/2, 0], decreasing on [0, pi]
    c_lo = np.where(lo >= 0, B[:, 0], np.where(hi <= 0, A[:, 0], np.minimum(A[:, 0], B[:, 0])))
    c_hi = np.where(lo >= 0, A[:, 1], np.where(hi <= 0, B[:, 1], 1.0))
    # sin: increasing on [-pi/2, pi/2], decreasing on [pi/2, pi]
    inc = hi <= HALFPI_DN; dec = lo >= HALFPI_UP
    s_lo = np.where(inc, A[:, 2], np.where(dec, B[:, 2], np.minimum(A[:, 2], B[:, 2])))
    s_hi = np.where(inc, B[:, 3], np.where(dec, A[:, 3], 1.0))
    return (c_lo, c_hi), (s_lo, s_hi)

def point_cs(x):
    V = TRIG.lookup(x)
    return (V[:, 0], V[:, 1]), (V[:, 2], V[:, 3])

# --------------------------------------------------------------------------------------------------
# 4. Exact constants: t0, U, theta_m, f_min (own derivation)
# --------------------------------------------------------------------------------------------------
def horner(coef, x):
    r = 0
    for a in coef: r = r*x + a
    return r
def t0_interval(bits=130):
    lo, hi = Fr(3, 8), Fr(1, 2)
    flo = horner(P_T, lo); fhi = horner(P_T, hi)
    assert flo*fhi < 0
    for _ in range(bits):
        m = (lo + hi)/2; fm = horner(P_T, m)
        assert fm != 0
        if (fm < 0) == (flo < 0): lo, flo = m, fm
        else: hi, fhi = m, fm
    return lo, hi
def sturm_one_root():
    import sympy
    x = sympy.symbols('x')
    return sympy.Poly(P_T, x).count_roots(sympy.Rational(3, 8), sympy.Rational(1, 2))

T0_LO, T0_HI = t0_interval()
def _Uq(t): return (t + 1)*(t + 5), 1 + 2*t - t*t
# U = num/den with num, den > 0 and both increasing in t on (0, 1): U in [num(lo)/den(hi), num(hi)/den(lo)]
_nl, _dl = _Uq(T0_LO); _nh, _dh = _Uq(T0_HI)
assert _dl > 0 and _dh > 0
U_LO = frac_to_float_dn(_nl/_dh); U_HI = frac_to_float_up(_nh/_dl)

def _consts_check():
    """rigorous side conditions used by the checker (mpmath.iv); returns dict of booleans and values."""
    out = {}
    out['sturm_roots_P_t_in_[3/8,1/2]'] = int(sturm_one_root())
    T = iv.mpf([iv.mpf(T0_LO.numerator)/T0_LO.denominator, iv.mpf(T0_HI.numerator)/T0_HI.denominator])
    # theta0 = 2 atan(t0); comparisons through tan (increasing on (-pi/2, pi/2)): theta0 < b <=> t0 < tan(b/2)
    def t_of(b): return iv.tan(iv.mpf(b)/2)
    out['theta0_enclosure'] = [float(2*mp.atan(mp.mpf(T0_LO.numerator)/T0_LO.denominator)),
                               float(2*mp.atan(mp.mpf(T0_HI.numerator)/T0_HI.denominator))]   # display only
    out['theta0 < theta_hi'] = bool(T.b < t_of(TH_HI).a)
    out['theta0 in R_loc theta-range (interior)'] = bool(T.a > t_of(R_LOC[0][0]).b and T.b < t_of(R_LOC[0][1]).a)
    # theta_m = unique zero on (0, pi/2) of g = 1 + 3(sin - cos) (numerator of f'; g increasing there):
    # certified bracket [TM_A, TM_B] via the signs of g at the two float points.
    TM_A, TM_B = 0.54745703, 0.54745704
    gA = 1 + 3*(iv.sin(iv.mpf(TM_A)) - iv.cos(iv.mpf(TM_A))); gB = 1 + 3*(iv.sin(iv.mpf(TM_B)) - iv.cos(iv.mpf(TM_B)))
    out['theta_m bracket certified (g(A)<0<g(B))'] = bool(gA.b < 0 and gB.a > 0)
    thm = iv.mpf([TM_A, TM_B])
    out['theta_m_enclosure'] = [TM_A, TM_B]
    fm = (3 + 2*iv.cos(thm) + 3*iv.sin(thm))/(iv.cos(thm) + iv.sin(thm))
    out['f(theta_m) > FMIN_LB'] = bool(fm.a > FMIN_LB)
    out['f_min_enclosure'] = list(iv_to_float(fm))
    hp = iv.pi/2
    out['HALFPI_DN < pi/2 < HALFPI_UP'] = bool(hp.a > HALFPI_DN and hp.b < HALFPI_UP)
    out['PHI_DOM covers [0, pi/2]'] = bool(PHI_DOM[0] <= 0 and hp.b < PHI_DOM[1])
    out['U_enclosure'] = [U_LO, U_HI]
    # Prop exact (i): with L = f(theta) the closed forms g2, g3 are identities (own sympy re-derivation)
    import sympy
    t = sympy.symbols('t', positive=True)
    c = (1 - t**2)/(1 + t**2); s_ = 2*t/(1 + t**2)
    L = (3 + 2*c + 3*s_)/(c + s_)
    P3 = -s_*(L - 2) + c + sympy.Rational(3, 2); P0 = -s_*L + 2*c + (c + s_)**2/2 + 1
    Yq = 1 + (P3 + sympy.Rational(1, 2) + s_)/c; Xr = (c*(L - 1) - P0 - sympy.Rational(1, 2))/s_ - 1
    out['identity g2 = L-1-Yq = 2t^2/(1-t^2)'] = bool(sympy.simplify(L - 1 - Yq - 2*t**2/(1 - t**2)) == 0)
    out['identity g3 = Xr-1 = t(t+1)^2/(1+t^2)'] = bool(sympy.simplify(Xr - 1 - t*(t + 1)**2/(1 + t**2)) == 0)
    out['identity f = (t+1)(t+5)/(1+2t-t^2)'] = bool(sympy.simplify(L - (t + 1)*(t + 5)/(1 + 2*t - t**2)) == 0)
    return out, thm

CONSTS, _THM = _consts_check()
TM_LO, TM_HI = CONSTS['theta_m_enclosure']

def f_point(x):
    """enclosure of f(theta) = (3 + 2c + 3s)/(c + s) at float points x."""
    c, s = point_cs(x)
    num = add(addc(mulc(c, 2.0), 3.0), mulc(s, 3.0))
    return div(num, add(c, s))
def f_box(lo, hi):
    """enclosure of f on [lo, hi] (f decreasing on (0, theta_m], increasing on [theta_m, pi/2))."""
    fl = f_point(lo); fh = f_point(hi)
    incr = lo >= TM_HI; decr = hi <= TM_LO
    lo_ = np.where(incr, fl[0], np.where(decr, fh[0], np.minimum(np.minimum(fl[0], fh[0]), FMIN_LB)))
    hi_ = np.where(incr, fh[1], np.where(decr, fl[1], np.maximum(fl[1], fh[1])))
    return (lo_, hi_)

def tan_half_box(lo, hi):
    """enclosure of t = tan(theta/2) = s/(1+c), increasing in theta on (-pi, pi)."""
    cl, sl = point_cs(lo); ch, sh = point_cs(hi)
    tl = div(sl, addc(cl, 1.0)); th = div(sh, addc(ch, 1.0))
    return (tl[0], th[1])

# --------------------------------------------------------------------------------------------------
# 5. Relaxed-pocket data per mode (own formulas from pocket_theorem.tex, Sections 4-5, 9)
# --------------------------------------------------------------------------------------------------
class Mode:
    def __init__(self, nt, ext, yqgen, perturb=0.0, w1_only=False, w_formula='correct'):
        self.nt, self.ext, self.yqgen = bool(nt), bool(ext), bool(yqgen)
        self.perturb = float(perturb); self.w1_only = bool(w1_only); self.w_formula = w_formula
    def __repr__(self):
        return f"Mode(nt={self.nt}, ext={self.ext}, yqgen={self.yqgen}, perturb={self.perturb}, " \
               f"w1_only={self.w1_only}, w_formula={self.w_formula})"

def pocket(thlo, thhi, mode):
    n = len(thlo)
    c, s = cos_sin(thlo, thhi)
    Lf = f_box(thlo, thhi)
    if mode.nt:
        L = (np.full(n, U_LO), np.full(n, U_HI))
        Sig = mul(sub(L, Lf), add(c, s))                 # Sigma = (U - f)(c + s) >= total chain slack
        span = (np.zeros(n), np.maximum(Sig[1], 0.0))
    else:
        L = Lf
        span = cst(0.0, n)
    u3t = addc(add(c, mulc(s, 2.0)), 0.5)                # u.(1,2) + 1/2
    u3 = add(u3t, span); u8 = add(addc(u3t, 1.0), span); u0 = add(addc(u3t, 2.0), span)
    pz = mode.perturb
    # strut bounds (Lemma struts)
    P3 = addc(add(neg(mul(s, addc(L, -2.0))), c), 1.5 + pz) if pz else addc(add(neg(mul(s, addc(L, -2.0))), c), 1.5)
    P8 = addc(add(neg(mul(s, addc(L, -1.0))), mulc(c, 2.0)), 1.5 + pz) if pz else addc(add(neg(mul(s, addc(L, -1.0))), mulc(c, 2.0)), 1.5)
    cs = add(c, s)
    P0 = add(add(neg(mul(s, L)), mulc(c, 2.0)), addc(mulc(mul(cs, cs), 0.5), 1.0))
    if pz: P0 = addc(P0, pz)
    # face-point slider bounds (Lemma sliders)
    Yq_fp = addc(div(add(addc(P3, 0.5), s), c), 1.0)
    Xr_fp = addc(div(sub(sub(mul(c, addc(L, -1.0)), P0), (np.full(n, 0.5), np.full(n, 0.5))), s), -1.0)
    Yq, Xr = Yq_fp, Xr_fp
    if mode.yqgen:
        # Remark yqgen: off_Q = u.(1, Yq-1) - u3; if off_Q + 1/2 > 0: m_Q = V1(S3(P3)) + min(1, off_Q+1/2) u,
        # Y_q^gen = max(3, 1 + y(m_Q)); otherwise Y_q^gen = 3 (S15 above S6).
        offQ = sub(add(c, mul(s, addc(Yq_fp, -1.0))), u3)
        tq = addc(offQ, 0.5)
        ok = tq[0] > 0
        tqc = (np.minimum(tq[0], 1.0), np.minimum(tq[1], 1.0))
        yV1 = add(add(mul(s, u3), mul(c, P3)), mulc(sub(c, s), 0.5))     # y of u3 u + P3 v + (-u+v)/2
        cand = addc(add(yV1, mul(tqc, s)), 1.0)
        three = cst(3.0, n)
        Yq = where(ok, imax(cand, three), three)
    xV1 = sub(sub(mul(c, u0), mul(s, P0)), mulc(cs, 0.5))                # x of u0 u + P0 v + (-u+v)/2
    if mode.ext:
        # Remark clamp: X_r^cl = x(m) - 1, m = V1 + max(0, off_R + 1/2) u  ==  max(X_r, x(V1) - 1)  (c > 0)
        Xr = imax(Xr_fp, addc(xV1, -1.0))
    return dict(n=n, c=c, s=s, L=L, Lf=Lf, span=span, u3=u3, u8=u8, u0=u0, P3=P3, P8=P8, P0=P0,
                Yq=Yq, Xr=Xr, Yq_fp=Yq_fp, Xr_fp=Xr_fp, xV1=xV1, thlo=thlo, thhi=thhi)

# --------------------------------------------------------------------------------------------------
# 6. Certificates
# --------------------------------------------------------------------------------------------------
def pose(B):
    cp, sp = cos_sin(B[:, 1, 0], B[:, 1, 1])
    cx = (B[:, 2, 0], B[:, 2, 1]); cy = (B[:, 3, 0], B[:, 3, 1])
    return cp, sp, cx, cy

def rect_obstacle(nm, d):
    """obstacle as a rectangle [a1,a2]x[b1,b2] in frame 'xy' or 'uv' (u=(c,s), v=(-s,c));
    unbounded obstacles truncated to bounded subsets."""
    n = d['n']; L = d['L']
    Z = cst(0.0, n); O = cst(1.0, n)
    if nm == 'O1':  return 'xy', Z, O, addc(L, -1.0), L
    if nm == 'O15': return 'xy', Z, O, cst(-2.0, n), d['Yq']
    if nm == 'O10': return 'xy', d['Xr'], addc(L, 2.0), addc(L, -1.0), addc(L, 2.0)
    if nm in ('H3', 'H8', 'H0'):
        k = nm[1]; uk = d['u' + k]; top = addc(d['P' + k], 0.5)
        return 'uv', addc(uk, -0.5), addc(uk, 0.5), addc(top, -TRUNC), top
    if nm == 'BL':
        a2 = addc(d['u3'], -0.5)
        return 'uv', addc(a2, -TRUNC), a2, cst(-TRUNC, n), cst(TRUNC, n)
    if nm == 'BH':
        a1 = addc(d['u0'], 0.5)
        return 'uv', a1, addc(a1, TRUNC), cst(-TRUNC, n), cst(TRUNC, n)
    raise KeyError(nm)

def sat_overlap(nm, B, d, P=None):
    """True where, for all parameters of the box, the projections of S7 and of the obstacle overlap
    strictly on all four candidate axes (two normals of S7, two of the obstacle) => interiors meet."""
    cp, sp, cx, cy = P if P is not None else pose(B)
    c, s = d['c'], d['s']
    frame, a1, a2, b1, b2 = rect_obstacle(nm, d)
    valid = (a1[1] < a2[0]) & (b1[1] < b2[0])          # nonempty rectangle for every parameter
    if frame == 'xy':
        n1e1, n2e1 = cp, sp                            # (1,0).e1', (0,1).e1'
        n1e2, n2e2 = neg(sp), cp                       # (1,0).e2', (0,1).e2'
        pn1, pn2 = cx, cy                              # projections of C on n1, n2
    else:
        kap = add(mul(cp, c), mul(sp, s))              # cos(phi - theta) = u.e1' = v.e2'
        sig = sub(mul(sp, c), mul(cp, s))              # sin(phi - theta) = v.e1' = -u.e2'
        n1e1, n2e1 = kap, sig
        n1e2, n2e2 = neg(sig), kap
        pn1 = add(mul(c, cx), mul(s, cy)); pn2 = sub(mul(c, cy), mul(s, cx))
    ok = valid.copy()
    # obstacle axes n1, n2: S7 half-width h = (|n.e1'| + |n.e2'|)/2
    for (pc, e1c, e2c, lo_, hi_) in ((pn1, n1e1, n1e2, a1, a2), (pn2, n2e1, n2e2, b1, b2)):
        h = mulc(add(iabs(e1c), iabs(e2c)), 0.5)
        mx7 = add(pc, h); mn7 = sub(pc, h)
        ok &= (mx7[0] > lo_[1]) & (hi_[0] > mn7[1])
    # S7's own axes e1', e2': S7 extent p +- 1/2, obstacle corners a*(n1.e) + b*(n2.e)
    pe1 = add(mul(cp, cx), mul(sp, cy)); pe2 = sub(mul(cp, cy), mul(sp, cx))
    for (pc, na, nb) in ((pe1, n1e1, n2e1), (pe2, n1e2, n2e2)):
        corners = [add(mul(a, na), mul(b, nb)) for a in (a1, a2) for b in (b1, b2)]
        omin_up = np.minimum.reduce([q[1] for q in corners])
        omax_lo = np.maximum.reduce([q[0] for q in corners])
        mx7 = addc(pc, 0.5); mn7 = addc(pc, -0.5)
        ok &= (mx7[0] > omin_up) & (omax_lo > mn7[1])
    return ok

def container_out(B, d, P=None):
    cp, sp, cx, cy = P if P is not None else pose(B)
    h = mulc(add(iabs(cp), iabs(sp)), 0.5)            # half extent of S7 in x and in y
    Lhi = d['L'][1]
    return ((sub(cx, h)[1] < 0) | (sub(cy, h)[1] < 0) | (add(cx, h)[0] > Lhi) | (add(cy, h)[0] > Lhi))

def w_parts(B, d, mode, P=None):
    """E1-branch certificate (Lemmas branch, lp): returns (bv, W1neg, W2neg, W1blind_neg) boolean arrays.
    bv: phi - theta in (-pi/2, 0) and the branch conditions (BV) hold on the whole box."""
    cp, sp, cx, cy = P if P is not None else pose(B)
    c, s, L = d['c'], d['s'], d['L']
    n = d['n']
    thlo, thhi = d['thlo'], d['thhi']
    dlo = dn(B[:, 1, 0] - thhi); dhi = up(B[:, 1, 1] - thlo)
    bv = (dlo > -1.5707963) & (dhi < 0)                # => sin(phi-theta) < 0 < cos(phi-theta)
    sig = sub(mul(sp, c), mul(cp, s)); kap = add(mul(cp, c), mul(sp, s))
    Yq, Xr = d['Yq'], d['Xr']
    Lm1 = addc(L, -1.0)
    PCx = sub(cst(1.0, n), cx); PCy = sub(Lm1, cy)
    QCx = PCx;                   QCy = sub(Yq, cy)
    RCx = sub(Xr, cx);           RCy = PCy
    def e1(x, y): return add(mul(cp, x), mul(sp, y))
    def e2(x, y): return sub(mul(cp, y), mul(sp, x))
    a1 = e1(PCx, PCy); a2 = e2(PCx, PCy)
    bv &= (a1[1] < 0.5) & (a1[0] > -0.5) & (a2[0] > -0.5)
    b1 = e1(QCx, QCy); b2 = e2(QCx, QCy)
    bv &= (b2[1] < 0.5) & (b2[0] > -0.5) & (b1[1] < 0.5)
    r1 = e1(RCx, RCy); r2 = e2(RCx, RCy)
    bv &= (r2[1] < 0.5) & (r2[0] > -0.5) & (r1[0] > -0.5)
    V3x = add(cx, mulc(add(cp, sp), 0.5)); V3y = add(cy, mulc(sub(sp, cp), 0.5))
    du = sub(add(mul(c, V3x), mul(s, V3y)), d['u8'])
    bv &= (du[1] < 0.5) & (du[0] > -0.5)
    # W1 -- mode-correct
    W1d = addc(add(mul(addc(Xr, -1.0), cp), mul(sub(Lm1, Yq), sp)), -1.0)
    t = tan_half_box(thlo, thhi)
    t2 = mul(t, t)
    g2 = div(mulc(t2, 2.0), sub(cst(1.0, n), t2))
    tp1 = addc(t, 1.0)
    g3 = div(mul(t, mul(tp1, tp1)), addc(t2, 1.0))
    W1blind = addc(add(mul(g3, cp), mul(g2, sp)), -1.0)       # v1's formula (chain-tight identity)
    if not mode.nt and not mode.yqgen and mode.perturb == 0.0:
        # chain-tight: L - 1 - Y_q = g2 and X_r - 1 = g3 are identities (Prop exact (i)); with EXT the
        # clamped value is X_r^cl - 1 = max(g3, x(V1) - 2).  NOT valid when the strut bounds are perturbed
        # (negative controls): then only the direct formula is used.
        G3 = imax(g3, addc(d['xV1'], -2.0)) if mode.ext else g3
        W1c = addc(add(mul(G3, cp), mul(g2, sp)), -1.0)
        W1 = inter(W1d, W1c)
    else:
        W1 = W1d
    if mode.w_formula == 'blind':
        W1 = W1blind                                     # negative control only (v1 behaviour)
    alo = addc(add(cp, mul(sp, Yq)), 0.5)
    bhi = addc(sub(mul(cp, Lm1), sp), -0.5)
    W2 = addc(sub(add(mul(sig, addc(alo, 0.5)), mul(kap, addc(bhi, -0.5))), d['P8']), -0.5)
    W1neg = W1[1] < 0
    W2neg = (W2[1] < 0) if not mode.w1_only else np.zeros(n, dtype=bool)
    return bv, W1neg, W2neg, (W1blind[1] < 0)

def w_cert(B, d, mode, P=None):
    bv, w1, w2, _ = w_parts(B, d, mode, P)
    return bv & (w1 | w2)

SAT_NAMES = ('O1', 'O15', 'O10', 'H3', 'H8', 'H0', 'BL', 'BH')

def cert_check(cert, B, mode, d=None, P=None):
    """True where the claimed certificate `cert` is valid on the boxes B (n,4,2)."""
    if cert == 'R':
        ok = np.ones(len(B), dtype=bool)
        for k in range(4):
            ok &= (B[:, k, 0] >= R_LOC[k][0]) & (B[:, k, 1] <= R_LOC[k][1])
        return ok
    if d is None: d = pocket(B[:, 0, 0], B[:, 0, 1], mode)
    if cert == 'F':
        return (d['Lf'][0] > U_HI) if mode.nt else np.zeros(len(B), dtype=bool)
    if cert == 'G':
        return (d['L'][0] > U_HI) if (mode.ext and not mode.nt) else np.zeros(len(B), dtype=bool)
    if P is None: P = pose(B)
    if cert == 'C': return container_out(B, d, P)
    if cert == 'W': return w_cert(B, d, mode, P)
    if cert in SAT_NAMES: return sat_overlap(cert, B, d, P)
    return np.zeros(len(B), dtype=bool)                 # unknown token: never valid

def any_cert(B, mode, allowed):
    d = pocket(B[:, 0, 0], B[:, 0, 1], mode); P = pose(B)
    ok = np.zeros(len(B), dtype=bool)
    for cert in allowed:
        if ok.all(): break
        idx = np.nonzero(~ok)[0]
        Bi = B[idx]
        di = {k: (take(v, idx) if isinstance(v, tuple) else (v[idx] if isinstance(v, np.ndarray) else v))
              for k, v in d.items()}
        di['n'] = len(idx)
        Pi = tuple(take(q, idx) for q in P)
        ok[idx] |= cert_check(cert, Bi, mode, di, Pi)
    return ok

def subdivide_verify(B, cert, mode, allowed, maxdepth=14, cap=3_000_000):
    """checker-side subdivision: bisect along the widest dimension (angles first inside the E1 branch);
    each piece must verify with the claimed certificate or, failing that, with any admissible one.
    Returns (verified_mask_over_B, pieces_claimed, pieces_other)."""
    n = len(B)
    owner = np.arange(n); pend = B.copy(); bad = np.zeros(n, dtype=bool)
    n_claimed = 0; n_other = 0
    for depth in range(maxdepth + 1):
        if len(pend) == 0: break
        okc = cert_check(cert, pend, mode) if cert != 'R' else np.zeros(len(pend), dtype=bool)
        rest = ~okc
        n_claimed += int(okc.sum())
        if rest.any():
            oko = any_cert(pend[rest], mode, [a for a in allowed if a not in ('R',)])
            ok = okc.copy(); ok[np.nonzero(rest)[0][oko]] = True
            n_other += int(oko.sum())
        else:
            ok = okc
        pend = pend[~ok]; owner = owner[~ok]
        if len(pend) == 0: break
        if depth == maxdepth or 2*len(pend) > cap:
            bad[owner] = True; break
        w = pend[:, :, 1] - pend[:, :, 0]
        k = np.argmax(w, axis=1)
        if cert == 'W':
            ka = np.where(3*w[:, 0] >= w[:, 1], 0, 1)
            k = np.where(np.maximum(3*w[:, 0], w[:, 1]) > 2e-6, ka, k)
        r = np.arange(len(pend))
        m = (pend[r, k, 0] + pend[r, k, 1])/2
        L_ = pend.copy(); R_ = pend.copy()
        L_[r, k, 1] = m; R_[r, k, 0] = m
        pend = np.concatenate([L_, R_]); owner = np.concatenate([owner, owner])
    return ~bad, n_claimed, n_other

# --------------------------------------------------------------------------------------------------
# 7. Replay of the DFS token list
# --------------------------------------------------------------------------------------------------
def replay(tokens, domain):
    """rebuild all leaves. tokens: int k in {0,1,2,3} = bisect dimension k at (lo+hi)/2, str = leaf.
    Returns dict cert -> float64 array (n,4,2), number of split tokens."""
    from array import array
    root = tuple(float(x) for iv_ in domain for x in iv_)
    stack = [root]; store = {}; nsplit = 0
    for pos, tok in enumerate(tokens):
        if not stack: raise ValueError(f"extra tokens after the tree closed (position {pos})")
        b = stack.pop()
        if type(tok) is int:
            if tok not in (0, 1, 2, 3): raise ValueError(f"illegal split dimension {tok}")
            lo = b[2*tok]; hi = b[2*tok + 1]; m = (lo + hi)/2
            if not (lo < m < hi): raise ValueError("degenerate split")
            left = b[:2*tok + 1] + (m,) + b[2*tok + 2:]
            right = b[:2*tok] + (m,) + b[2*tok + 1:]
            stack.append(right); stack.append(left)
            nsplit += 1
        elif type(tok) is str:
            a = store.get(tok)
            if a is None: a = store[tok] = array('d')
            a.extend(b)
        else:
            raise ValueError(f"illegal token {tok!r}")
    if stack: raise ValueError(f"tree incomplete: {len(stack)} open boxes")
    return {k: np.frombuffer(v, dtype=np.float64).reshape(-1, 4, 2).copy() for k, v in store.items()}, nsplit

# --------------------------------------------------------------------------------------------------
# 7b. Side conditions of the relaxation (validity of the slider bounds), theta-only, rigorous
# --------------------------------------------------------------------------------------------------
def validity_conditions(thlo, thhi, mode):
    """True where the validity conditions of the slider bounds hold on [thlo, thhi]:
    chain-tight:        (VQ) |off_Q| < 1/2, (VR) |off_R| < 1/2              (Lemma sliders)
    chain-tight + EXT:  (VQ), (VR') off_R < 1/2                              (Remark clamp)
    NONTIGHT:           the same for ALL L in [f(theta), U] and all chain shifts in [0, Sigma^+];
    NONTIGHT+EXT+YQGEN: (VR') only (general Y_q needs no validity condition) (Remark yqgen).
    Returns (ok, skip) where skip marks pieces with f(theta) > U (no configuration with L <= U)."""
    n = len(thlo)
    c, s = cos_sin(thlo, thhi)
    Lf = f_box(thlo, thhi)
    skip = np.zeros(n, dtype=bool)
    if mode.nt:
        skip = Lf[0] > U_HI
        L = (np.minimum(Lf[0], U_LO), np.full(n, U_HI))
        Sig = mul(sub((np.full(n, U_LO), np.full(n, U_HI)), Lf), add(c, s))
        span = (np.zeros(n), np.maximum(Sig[1], 0.0))
    else:
        L = Lf; span = cst(0.0, n)
    u3 = add(addc(add(c, mulc(s, 2.0)), 0.5), span)
    u0 = add(addc(add(c, mulc(s, 2.0)), 2.5), span)
    P3 = addc(add(neg(mul(s, addc(L, -2.0))), c), 1.5)
    cs = add(c, s)
    P0 = add(add(neg(mul(s, L)), mulc(c, 2.0)), addc(mulc(mul(cs, cs), 0.5), 1.0))
    Yq = addc(div(add(addc(P3, 0.5), s), c), 1.0)
    Xr = addc(div(sub(sub(mul(c, addc(L, -1.0)), P0), cst(0.5, n)), s), -1.0)
    offQ = sub(add(c, mul(s, addc(Yq, -1.0))), u3)
    offR = sub(add(mul(c, addc(Xr, 1.0)), mul(s, addc(L, -1.0))), u0)
    okR_hi = offR[1] < 0.5
    okR = okR_hi & (offR[0] > -0.5)
    okQ = (offQ[1] < 0.5) & (offQ[0] > -0.5)
    if mode.yqgen:
        ok = okR_hi
    elif mode.ext:
        ok = okQ & okR_hi
    else:
        ok = okQ & okR
    return ok | skip, skip

def validity_cover(theta, mode, n0=2000, maxdepth=10):
    lo, hi = theta
    edges = np.linspace(lo, hi, n0 + 1); edges[0] = lo; edges[-1] = hi
    pend = np.stack([edges[:-1], edges[1:]], axis=1)
    npieces = 0; nskip = 0
    for depth in range(maxdepth + 1):
        ok, skip = validity_conditions(pend[:, 0], pend[:, 1], mode)
        npieces += int(ok.sum()); nskip += int(skip.sum())
        pend = pend[~ok]
        if len(pend) == 0: return True, npieces, nskip, None
        if depth == maxdepth: return False, npieces, nskip, pend[0].tolist()
        m = (pend[:, 0] + pend[:, 1])/2
        pend = np.concatenate([np.stack([pend[:, 0], m], 1), np.stack([m, pend[:, 1]], 1)])

# --------------------------------------------------------------------------------------------------
# 8. Driver
# --------------------------------------------------------------------------------------------------
def sha256_file(fn):
    h = hashlib.sha256()
    with open(fn, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()

def header_checks(T, spec, name):
    """compare the JSON header with the hard-coded theorem data. Returns list of (item, ok, detail)."""
    res = []
    dom = [(spec['theta'][0], spec['theta'][1]), PHI_DOM, C_DOM, C_DOM]
    jd = [tuple(map(float, x)) for x in T.get('domain', [])]
    res.append(('domain == theorem domain', jd == dom, f"json {jd} vs pinned {dom}"))
    jr = [tuple(map(float, x)) for x in (T.get('rloc') or [])]
    res.append(('rloc == R_loc of Lemma local', jr == [tuple(x) for x in R_LOC], f"json {jr} vs pinned {list(R_LOC)}"))
    for key in ('nontight', 'ext', 'yqgen'):
        pinned = spec[{'nontight': 'nt', 'ext': 'ext', 'yqgen': 'yqgen'}[key]]
        jv = T.get(key, None)
        eff = bool(jv) if jv is not None else False
        res.append((f"mode flag {key} == {pinned}", eff == pinned, f"json {jv!r} (absent = generator default False)"))
    res.append(('slackdims absent/False', not bool(T.get('slackdims', False)), f"json {T.get('slackdims')!r}"))
    for key in ('perturb_P8', 'perturb_all'):
        jv = T.get(key, 0.0)
        res.append((f"{key} == 0", float(jv or 0.0) == 0.0, f"json {jv!r}"))
    res.append(('fail is null', T.get('fail', None) is None, f"json {T.get('fail')!r}"))
    res.append(("no 'FAIL' token", 'FAIL' not in T['tokens'], ''))
    return res

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', required=True, choices=sorted(THEOREM_TREES))
    ap.add_argument('json')
    ap.add_argument('--perturb-struts', type=float, default=0.0)
    ap.add_argument('--w1-only', action='store_true')
    ap.add_argument('--w-formula', default='correct', choices=['correct', 'blind'])
    ap.add_argument('--no-subdiv', action='store_true')
    ap.add_argument('--skip-hash', action='store_true')
    ap.add_argument('--no-header-compare', action='store_true')
    ap.add_argument('--summary', default=None)
    ap.add_argument('--chunk', type=int, default=200000)
    ap.add_argument('--subdiv-cap', type=int, default=3_000_000)
    a = ap.parse_args(argv)
    t_start = time.time(); cpu0 = time.process_time()
    spec = THEOREM_TREES[a.tree]
    mode = Mode(spec['nt'], spec['ext'], spec['yqgen'], a.perturb_struts, a.w1_only, a.w_formula)
    allowed = tuple(BASE_CERTS) + tuple(spec['extra'])
    control = (a.perturb_struts != 0.0) or a.w1_only or a.w_formula != 'correct' or a.no_subdiv \
        or a.skip_hash or a.no_header_compare or a.subdiv_cap != 3_000_000
    print(f"check_tree_v2: tree {a.tree} ({spec['role']})  file {a.json}")
    print(f"  pinned mode {mode}; admissible certificates {allowed}")
    if control: print("  *** CONTROL / DIAGNOSTIC RUN (non-default options) -- not a theorem verification ***")
    summ = dict(tree=a.tree, file=a.json, role=spec['role'], mode=repr(mode), control=control,
                constants=CONSTS, header=[], ok=True)
    fail_reasons = []
    # constants
    cc = CONSTS
    const_ok = (cc['sturm_roots_P_t_in_[3/8,1/2]'] == 1 and cc['theta0 < theta_hi'] and
                cc['theta_m bracket certified (g(A)<0<g(B))'] and cc['identity g2 = L-1-Yq = 2t^2/(1-t^2)'] and
                cc['identity g3 = Xr-1 = t(t+1)^2/(1+t^2)'] and cc['identity f = (t+1)(t+5)/(1+2t-t^2)'] and
                cc['theta0 in R_loc theta-range (interior)'] and cc['f(theta_m) > FMIN_LB'] and
                cc['HALFPI_DN < pi/2 < HALFPI_UP'] and cc['PHI_DOM covers [0, pi/2]'])
    print(f"  constants: U in [{U_LO!r}, {U_HI!r}], theta0 in {cc['theta0_enclosure']}, "
          f"theta_m in {cc['theta_m_enclosure']}, f_min in {cc['f_min_enclosure']}, Sturm count "
          f"{cc['sturm_roots_P_t_in_[3/8,1/2]']}: {'ok' if const_ok else 'FAIL'}")
    if not const_ok: fail_reasons.append('constants')
    # cross-check P_t with the shared exact data, if available
    here = os.path.dirname(os.path.abspath(__file__))
    ej = os.path.join(here, 'inputs', 'e1_exact.json')
    if os.path.exists(ej):
        same = json.load(open(ej))['P_t_desc'] == P_T
        print(f"  P_t equals shared/e1_exact.json P_t_desc: {same}")
        if not same: fail_reasons.append('P_t mismatch')
    # file hash
    h = sha256_file(a.json)
    hash_ok = (h == spec['sha256'])
    print(f"  sha256 {h}  pinned {spec['sha256']}  -> {'match' if hash_ok else 'MISMATCH'}"
          + ("  (ignored: --skip-hash)" if a.skip_hash else ''))
    summ['sha256'] = h; summ['sha256_match'] = hash_ok
    if not hash_ok and not a.skip_hash: fail_reasons.append('sha256')
    T = json.load(open(a.json))
    # header comparison
    hc = header_checks(T, spec, a.tree)
    for item, ok, det in hc:
        print(f"  header: {item}: {'ok' if ok else 'MISMATCH'}   {det if not ok else ''}")
        summ['header'].append(dict(item=item, ok=bool(ok), detail=det))
        if not ok and not a.no_header_compare: fail_reasons.append('header:' + item)
    if a.no_header_compare: print("  (header mismatches ignored: --no-header-compare)")
    # domain sanity (hard-coded; the leaves are rebuilt from the PINNED domain, not from the JSON)
    dom = [spec['theta'], PHI_DOM, C_DOM, C_DOM]
    Lmax = U_HI if mode.nt else float(max(f_box(np.array([spec['theta'][0]]), np.array([spec['theta'][1]]))[1]))
    cover_ok = (Lmax - 0.5 <= C_DOM[1]) and (C_DOM[0] <= 0.5)
    print(f"  centre box covers [1/2, L-1/2]^2 for L <= {Lmax:.6f}: {cover_ok}")
    if not cover_ok: fail_reasons.append('centre box')
    vok, vpieces, vskip, vfirst = validity_cover(spec['theta'], mode)
    print(f"  validity conditions of the slider bounds on theta in {spec['theta']}: "
          f"{'ok' if vok else 'FAIL at ' + str(vfirst)} ({vpieces} verified pieces, {vskip} of them with f > U)")
    summ['validity'] = dict(ok=bool(vok), pieces=vpieces, skipped_f_gt_U=vskip, first_failure=vfirst)
    if not vok: fail_reasons.append('validity conditions')
    tokens = T['tokens']
    if 'FAIL' in tokens:
        print("  tree contains FAIL token"); fail_reasons.append('FAIL token')
        tokens = []
    try:
        leaves, nsplit = replay(tokens, dom)
    except Exception as e:
        print("  REPLAY ERROR:", e); fail_reasons.append('replay'); leaves, nsplit = {}, 0
    nleaves = sum(len(v) for v in leaves.values())
    print(f"  replay from the pinned domain: {nsplit} splits, {nleaves} leaves, {nsplit + nleaves} nodes "
          f"(json nodes {T.get('nodes')}); binary-tree identity leaves = splits + 1: {nleaves == nsplit + 1}")
    if T.get('nodes') is not None and T.get('nodes') != nsplit + nleaves:
        fail_reasons.append('node count'); print("  node count MISMATCH")
    if nleaves != nsplit + 1: fail_reasons.append('tree shape')
    jl = T.get('leaves', {})
    cnt = {k: len(v) for k, v in leaves.items()}
    if jl != cnt:
        print(f"  leaf counts differ from the json: json {jl} vs replay {cnt}"); fail_reasons.append('leaf counts')
    for k in cnt:
        if k not in allowed:
            print(f"  certificate type {k!r} NOT admissible for this tree ({cnt[k]} leaves)")
    # volume check (sanity only; the tiling is exact by construction)
    vol = sum(float(np.prod(v[:, :, 1] - v[:, :, 0], axis=1).sum()) for v in leaves.values())
    dvol = float(np.prod([hi - lo for lo, hi in dom]))
    print(f"  volume(leaves)/volume(domain) = {vol/dvol:.15f}")
    # per-certificate verification
    per = {}
    wstat = dict(W_leaves=0, bv=0, W1_correct_neg=0, W2_neg=0, W1_blind_neg=0,
                 blind_only=0, blind_only_not_rescued_by_W2=0)
    total_fail = 0
    for cert in sorted(leaves, key=lambda k: -len(leaves[k])):
        BA = leaves[cert]
        rec = dict(leaves=int(len(BA)), direct=0, subdiv_claimed=0, subdiv_other_pieces=0,
                   verified_after_subdivision=0, failed=0)
        if cert not in allowed:
            rec['failed'] = int(len(BA)); per[cert] = rec; total_fail += len(BA)
            continue
        for c0 in range(0, len(BA), a.chunk):
            B = BA[c0:c0 + a.chunk]
            ok = cert_check(cert, B, mode)
            if cert == 'W':
                d = pocket(B[:, 0, 0], B[:, 0, 1], mode)
                bv, w1, w2, wb = w_parts(B, d, mode)
                wstat['W_leaves'] += len(B); wstat['bv'] += int(bv.sum())
                wstat['W1_correct_neg'] += int((bv & w1).sum()); wstat['W2_neg'] += int((bv & w2).sum())
                wstat['W1_blind_neg'] += int((bv & wb).sum())
                bo = bv & wb & ~w1
                wstat['blind_only'] += int(bo.sum()); wstat['blind_only_not_rescued_by_W2'] += int((bo & ~w2).sum())
            rec['direct'] += int(ok.sum())
            nb = int((~ok).sum())
            if nb:
                if a.no_subdiv or cert == 'R':
                    rec['failed'] += nb
                else:
                    vm, ncl, noth = subdivide_verify(B[~ok], cert, mode, allowed, cap=a.subdiv_cap)
                    rec['verified_after_subdivision'] += int(vm.sum()); rec['failed'] += int((~vm).sum())
                    rec['subdiv_claimed'] += ncl; rec['subdiv_other_pieces'] += noth
                    if (~vm).any():
                        for bb in B[~ok][~vm][:3]:
                            print(f"    FAILED {cert} leaf {bb.tolist()}")
        per[cert] = rec; total_fail += rec['failed']
        print(f"  cert {cert:4s}: {rec['leaves']:8d} leaves | verified directly {rec['direct']:8d} | after "
              f"checker-side subdivision {rec['verified_after_subdivision']:6d} (pieces: claimed type "
              f"{rec['subdiv_claimed']}, other types {rec['subdiv_other_pieces']}) | FAILED {rec['failed']}")
    if 'W' in leaves:
        print(f"  W diagnostics (mode-correct vs v1 mode-blind W1): {wstat}")
    summ.update(per_cert=per, w_stats=wstat, leaves_total=int(nleaves), nodes=int(nsplit + nleaves),
                failed_leaves=int(total_fail))
    if total_fail: fail_reasons.append(f'{total_fail} leaves failed')
    ok_all = not fail_reasons
    summ['ok'] = ok_all; summ['fail_reasons'] = fail_reasons
    summ['trig_evaluations_mpmath_iv'] = TRIG.n_eval
    summ['wall_s'] = round(time.time() - t_start, 1); summ['cpu_s'] = round(time.process_time() - cpu0, 1)
    print(f"  mpmath.iv trig evaluations: {TRIG.n_eval}; wall {summ['wall_s']} s, cpu {summ['cpu_s']} s")
    print(("TREE VERIFIED (v2)" if ok_all else "TREE VERIFICATION FAILED (v2): " + "; ".join(fail_reasons))
          + ("   [CONTROL RUN]" if control else ''))
    if a.summary:
        with open(a.summary, 'w') as f: json.dump(summ, f, indent=1)
    return 0 if ok_all else 1

if __name__ == '__main__':
    sys.exit(main())
