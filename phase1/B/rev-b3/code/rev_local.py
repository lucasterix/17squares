"""rev-b3: independent check of the local lemma (M),(V) with own forward-mode dual numbers over arb (no sympy.diff),
own formulas; plus W1=W2=0 at E1 to 60 digits (mpmath, e1.py data).  NONTIGHT=1: L = U fixed, u8 shifted by [0,Sigma+]."""
import os, sys, itertools
from flint import arb, ctx
import mpmath as mp
from rev_common import t0_isolating, U_of_t
ctx.prec = 100
NT = os.environ.get('NONTIGHT', '0') == '1'
H = arb(1)/2
class D:
    __slots__ = ('v', 'd')
    def __init__(s, v, d=0): s.v = v if isinstance(v, arb) else arb(v); s.d = d if isinstance(d, arb) else arb(d)
    def __add__(a, b): b = b if isinstance(b, D) else D(b); return D(a.v + b.v, a.d + b.d)
    __radd__ = __add__
    def __sub__(a, b): b = b if isinstance(b, D) else D(b); return D(a.v - b.v, a.d - b.d)
    def __rsub__(a, b): return D(b) - a
    def __neg__(a): return D(-a.v, -a.d)
    def __mul__(a, b): b = b if isinstance(b, D) else D(b); return D(a.v*b.v, a.d*b.v + a.v*b.d)
    __rmul__ = __mul__
    def __truediv__(a, b):
        b = b if isinstance(b, D) else D(b); return D(a.v/b.v, (a.d*b.v - a.v*b.d)/(b.v*b.v))
    def __rtruediv__(a, b): return D(b)/a
    def sin(a): return D(a.v.sin(), a.v.cos()*a.d)
    def cos(a): return D(a.v.cos(), -a.v.sin()*a.d)
a_, b_ = t0_isolating(); Ta = arb(a_.numerator)/a_.denominator; Tb = arb(b_.numerator)/b_.denominator
U = U_of_t(Ta).union(U_of_t(Tb))
def W(th, ph):
    c, s = th.cos(), th.sin()
    L = D(U) if NT else (3 + 2*c + 3*s)/(c + s)
    P3 = -s*(L - 2) + c + arb(3)/2; P8 = -s*(L - 1) + 2*c + arb(3)/2
    P0 = 1 + (-s*(L - (c + s)/2) + c*(2 + (c + s)/2))
    Yq = (P3 + H + s)/c + 1; Xr = (c*(L - 1) - P0 - H)/s - 1
    cp, sp = ph.cos(), ph.sin()
    sig = sp*c - cp*s; kap = cp*c + sp*s
    alo = cp + sp*Yq + H; ahi = cp*Xr + sp*(L - 1) - H; bhi = -sp + cp*(L - 1) - H
    return ahi - alo, sig*(alo + H) + kap*(bhi - H) - P8 - H, sig, kap, L, Yq, Xr, c, s
TH0 = 0.8760687339766656; PHI0 = 0.6392056569382095; CX0 = 1.430456380947585; CY0 = 3.372493861493854
N = ((TH0 - 0.01, TH0 + 0.01), (PHI0 - 0.02, PHI0 + 0.02)); CB = ((CX0 - 0.04, CX0 + 0.04), (CY0 - 0.04, CY0 + 0.04))
def I(lo, hi): return arb(lo).union(arb(hi))
def grid(box, n):
    return itertools.product(*[[(lo + (hi - lo)*i/n, lo + (hi - lo)*(i + 1)/n) for i in range(n)] for (lo, hi) in box])
ok = True; n = 0
for (tb, pb) in grid(N, 50):
    t, p = I(*tb), I(*pb)
    W1t, W2t, sg, kp, *_ = W(D(t, 1), D(p, 0))
    W1p, W2p, *_ = W(D(t, 0), D(p, 1))
    conds = [W1t.d > 0, W1p.d < 0, W2t.d > 0, W2p.d > 0, sg.v < 0, kp.v > 0]
    n += 1
    if not all(conds): ok = False; print("(M) FAIL", tb, pb, conds); break
print(f"(M) own dual-number arb check on 50x50 subdivision of N ({'NT' if NT else 'tight'}): {'ok' if ok else 'FAIL'}")
okV = True
for (tb, pb, xb, yb) in grid(N + CB, 8):
    t, p, cx, cy = I(*tb), I(*pb), I(*xb), I(*yb)
    W1, W2, sg, kp, L, Yq, Xr, c, s = W(D(t), D(p))
    L, Yq, Xr, c, s = L.v, Yq.v, Xr.v, c.v, s.v
    cp, sp = p.cos(), p.sin()
    Px, Py = 1 - cx, L - 1 - cy; Qx, Qy = 1 - cx, Yq - cy; Rx, Ry = Xr - cx, L - 1 - cy
    e1 = lambda x, y: cp*x + sp*y; e2 = lambda x, y: -sp*x + cp*y
    u3t = c + 2*s + H; u8lo = u3t + 1
    if NT:
        Lf = (3 + 2*c + 3*s)/(c + s); Sg = ((U - Lf)*(c + s)).upper(); u8 = u8lo + (arb(0).union(Sg) if Sg > 0 else arb(0))
    else:
        u8 = u8lo
    V3x = cx + (cp + sp)/2; V3y = cy + (sp - cp)/2
    du = c*V3x + s*V3y - u8
    cs = [e1(Px, Py).abs_upper() < H, e2(Px, Py) > -H, e2(Qx, Qy).abs_upper() < H, e1(Qx, Qy) < H,
          e2(Rx, Ry).abs_upper() < H, e1(Rx, Ry) > -H, du.abs_upper() < H]
    if not all(cs): okV = False; print("(V) FAIL", tb, pb, xb, yb, cs); break
print(f"(V) own arb check on 8^4 subdivision of R_loc: {'ok' if okV else 'FAIL'}")
# W1 = W2 = 0 at E1 (60 digits, e1.py reconstruction of the exact data)
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1')
import e1
mp.mp.dps = 60
th0 = mp.atan2(e1.s, e1.c); ph0 = e1.th7
def Wmp(th, ph):
    c, s = mp.cos(th), mp.sin(th); L = (3 + 2*c + 3*s)/(c + s)
    P3 = -s*(L - 2) + c + mp.mpf(3)/2; P8 = -s*(L - 1) + 2*c + mp.mpf(3)/2; P0 = 1 + (-s*(L - (c + s)/2) + c*(2 + (c + s)/2))
    Yq = (P3 + mp.mpf(1)/2 + s)/c + 1; Xr = (c*(L - 1) - P0 - mp.mpf(1)/2)/s - 1
    cp, sp = mp.cos(ph), mp.sin(ph); sig = sp*c - cp*s; kap = cp*c + sp*s
    alo = cp + sp*Yq + mp.mpf(1)/2; ahi = cp*Xr + sp*(L - 1) - mp.mpf(1)/2; bhi = -sp + cp*(L - 1) - mp.mpf(1)/2
    return ahi - alo, sig*(alo + mp.mpf(1)/2) + kap*(bhi - mp.mpf(1)/2) - P8 - mp.mpf(1)/2
w1, w2 = Wmp(th0, ph0)
print("W1(E1), W2(E1) at 60 digits:", mp.nstr(w1, 5), mp.nstr(w2, 5), " th0 in N:", N[0][0] < float(th0) < N[0][1], " phi0 in N:", N[1][0] < float(ph0) < N[1][1])
sys.exit(0 if (ok and okV and abs(w1) < 1e-50 and abs(w2) < 1e-50) else 1)
