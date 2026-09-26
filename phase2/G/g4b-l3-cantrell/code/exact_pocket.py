"""EXACT check (two independent paths) that the pocket-type bounds exceed U on the whole angle domain.

  H_C(tR,tL) = (S/2 + cL*K(tR) + cR*K(tL)) / (S + cL*cR),  S = sin(tR+tL),  K(t) = 2 + cos t/2 + 5 sin t/2 + sin t cos t
      (Cantrell double arch, tilts tR of 13,15 and tL of 14,16)
  H_L3(th,ga) = (s^2 R + c*cg*K3) / (s^2 sg (c+s) + c*cg*(1+c*s))   (L3 pocket network), with
      R  = cos(th-ga)/2 + sg(2 rho+1) + 2 c rhog + sg(c/2 + 3s/2) + c sg/2,  rho = (1+c+s)/2, rhog = (1+cg+sg)/2,
      K3 = (c+s)/2 + s(c/2+rho+1) + cs(c+s)/2 + c^2/2 + c^2 rho + 3c.
Domain: both angles in [0, A] with A = 2 atan(23/25) = 85.2289 deg  (t = tan(angle/2) in [0, 23/25]).
Claim: H > Uplus := 46755301/10^7 (> U) on the domain; both denominators > 0 there.

Path 1 (exact): sympy builds numerator/denominator polynomials in t=tan(a/2), r=tan(b/2) with rational coefficients;
   positivity on [0,23/25]^2 by Bernstein expansion + de Casteljau subdivision in exact rational arithmetic (fractions).
Path 2 (independent): python-flint arb interval evaluation of the step-by-step chain inequalities (not the simplified
   closed form) on an adaptive grid of angle boxes (radians), bisection up to a depth limit.
Negative controls: Ubad = (float min H) + 2e-7 must FAIL in both paths (for each function).
Exit code 0 iff every check behaves as required.  Also prints the FLOAT minima.
"""
import sys, time, math
from fractions import Fraction
import sympy as sp
import flint

UPLUS = Fraction(46755301, 10 ** 7)
TMAX = Fraction(23, 25)

# ------------------------------------------------------------------ path 1: exact polynomials + Bernstein
t, r = sp.symbols('t r')


def cs_of(x):
    return (1 - x ** 2) / (1 + x ** 2), 2 * x / (1 + x ** 2)


def HC_sym():
    cR, sR = cs_of(t); cL, sL = cs_of(r)
    S = sR * cL + cR * sL
    K = lambda c, s: 2 + c / 2 + sp.Rational(5, 2) * s + s * c
    return (S / 2 + cL * K(cR, sR) + cR * K(cL, sL)), (S + cL * cR)


def HL3_sym():
    c, s = cs_of(t); cg, sg = cs_of(r)
    rho = (1 + c + s) / 2; rhog = (1 + cg + sg) / 2
    cosd = c * cg + s * sg
    R = cosd / 2 + sg * (2 * rho + 1) + 2 * c * rhog + sg * (c / 2 + sp.Rational(3, 2) * s) + c * sg / 2
    K3 = (c + s) / 2 + s * (c / 2 + rho + 1) + c * s * (c + s) / 2 + c ** 2 / 2 + c ** 2 * rho + 3 * c
    return (s ** 2 * R + c * cg * K3), (s ** 2 * sg * (c + s) + c * cg * (1 + c * s))


def to_poly(expr):
    num, den = sp.fraction(sp.together(sp.expand(expr) if False else expr))
    num, den = sp.fraction(sp.cancel(sp.together(expr)))
    return sp.Poly(sp.expand(num), t, r), sp.Poly(sp.expand(den), t, r)


def coeff_grid(P):
    n = P.degree(t); m = P.degree(r)
    A = [[Fraction(0)] * (m + 1) for _ in range(n + 1)]
    for (i, j), cf in P.terms():
        q = sp.Rational(cf)
        A[i][j] = Fraction(int(q.p), int(q.q))
    return A, n, m


