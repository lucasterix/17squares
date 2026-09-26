"""Local lemma (Lemma L in pocket_theorem.tex), verified with TWO interval libraries
(python-flint arb and mpmath.iv) on a subdivision of N and R_loc.

N     = [TH0-0.01, TH0+0.01] x [PHI0-0.02, PHI0+0.02]          (th, phi) in radians
R_loc = N x [CX0-0.04, CX0+0.04] x [CY0-0.04, CY0+0.04]         (must match pocket_bnb.py)

Checks:
 (M)  on N: dW1/dth > 0, dW1/dphi < 0, dW2/dth > 0, dW2/dphi > 0, sin(phi-th) < 0 < cos(phi-th);
 (V)  on R_loc (branch validity): |e1'.(P-C)|<1/2, e2'.(P-C)>-1/2; |e2'.(Q-C)|<1/2, e1'.(Q-C)<1/2;
      |e2'.(R-C)|<1/2, e1'.(R-C)>-1/2; |u.V3 - u8| < 1/2;
 (Z)  (TH0, PHI0) lies in the interior of N (TH0 from the exact isolating interval of t0).
W1 = W2 = 0 at (TH0, PHI0) is the EXACT identity checked in exact_identities.py.
Exit code 0 iff all checks pass with both libraries.
"""
import sys, math, itertools
import sympy as sp
from flint import arb, ctx
import mpmath
from mpmath import iv
ctx.prec = 100
iv.prec = 100

import os
NT = os.environ.get('NONTIGHT', '0') == '1'
th, ph, cx, cy, Lc, du8 = sp.symbols('th ph cx cy Lc du8')
H = sp.Rational(1, 2)
c, s = sp.cos(th), sp.sin(th)
cp, spp = sp.cos(ph), sp.sin(ph)
Lf_expr = (3 + 2*c + 3*s)/(c + s)
L = Lc if NT else Lf_expr
P3 = -s*(L - 2) + c + sp.Rational(3, 2)
P8 = -s*(L - 1) + 2*c + sp.Rational(3, 2)
P0 = -s*L + 2*c + (c + s)**2/2 + 1
Yq = 1 + (P3 + H + s)/c
Xr = (c*(L - 1) - P0 - H)/s - 1
alo = cp + spp*Yq + H
ahi = cp*Xr + spp*(L - 1) - H
bhi = -spp + cp*(L - 1) - H
sig = sp.sin(ph - th); kap = sp.cos(ph - th)
W1 = ahi - alo
W2 = sig*(alo + H) + kap*(bhi - H) - P8 - H
exprs_M = {
    'dW1/dth>0': sp.diff(W1, th), 'dW1/dphi<0': -sp.diff(W1, ph),
    'dW2/dth>0': sp.diff(W2, th), 'dW2/dphi>0': sp.diff(W2, ph),
    '-sin(phi-th)>0': -sig, 'cos(phi-th)>0': kap}
# branch validity (quantities that must be > 0 on R_loc)
e1 = (cp, spp); e2 = (-spp, cp)
Pp = (1, L - 1); Qp = (1, Yq); Rp = (Xr + 0, L - 1)
dot = lambda a, b: a[0]*b[0] + a[1]*b[1]
PC = (Pp[0] - cx, Pp[1] - cy); QC = (Qp[0] - cx, Qp[1] - cy); RC = (Rp[0] - cx, Rp[1] - cy)
V3 = (cx + (cp + spp)/2, cy + (spp - cp)/2)
u8 = c + 2*s + H + 1 + du8
exprs_V = {
    'P: 1/2-|e1.(P-C)|  (+)': H - dot(e1, PC), 'P: 1/2-|e1.(P-C)|  (-)': H + dot(e1, PC),
    'P: e2.(P-C)+1/2': dot(e2, PC) + H,
    'Q: 1/2-e2.(Q-C)': H - dot(e2, QC), 'Q: 1/2+e2.(Q-C)': H + dot(e2, QC), 'Q: 1/2-e1.(Q-C)': H - dot(e1, QC),
    'R: 1/2-e2.(R-C)': H - dot(e2, RC), 'R: 1/2+e2.(R-C)': H + dot(e2, RC), 'R: e1.(R-C)+1/2': dot(e1, RC) + H,
    'V3: 1/2-(u.V3-u8)': H - (c*V3[0] + s*V3[1] - u8), 'V3: 1/2+(u.V3-u8)': H + (c*V3[0] + s*V3[1] - u8)}

arbmod = [{'sin': lambda x: x.sin(), 'cos': lambda x: x.cos()}]
ivmod = [{'sin': iv.sin, 'cos': iv.cos}]
fM_arb = {k: sp.lambdify((th, ph, Lc), e, modules=arbmod) for k, e in exprs_M.items()}
fM_iv = {k: sp.lambdify((th, ph, Lc), e, modules=ivmod) for k, e in exprs_M.items()}
fV_arb = {k: sp.lambdify((th, ph, cx, cy, Lc, du8), e, modules=arbmod) for k, e in exprs_V.items()}
fLf_arb = sp.lambdify((th,), Lf_expr, modules=arbmod)
fV_iv = {k: sp.lambdify((th, ph, cx, cy, Lc, du8), e, modules=ivmod) for k, e in exprs_V.items()}
fLf_iv = sp.lambdify((th,), Lf_expr, modules=ivmod)

