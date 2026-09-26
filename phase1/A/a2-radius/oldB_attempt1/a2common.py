"""Shared producer utilities for a2-radius (NOT used by the independent checker check_a2.py).

Imports the exact chart of a1-exact-cones (read-only): kfield.py (K = Q[t]/(P_t), exact E1) and chart.py
(row specs of charts A and B).  Adds arb box enclosures of poses and of row values / Hessians.

Chart variables z = (x_i, y_i, phi_i), i in the chart squares; theta_i = theta_i^{E1} + phi_i (signed, no folding).
Box B(r) = {z : |z|_inf <= r}.
"""
import sys, json, hashlib
from fractions import Fraction
A1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1-exact-cones'
sys.path.insert(0, A1)
from flint import arb, fmpq, fmpz, ctx
import kfield as KF
from kfield import K, SQ, EK, enclose, sign, ZERO, ONE
import chart as CH

WORKPREC = 256


def q_up(x, den_bits=64):
    """rational upper bound (Fraction) of arb x, denominator 2^den_bits (rounded UP)"""
    u = x.upper()
    m, e = u.man_exp()
    m = int(m); e = int(e)
    v = Fraction(m) * (Fraction(2) ** e)
    D = 2 ** den_bits
    num = -((-v.numerator * D) // v.denominator)  # ceil
    return Fraction(num, D)


def q_low(x, den_bits=64):
    lo = x.lower()
    m, e = lo.man_exp()
    v = Fraction(int(m)) * (Fraction(2) ** int(e))
    D = 2 ** den_bits
    num = (v.numerator * D) // v.denominator    # floor
    return Fraction(num, D)


def fr2arb(f):
    return arb(fmpq(f.numerator, f.denominator))


_E1 = {}


def e1_arb(i):
    """arb enclosures (x, y, cos, sin) of E1 square i (from exact K data)"""
    if i not in _E1:
        _E1[i] = tuple(enclose(v) for v in SQ[i])
    return _E1[i]


def pose_box(i, r):
    """arb enclosures (X, Y, C, S) of the pose of square i over |z|_inf <= r (r: Fraction or 0)"""
    old = ctx.prec
    ctx.prec = WORKPREC
    x, y, c0, s0 = e1_arb(i)
    if r == 0:
        X, Y, C, S = x, y, c0, s0
    else:
        R = arb(fmpq(r.numerator, r.denominator))
        ph = arb(0, fmpq(r.numerator, r.denominator))
        cp, sp = ph.cos(), ph.sin()
        X = x + arb(0, fmpq(r.numerator, r.denominator))
        Y = y + arb(0, fmpq(r.numerator, r.denominator))
        C = c0 * cp - s0 * sp
        S = s0 * cp + c0 * sp
    ctx.prec = old
    return X, Y, C, S


def normal_arb(C, S, m):
    return [(C, S), (-S, C), (-C, -S), (S, -C)][m]


def voff_arb(C, S, k):
    e1, e2 = EK[k]
    return ((C * e1 - S * e2) / 2, (S * e1 + C * e2) / 2)


def row_hess_arb(spec, r):
    """Hessian entries of row spec over the box: dict {(va, vb): arb} with va <= vb in the key order
    (i, c) with c in 'x','y','t' (t = phi_i).  Formulas (derived in a2_radius.tex, Lemma 2):
      wall x>=0 : H[ti,ti] = -(R_i r_k)_x ; y>=0: -(R_i r_k)_y ; x<=L: +(R_i r_k)_x ; y<=L: +(R_i r_k)_y
      shelf     : H[t6,t6] = -(R_6 r_k)_y
      pair/strut (owner o, edge m, other q, vertex k), n = n_{o,m}, P = P_{q,k}:
         H[to,to] = -n.(P - a_o); H[to,xo] = n_y; H[to,yo] = -n_x; H[to,xq] = -n_y; H[to,yq] = n_x;
         H[to,tq] = n.(P - a_q);  H[tq,tq] = -n.(P - a_q)
    """
    old = ctx.prec
    ctx.prec = WORKPREC
    H = {}
    t = spec[0]
    if t in ("wall", "shelf"):
        if t == "wall":
            _, i, k, w = spec
        else:
            _, i, k = spec; w = "shelf"
        X, Y, C, S = pose_box(i, r)
        ox, oy = voff_arb(C, S, k)
        val = {"x>=0": -ox, "y>=0": -oy, "x<=L": ox, "y<=L": oy, "shelf": -oy}[w]
        H[((i, "t"), (i, "t"))] = val
    else:
        _, o, m, q, k = spec
        Xo, Yo, Co, So = pose_box(o, r)
        Xq, Yq, Cq, Sq = pose_box(q, r)
        nx, ny = normal_arb(Co, So, m)
        ox, oy = voff_arb(Cq, Sq, k)
        dPo = (Xq - Xo + ox, Yq - Yo + oy)
        H[((o, "t"), (o, "t"))] = -(nx * dPo[0] + ny * dPo[1])
        H[((o, "t"), (o, "x"))] = ny
        H[((o, "t"), (o, "y"))] = -nx
        H[((o, "t"), (q, "x"))] = -ny
        H[((o, "t"), (q, "y"))] = nx
        H[((o, "t"), (q, "t"))] = nx * ox + ny * oy
        H[((q, "t"), (q, "t"))] = -(nx * ox + ny * oy)
    ctx.prec = old
    out = {}
    for (a, b), v in H.items():
        key = (a, b) if vkey(a) <= vkey(b) else (b, a)
        out[key] = v
    return out


def vkey(v):
    return (v[0], "xyt".index(v[1]))


def vname(v):
    return "%d:%s" % v


def row_value_arb(spec, r, Lside=None):
    """arb enclosure of the row value g(z) over the box (side fixed at U unless Lside arb given)"""
    old = ctx.prec
    ctx.prec = WORKPREC
    t = spec[0]
    if t in ("wall", "shelf"):
        if t == "wall":
            _, i, k, w = spec
        else:
            _, i, k = spec; w = "shelf"
        X, Y, C, S = pose_box(i, r)
        ox, oy = voff_arb(C, S, k)
        Lv = enclose(KF.L) if Lside is None else Lside
        v = {"x>=0": X + ox, "y>=0": Y + oy, "x<=L": Lv - X - ox, "y<=L": Lv - Y - oy, "shelf": Y + oy - 1}[w]
    else:
        _, o, m, q, k = spec
        off = arb(fmpq(1, 2)) if t == "pair" else arb(fmpq(3, 2))
        Xo, Yo, Co, So = pose_box(o, r)
        Xq, Yq, Cq, Sq = pose_box(q, r)
        nx, ny = normal_arb(Co, So, m)
        ox, oy = voff_arb(Cq, Sq, k)
        v = nx * (Xq - Xo + ox) + ny * (Yq - Yo + oy) - off
    ctx.prec = old
    return v


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fstr(f):
    return "%d/%d" % (f.numerator, f.denominator) if f.denominator != 1 else "%d" % f.numerator


def fparse(s):
    return Fraction(s)
