"""K = Q[t]/(P_t) exact arithmetic via python-flint fmpq_poly, plus the exact
17-square configuration, the exact vanishing-atom (constraint) list, and a SOUND
exact sign test at t0.

All formulas for the configuration are transcribed from
/Users/lucas/Documents/ChatGPT/maths/root_stress_exact.py (which uses Fractions);
this module reproduces them with flint for speed and cross-checks every identity.
"""
from flint import fmpq_poly, fmpq, fmpz
from fractions import Fraction as F
import json, time

# P_t ascending, monic degree 18
PT_ASC = [-2, -4, -7, 20, 68, 132, -20, -380, -360, -116, 190, 60, 268, 236, 92, 44, 26, 8, 1]
DEG = 18
P = fmpq_poly(PT_ASC)
assert P.degree() == 18

class Kel:
    __slots__ = ("p",)
    def __init__(self, p):
        self.p = p % P if p.degree() >= DEG else p
    def __add__(self, o): return Kel(self.p + o.p)
    def __sub__(self, o): return Kel(self.p - o.p)
    def __neg__(self): return Kel(-self.p)
    def __mul__(self, o): return Kel((self.p * o.p) % P)
    def scal(self, c): return Kel(self.p * fmpq(c))
    def is_zero(self): return self.p.degree() < 0
    def __eq__(self, o): return (self.p - o.p).degree() < 0
    def __hash__(self): return hash(str(self.p))
    def inv(self):
        g, s, _ = self.p.xgcd(P)
        assert g.degree() == 0, "not invertible"
        return Kel((s / g[0]) % P)
    def __truediv__(self, o): return self * o.inv()
    def coeffs_asc(self):
        return [F(int(c.numer()), int(c.denom())) for c in [fmpq(self.p[i]) for i in range(DEG)]]
    def __repr__(self): return f"K({self.p})"

def kc(c): return Kel(fmpq_poly([fmpq(c)]))
ZERO = kc(0); ONE = kc(1); T = Kel(fmpq_poly([0, 1]))

def kpow(a, n):
    r = ONE
    for _ in range(n): r = r * a
    return r

def poly_in_t(desc):
    r = ZERO
    for c in desc: r = r * T + kc(c)
    return r

# ---- exact sign at t0 (SOUND interval-Horner bisection; see exactsign.py) ----
class RootSigner:
    def __init__(self, P_desc, a0, b0):
        self.P = [F(c) for c in P_desc]; self.a = F(a0); self.b = F(b0)
        fa, fb = self._ev(self.P, self.a), self._ev(self.P, self.b)
        assert fa != 0 and fb != 0 and (fa < 0) != (fb < 0)
        self.refinements = 0
    @staticmethod
    def _ev(c, x):
        r = F(0)
        for a in c: r = r * x + a
        return r
    @staticmethod
    def _ih(c, a, b):
        lo = hi = F(0)
        for co in c:
            p = (lo*a, lo*b, hi*a, hi*b)
            lo, hi = min(p), max(p); lo += co; hi += co
        return lo, hi
    def refine(self):
        m = (self.a + self.b) / 2
        fa = self._ev(self.P, self.a); fm = self._ev(self.P, m)
        assert fm != 0
        if (fa < 0) != (fm < 0): self.b = m
        else: self.a = m
        self.refinements += 1
    def sign(self, cdesc, max_refine=20000):
        c = [F(x) for x in cdesc]
        while len(c) > 1 and c[0] == 0: c = c[1:]
        if all(x == 0 for x in c): return 0
        for _ in range(max_refine):
            lo, hi = self._ih(c, self.a, self.b)
            if lo > 0: return 1
            if hi < 0: return -1
            self.refine()
        raise RuntimeError("sign undecided")

_RS = RootSigner(list(reversed(PT_ASC)), F(3, 8), F(1, 2))
def ksign(a):
    if a.is_zero(): return 0
    return _RS.sign(list(reversed(a.coeffs_asc())))

# ---------------- the configuration over K ----------------
W_NUM = [-600151, -4615129, -14153279, -21798257, -47351642, -123731249, -115522594,
         14421191, -89151527, 138987791, 209111141, 188406773, -23764236, -94078031,
         -52665380, -8098075, 14926500, 3689786]
Wk = poly_in_t(W_NUM).scal(fmpq(1, 4958176))
T2 = T*T + ONE
D = T*T - T.scal(2) - ONE
half = kc(fmpq(1, 2))
L = -( (T+ONE) * (T+kc(5)) ) / D
c = -( (T-ONE) * (T+ONE) ) / T2
s = T.scal(2) / T2
W2 = Wk*Wk + ONE
c7 = (ONE - Wk*Wk) / W2
s7 = Wk.scal(2) / W2
T2sq = T2*T2; T2cu = T2sq*T2
den2 = (T2sq*D).scal(2); den3 = (T2cu*D).scal(2)
x3 = poly_in_t([1,-12,-9,0,-13,-4,-3]) / den2
y3 = -poly_in_t([1,12,-9,16,11,4,5]) / den2
x8 = -poly_in_t([1,4,7,24,11,4,5]) / den2
y8 = poly_in_t([1,-8,-13,-16,-5,-8,-7]) / den2
x0 = -poly_in_t([3,0,-8,56,30,32,16,8,7]) / den3
y0 = poly_in_t([1,4,-36,-36,-18,-20,-20,-12,-7]) / den3
x5 = -poly_in_t([1,16,10,8,9]) / (T2*D).scal(2)
y5 = poly_in_t([3,2,5]) / T2.scal(2)
x13 = poly_in_t([151,-1052,-2151,0,-2651,-948,-349]) / (T2sq*D).scal(250)
y13 = poly_in_t([125,-2052,979,-2000,-1521,52,-375]) / (T2sq*D).scal(250)
x4 = -poly_in_t([21,8,379,600,479,192,121]) / (T2sq*D).scal(50)
y4 = poly_in_t([75,-308,-359,-400,-159,-92,-125]) / (T2sq*D).scal(50)
tm1 = T-ONE; tp1 = T+ONE
y15 = -poly_in_t([1,14,6,-6,-7]) / (tm1*tp1*D).scal(2)
x10 = poly_in_t([2,7,2,3]) / T2.scal(2)
def mono(ti, wi):
    r = ONE
    if ti: r = r * kpow(T, ti)
    if wi: r = r * kpow(Wk, wi)
    return r