def binom(n, k):
    return math.comb(n, k)


def bernstein_box(A, n, m, a0, a1, b0, b1):
    """Bernstein coefficients of sum A[i][j] t^i r^j on [a0,a1]x[b0,b1] (exact)."""
    # substitute t = a0 + (a1-a0) x, r = b0 + (b1-b0) y  -> power coefficients in x,y
    da, db = a1 - a0, b1 - b0
    # shift/scale in t
    B = [[Fraction(0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if A[i][j] == 0:
                continue
            # (a0 + da x)^i = sum_k C(i,k) a0^(i-k) da^k x^k
            for k in range(i + 1):
                ck = binom(i, k) * a0 ** (i - k) * da ** k
                for l in range(j + 1):
                    B[k][l] += A[i][j] * ck * binom(j, l) * b0 ** (j - l) * db ** l
    # power -> Bernstein on [0,1]^2: b_{ij} = sum_{k<=i, l<=j} C(i,k)/C(n,k) * C(j,l)/C(m,l) * B[k][l]
    Bz = [[Fraction(0)] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            s_ = Fraction(0)
            for k in range(i + 1):
                if all(B[k][l] == 0 for l in range(j + 1)):
                    continue
                fk = Fraction(binom(i, k), binom(n, k))
                for l in range(j + 1):
                    if B[k][l] != 0:
                        s_ += fk * Fraction(binom(j, l), binom(m, l)) * B[k][l]
            Bz[i][j] = s_
    return Bz


def positive_on(A, n, m, box, maxdepth=30):
    """exact: returns (ok, nboxes, witness). ok iff all Bernstein coefficients > 0 on every leaf box.
    Fails (ok False) when a corner value <= 0 is found or depth is exceeded."""
    stack = [(box, 0)]
    nb = 0
    while stack:
        (a0, a1, b0, b1), d = stack.pop()
        nb += 1
        Bz = bernstein_box(A, n, m, a0, a1, b0, b1)
        mn = min(min(row) for row in Bz)
        if mn > 0:
            continue
        # corner values are exact values of the polynomial
        for cv in (Bz[0][0], Bz[0][m], Bz[n][0], Bz[n][m]):
            if cv <= 0:
                return False, nb, (a0, a1, b0, b1, float(cv))
        if d >= maxdepth:
            return False, nb, (a0, a1, b0, b1, float(mn))
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2
        if (a1 - a0) >= (b1 - b0):
            stack += [((a0, am, b0, b1), d + 1), ((am, a1, b0, b1), d + 1)]
        else:
            stack += [((a0, a1, b0, bm), d + 1), ((a0, a1, bm, b1), d + 1)]
    return True, nb, None


def path1(name, num_den, Ub):
    Nexpr, Dexpr = num_den
    Ns, Ds = sp.Rational(Ub.numerator, Ub.denominator), None
    PN, PD = to_poly(Nexpr - Ns * Dexpr)       # (H - Ub) * Dexpr = PN/PD, PD = product of (1+t^2)^a (1+r^2)^b
    QN, QD = to_poly(Dexpr)
    box = (Fraction(0), TMAX, Fraction(0), TMAX)
    A, n, m = coeff_grid(PN)
    ok_num, nb1, w1 = positive_on(A, n, m, box)
    A2, n2, m2 = coeff_grid(QN)
    ok_den, nb2, w2 = positive_on(A2, n2, m2, box)
    # the polynomial denominators PD, QD are products of (1+t^2),(1+r^2) powers (positive): check by factor
    fPD = sp.factor_list(PD.as_expr()); fQD = sp.factor_list(QD.as_expr())
    okfac = all(str(f) in ('t**2 + 1', 'r**2 + 1') for f, e in fPD[1]) and fPD[0] > 0 and \
        all(str(f) in ('t**2 + 1', 'r**2 + 1') for f, e in fQD[1]) and fQD[0] > 0
    print('  path1 %-4s Ub=%s: deg(num)=(%d,%d) num>0 %s [%d boxes%s]; den>0 %s [%d boxes]; poly-denominators positive %s' %
          (name, float(Ub), n, m, ok_num, nb1, '' if w1 is None else ' witness %s' % (w1,), ok_den, nb2, okfac))
    return ok_num and ok_den and okfac


# ------------------------------------------------------------------ path 2: arb, step-by-step chains
flint.ctx.prec = 100
ARB = flint.arb


def arb_HC(a, b, Ub):
    """a, b arb intervals (radians) = tR, tL.  Returns lower-bound interval of (L - Ub) implied by the chains, as
    num/den with den > 0 required.  Step-by-step: nR.z1 >= -cR L + KR ; nL.z1 >= KL ; S y1 >= cL(...) + cR(...)."""
    cR, sR, cL, sL = a.cos(), a.sin(), b.cos(), b.sin()
    omR, omL = cR + sR, cL + sL
    y13R = ARB(1) / 2 + 1 + (1 + omR) / 2           # floor, 9->3 (width 1), 3->13 (sep (1+om)/2)
    y13L = ARB(1) / 2 + 1 + (1 + omL) / 2
    KR = cR * omR / 2 + sR * y13R + 1 + (1 + omR) / 2   # -cR*(L - omR/2) handled: constant part cR*omR/2
    KL = cL * omL / 2 + sL * y13L + 1 + (1 + omL) / 2
    S = sR * cL + cR * sL
    # S (L - 1/2) >= cL(-cR L + KR) + cR KL
    num = S / 2 + cL * KR + cR * KL - Ub * (S + cL * cR)
    den = S + cL * cR
    return num, den


def arb_HL3(a, b, Ub):
    c, s, cg, sg = a.cos(), a.sin(), b.cos(), b.sin()
    om = c + s
    rho = (1 + om) / 2
    rhog = (1 + cg + sg) / 2
    # lower chain u: u.z14 >= u.z11 + 2 rho + 1 ; p2 chain: p2.z16 >= p2.z11 + 2 rhog ; sg*u + c*p2 = cos(th-ga) e2
    cosd = c * cg + s * sg
    low = cosd / 2 + sg * (2 * rho + 1) + 2 * c * rhog         # <= sg u.z14 + c p2.z16
    # sg u.z14 <= sg (c(L-1/2) + s(L-3/2)) ; c p2.z16 <= c(-sg/2 + cg y16)
    # y16 bound: s^2 y16 <= L(1+cs) - K3  from  y3 >= s(c/2 + s y16 + rho + 1) + c(-s(L - om/2) + c(1/2 + rho) + 3), y3 <= L - om/2
    K3 = om / 2 + s * (c / 2 + rho + 1) + c * s * om / 2 + c * c * (ARB(1) / 2 + rho) + 3 * c
    # multiply the main inequality by s^2:  L*(s^2 sg (c+s) + c cg (1+cs)) >= s^2 (low + sg(c/2 + 3s/2) + c sg/2) + c cg K3
    den = s * s * sg * om + c * cg * (1 + c * s)
    num = s * s * (low + sg * (c / 2 + 3 * s / 2) + c * sg / 2) + c * cg * K3 - Ub * den
    return num, den


def path2(name, fn, Ub, amax, maxdepth=26, n0=32):
    """best-first adaptive bisection (heap keyed by the float value of num/den at the box centre, lowest first)."""
    import heapq
    Ubarb = ARB(Ub.numerator) / Ub.denominator
    A = amax
    def centre_key(a0, a1, b0, b1):
        am = (ARB((a0 + a1).numerator) / (a0 + a1).denominator) / 2 * A
        bm = (ARB((b0 + b1).numerator) / (b0 + b1).denominator) / 2 * A
        pn, pd = fn(am, bm, Ubarb)
        return float(pn.mid()) / max(float(pd.mid()), 1e-300), pn, pd, am, bm
    heap = []
    cnt = 0
    for i in range(n0):
        for j in range(n0):
            box = (Fraction(i, n0), Fraction(i + 1, n0), Fraction(j, n0), Fraction(j + 1, n0))
            k = centre_key(*box)[0]
            heapq.heappush(heap, (k, cnt, box, 0)); cnt += 1
    nb = 0
    while heap:
        k, _, (a0, a1, b0, b1), d = heapq.heappop(heap)
        nb += 1
        ia = (ARB(a0.numerator) / a0.denominator).union(ARB(a1.numerator) / a1.denominator) * A
        ib = (ARB(b0.numerator) / b0.denominator).union(ARB(b1.numerator) / b1.denominator) * A
        num, den = fn(ia, ib, Ubarb)
        if num > 0 and den > 0:
            continue
        _, pn, pd, am, bm = centre_key(a0, a1, b0, b1)
        if pn < 0 or pd < 0:
            return False, nb, 'certain failure at (%.6f, %.6f) deg' % (float(am.mid()) * 180 / math.pi, float(bm.mid()) * 180 / math.pi)
        if d >= maxdepth:
            return False, nb, 'depth limit at (%.6f,%.6f)' % (float(am.mid()) * 180 / math.pi, float(bm.mid()) * 180 / math.pi)
        mid_a, mid_b = (a0 + a1) / 2, (b0 + b1) / 2
        for bx in ((a0, mid_a, b0, mid_b), (mid_a, a1, b0, mid_b), (a0, mid_a, mid_b, b1), (mid_a, a1, mid_b, b1)):
            heapq.heappush(heap, (centre_key(*bx)[0], cnt, bx, d + 1)); cnt += 1
    return True, nb, None


def float_min(fn):
    import numpy as np
    from scipy.optimize import minimize
    best = (1e9, None)
    for a in np.linspace(0.001, 85, 171):
        for b in np.linspace(0.001, 85, 171):
            v = fn(a, b)
            if v < best[0]:
                best = (v, (a, b))
    rr = minimize(lambda p: fn(p[0], p[1]), best[1], method='Nelder-Mead', options=dict(xatol=1e-11, fatol=1e-15, maxiter=5000))
    return rr.fun, rr.x


if __name__ == "__main__":
    sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
    from closed import H_C2, H_L3
    T0 = time.time()
    amax_rad = 2 * math.atan(23 / 25)
    AMAX = 2 * ARB(23).__truediv__(25).atan()
    print('domain: angles in [0, %.6f] deg' % (amax_rad * 180 / math.pi))
    ok_all = True
    for name, sym, fl, af in (('C', HC_sym, H_C2, arb_HC), ('L3', HL3_sym, H_L3, arb_HL3)):
        vmin, xmin = float_min(fl)
        print('%s: FLOAT min H = %.12f at (%.6f, %.6f) deg; min - U = %.3e' % (name, vmin, xmin[0], xmin[1], vmin - 4.675530093604551))
        Ubad = Fraction(int(round((vmin + 2e-7) * 1e9)), 10 ** 9)
        nd = sym()
        g1 = path1(name, nd, UPLUS)
        b1 = path1(name + '-NC', nd, Ubad)
        g2, nbg, wg = path2(name, af, UPLUS, AMAX)
        print('  path2 %-4s Ub=%s: positive %s [%d boxes] %s' % (name, float(UPLUS), g2, nbg, wg or ''))
        b2, nbb, wb = path2(name + '-NC', af, Ubad, AMAX)
        print('  path2 %-4s Ub=%s: positive %s [%d boxes] %s' % (name + '-NC', float(Ubad), b2, nbb, wb or ''))
        ok = g1 and g2 and (not b1) and (not b2)
        print('  %s: good paths %s/%s, negative controls rejected %s/%s -> %s' % (name, g1, g2, not b1, not b2, 'OK' if ok else 'FAIL'))
        ok_all &= ok
    print('time %.1fs' % (time.time() - T0))
    print('EXIT', 0 if ok_all else 1)
    sys.exit(0 if ok_all else 1)