TH0 = 0.8760687339766656; PHI0 = 0.6392056569382095; CX0 = 1.430456380947585; CY0 = 3.372493861493854
N = ((TH0 - 0.01, TH0 + 0.01), (PHI0 - 0.02, PHI0 + 0.02))
CB = ((CX0 - 0.04, CX0 + 0.04), (CY0 - 0.04, CY0 + 0.04))

def A(lo, hi): return arb(lo).union(arb(hi))
def V(lo, hi): return iv.mpf([lo, hi])
def pos_arb(x): return bool(x > 0)
def pos_iv(x): return x.a > 0

def grid(box, n):
    axes = []
    for (lo, hi) in box:
        pts = [lo + (hi - lo)*i/n for i in range(n)] + [hi]
        axes.append(list(zip(pts[:-1], pts[1:])))
    return itertools.product(*axes)

def U_enc(lib):
    from e1exact import isolate
    lo, hi = isolate(bits=150)
    if lib == 'arb':
        T = (arb(lo.numerator)/lo.denominator).union(arb(hi.numerator)/hi.denominator)
    else:
        T = iv.mpf([iv.mpf(lo.numerator)/lo.denominator, iv.mpf(hi.numerator)/hi.denominator])
    return (T + 1)*(T + 5)/(1 + 2*T - T*T)

def check(nM=40, nV=6):
    ok = True; worst = {}
    print("mode:", "NON-TIGHT (L = U fixed, u8 in [tight, tight + Sigma])" if NT else "chain-tight (L = f(th))")
    for lib, fM, fV, mk, pos in (('arb', fM_arb, fV_arb, A, pos_arb), ('mpmath.iv', fM_iv, fV_iv, V, pos_iv)):
        Uv = U_enc(lib)
        fLf = fLf_arb if lib == 'arb' else fLf_iv
        def Lval(thI):
            return Uv if NT else mk(0, 0)   # unused in tight mode (L is an expression in th)
        def du8val(thI):
            if not NT:
                return mk(0, 0)
            cI = thI.cos() if lib == 'arb' else iv.cos(thI)
            sI = thI.sin() if lib == 'arb' else iv.sin(thI)
            Sig = (Uv - fLf(thI))*(cI + sI)
            hi = Sig.upper() if lib == 'arb' else Sig.b
            if lib == 'arb':
                return arb(0).union(hi) if hi > 0 else arb(0)
            return iv.mpf([0, hi]) if hi > 0 else iv.mpf(0)
        cnt = 0
        for sub in grid(N, nM):
            args = [mk(*r) for r in sub]
            args = args + [Lval(args[0])]
            for k, f in fM.items():
                cnt += 1
                if not pos(f(*args)):
                    ok = False; print("FAIL", lib, k, sub); break
        print(f"[{lib}] (M) {cnt} interval evaluations on {nM}x{nM} subdivision of N: {'ok' if ok else 'FAIL'}")
        cnt = 0
        for sub in grid(N + CB, nV):
            args = [mk(*r) for r in sub]
            args = args + [Lval(args[0]), du8val(args[0])]
            for k, f in fV.items():
                cnt += 1
                if not pos(f(*args)):
                    ok = False; print("FAIL", lib, k, sub); break
        print(f"[{lib}] (V) {cnt} interval evaluations on {nV}^4 subdivision of R_loc: {'ok' if ok else 'FAIL'}")
    # (Z): exact theta0 = 2 atan(t0), t0 in rational isolating interval
    from e1exact import isolate, W_NUM, W_DEN, hor
    from fractions import Fraction as Fr
    lo, hi = isolate(bits=120)
    t0 = arb(Fr(lo).numerator)/arb(Fr(lo).denominator)
    t1 = arb(Fr(hi).numerator)/arb(Fr(hi).denominator)
    tt = t0.union(t1)
    th0 = 2*tt.atan()
    w = sum(arb(a)*tt**(len(W_NUM) - 1 - i) for i, a in enumerate(W_NUM))/W_DEN
    phi0 = 2*w.atan()
    z = (th0 - N[0][0] > 0) and (N[0][1] - th0 > 0) and (phi0 - N[1][0] > 0) and (N[1][1] - phi0 > 0)
    print("(Z) th0 =", th0, " phi0 =", phi0, " interior of N:", z)
    ok = ok and z
    return ok

if __name__ == "__main__":
    ok = check()
    print("LOCAL LEMMA CHECKS PASS" if ok else "LOCAL LEMMA CHECK FAILURE")
    sys.exit(0 if ok else 1)