def build(terms):
    r = ZERO
    for (ti, wi, co) in terms: r = r + mono(ti, wi).scal(co)
    return r
W2sq = W2*W2
x7 = build([(2,4,1),(2,3,-6),(2,2,4),(2,1,10),(2,0,3),(0,4,-1),(0,3,-2),(0,2,-4),(0,1,-2),(0,0,-3)]) / (tm1*tp1*W2sq).scal(2)
y7 = -build([(4,4,3),(4,3,-2),(4,2,-8),(4,1,-2),(4,0,5),(3,4,10),(3,3,4),(3,2,48),(3,1,4),(3,0,6),
             (2,4,6),(2,3,4),(2,2,24),(2,1,4),(2,0,2),(1,4,-10),(1,3,-4),(1,2,-16),(1,1,-4),(1,0,-6),
             (0,4,-9),(0,3,-2),(0,2,-16),(0,1,-2),(0,0,-7)]) / (tm1*tp1*W2sq*D).scal(2)
Z = ZERO; h = kc(fmpq(1,2)); h3 = kc(fmpq(3,2))
SQ = [(x0,y0,c,s), (h, L-h, ONE, Z), (h,h,ONE,Z), (x3,y3,c,s), (x4,y4,c,s), (x5,y5,c,s),
      (h,h3,ONE,Z), (x7,y7,c7,s7), (x8,y8,c,s), (h3,h,ONE,Z), (x10, L-h, ONE, Z),
      (L-h, h, ONE, Z), (L-h3, h, ONE, Z), (x13,y13,c,s), (L-h, L-h, ONE, Z),
      (h, y15, ONE, Z), (L-h, h3, ONE, Z)]
N = 17
for j,(X,Y,C,S) in enumerate(SQ):
    assert (C*C + S*S - ONE).is_zero(), f"sq{j} not a rotation"

def vert(j, k):
    X, Y, C, S = SQ[j]
    e1, e2 = [(1,1),(-1,1),(-1,-1),(1,-1)][k]
    ux, uy = C.scal(fmpq(1,2)), S.scal(fmpq(1,2))
    vx, vy = (-S).scal(fmpq(1,2)), C.scal(fmpq(1,2))
    return X + ux.scal(e1) + vx.scal(e2), Y + uy.scal(e1) + vy.scal(e2)

def nrm(j, m):
    X, Y, C, S = SQ[j]
    return [(C,S), (-S,C), (-C,-S), (S,-C)][m]

NV = 3*N + 1; IL = 3*N

def build_rows():
    rows = []
    for i in range(N):
        for k in range(4):
            px, py = vert(i, k)
            rx, ry = px - SQ[i][0], py - SQ[i][1]
            for name, g, dx, dy, dth, dL in (
                    ("x>=0", px, 1, 0, -ry, 0), ("y>=0", py, 0, 1, rx, 0),
                    ("x<=L", L - px, -1, 0, ry, 1), ("y<=L", L - py, 0, -1, -rx, 1)):
                if g.is_zero():
                    gr = {3*i: kc(dx), 3*i+1: kc(dy), 3*i+2: dth}
                    if dL: gr[IL] = ONE
                    rows.append((f"wall {name} sq{i} v{k}", gr, ("wall", i, name, k)))
    for o in range(N):
        for q in range(N):
            if o == q: continue
            for m in range(4):
                nx, ny = nrm(o, m)
                for k in range(4):
                    px, py = vert(q, k)
                    g = nx*(px - SQ[o][0]) + ny*(py - SQ[o][1]) - half
                    if g.is_zero():
                        rox, roy = px - SQ[o][0], py - SQ[o][1]
                        rpx, rpy = px - SQ[q][0], py - SQ[q][1]
                        gr = {}
                        def acc(i, v): gr[i] = (gr[i] + v) if i in gr else v
                        acc(3*q, nx); acc(3*q+1, ny); acc(3*o, -nx); acc(3*o+1, -ny)
                        acc(3*q+2, nx*(-rpy) + ny*rpx)
                        acc(3*o+2, (-ny)*rox + nx*roy)
                        rows.append((f"pair o{o} m{m} <- sq{q} v{k}", gr, ("pair", o, m, q, k)))
    return rows

TV = F("0.468381459523531942037051348282975136065734703924791112046142")
def kf(a):
    r = 0.0
    for co in reversed(a.coeffs_asc()): r = r*float(TV) + float(co)
    return r
