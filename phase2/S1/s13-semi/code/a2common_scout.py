"""Shared PRODUCER utilities for a2-radius, chart B' (NOT used by the independent checker check_a2.py).

Imports the exact chart B' of a1b-chartBprime (read-only): kfield.py (K = Q[t]/(P_t), exact E1; identical to
A1's) and chart.py (row specs; chart 'Bp').  Adds arb box enclosures of poses and of row values / Hessians.

Chart variables z = (x_i, y_i, phi_i), i in the 13 chart squares; theta_i = theta_i^{E1} + phi_i (signed, no
folding; labelled E1 frame of SOLUTION_20260922_2045.tex).  Box B(r) = {z : |z|_inf <= r}.
"""
import sys, json, hashlib
from fractions import Fraction
A1B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a1b-chartBprime'
sys.path.insert(0, A1B)
from flint import arb, fmpq, fmpz, ctx
import kfield as KF
from kfield import K, SQ, EK, enclose, sign, ZERO, ONE
import chart as CH

WORKPREC = 256
CHART = "Bp"


def q_up(x, den_bits=64):
    """rational upper bound (Fraction) of arb x, denominator 2^den_bits (rounded UP)"""
    u = x.upper()
    m, e = u.man_exp()
    v = Fraction(int(m)) * (Fraction(2) ** int(e))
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
    """arb enclosures (X, Y, C, S) of the pose of square i over |z|_inf <= r (r: Fraction; 0 = E1)"""
    old = ctx.prec
    ctx.prec = WORKPREC
    x, y, c0, s0 = e1_arb(i)
    if r == 0:
        X, Y, C, S = x, y, c0, s0
    else:
        rq = fmpq(r.numerator, r.denominator)
        ph = arb(0, rq)
        cp, sp = ph.cos(), ph.sin()
        X = x + arb(0, rq)
        Y = y + arb(0, rq)
        C = c0 * cp - s0 * sp
        S = s0 * cp + c0 * sp
    ctx.prec = old
    return X, Y, C, S


def normal_arb(C, S, m):
    return [(C, S), (-S, C), (-C, -S), (S, -C)][m]


def body_point(spec_kind, k):
    """body coordinates (p, q) (Fractions) of the moving point: vertex k, or 'mid3' = midpoint of edge 3"""
    if spec_kind == "mid3":
        return (Fraction(0), Fraction(-1, 2))
    e1, e2 = EK[k]
    return (Fraction(e1, 2), Fraction(e2, 2))


def roff_arb(C, S, pq):
    """R(theta) (p, q) with R = [[C, -S], [S, C]]"""
    p, q = fr2arb(pq[0]), fr2arb(pq[1])
    return (C * p - S * q, S * p + C * q)


def row_hess_arb(spec, r):
    """Hessian entries of row spec over the box: dict {(va, vb): arb} with va <= vb in the key order
    (i, c), c in 'x','y','t' (t = phi_i).  Closed forms (a2_radius_Bp.tex, Lemma 2):
      point row (wall / shelfmid), body point r0 of square i, rho = R_i r0:
         x>=0 : H[ti,ti] = -rho_x ; y>=0 and shelfmid: -rho_y ; x<=L: +rho_x ; y<=L: +rho_y
      pair/strut (owner o, edge m, other q, vertex k), n = n_{o,m}, rho = R_q r0 (offset of P_{q,k}):
         H[to,to] = -n.(P - a_o); H[to,xo] = n_y; H[to,yo] = -n_x; H[to,xq] = -n_y; H[to,yq] = n_x;
         H[to,tq] = n.rho;  H[tq,tq] = -n.rho
    """
    old = ctx.prec
    ctx.prec = WORKPREC
    H = {}
    t = spec[0]
    if t in ("wall", "shelfmid"):
        if t == "wall":
            _, i, k, w = spec
            pq = body_point("v", k)
        else:
            i = spec[1]; w = "shelfmid"
            pq = body_point("mid3", None)
        X, Y, C, S = pose_box(i, r)
        ox, oy = roff_arb(C, S, pq)
        val = {"x>=0": -ox, "y>=0": -oy, "x<=L": ox, "y<=L": oy, "shelfmid": -oy}[w]
        H[((i, "t"), (i, "t"))] = val
    elif t in ("pair", "strut"):
        _, o, m, q, k = spec
        Xo, Yo, Co, So = pose_box(o, r)
        Xq, Yq, Cq, Sq = pose_box(q, r)
        nx, ny = normal_arb(Co, So, m)
        ox, oy = roff_arb(Cq, Sq, body_point("v", k))
        dPo = (Xq - Xo + ox, Yq - Yo + oy)
        H[((o, "t"), (o, "t"))] = -(nx * dPo[0] + ny * dPo[1])
        H[((o, "t"), (o, "x"))] = ny
        H[((o, "t"), (o, "y"))] = -nx
        H[((o, "t"), (q, "x"))] = -ny
        H[((o, "t"), (q, "y"))] = nx
        H[((o, "t"), (q, "t"))] = nx * ox + ny * oy
        H[((q, "t"), (q, "t"))] = -(nx * ox + ny * oy)
    else:
        raise ValueError(spec)
    ctx.prec = old
    out = {}
    for (a, b), v in H.items():
        key = (a, b) if vkey(a) <= vkey(b) else (b, a)
        out[key] = out[key] + v if key in out else v
    return out


def vkey(v):
    return (v[0], "xyt".index(v[1]))


def vname(v):
    return "%d:%s" % v


def row_value_arb(spec, r, dL=None):
    """arb enclosure of the row value g(z) (+ aL dL) over the box (side U + dL; dL arb or None = 0)"""
    old = ctx.prec
    ctx.prec = WORKPREC
    t = spec[0]
    Lv = enclose(KF.L) + (dL if dL is not None else 0)
    if t in ("wall", "shelfmid"):
        if t == "wall":
            _, i, k, w = spec
            pq = body_point("v", k)
        else:
            i = spec[1]; w = "shelfmid"
            pq = body_point("mid3", None)
        X, Y, C, S = pose_box(i, r)
        ox, oy = roff_arb(C, S, pq)
        v = {"x>=0": X + ox, "y>=0": Y + oy, "x<=L": Lv - X - ox, "y<=L": Lv - Y - oy, "shelfmid": Y + oy - 1}[w]
    else:
        _, o, m, q, k = spec
        off = arb(fmpq(1, 2)) if t == "pair" else arb(fmpq(3, 2))
        Xo, Yo, Co, So = pose_box(o, r)
        Xq, Yq, Cq, Sq = pose_box(q, r)
        nx, ny = normal_arb(Co, So, m)
        ox, oy = roff_arb(Cq, Sq, body_point("v", k))
        v = nx * (Xq - Xo + ox) + ny * (Yq - Yo + oy) - off
    ctx.prec = old
    return v


def sha256_file(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fstr(f):
    return "%d/%d" % (f.numerator, f.denominator) if f.denominator != 1 else "%d" % f.numerator


def fparse(s):
    return Fraction(s)


# ---------------- chart B' structure ----------------
ch = CH.chart_def(CHART)
VAR = ch["var"]
VIDX = {v: k for k, v in enumerate(VAR)}
NV = len(VAR)
VNAME = {vname(v): k for k, v in enumerate(VAR)}
SPEC = {}
RAW = []
for _sel, _rows in CH.selections(ch):
    RAW.append([CH.spec_str(s) for s in _rows])
    for s in _rows:
        SPEC[CH.spec_str(s)] = s
GR = {}
for _sid, _s in SPEC.items():
    _g, _dL = CH.row_grad(_s)
    GR[_sid] = ({VIDX[kk]: v for kk, v in _g.items()}, _dL)


def sig(sid):
    g, dL = GR[sid]
    return (dL,) + tuple(sorted((k, str(v.p)) for k, v in g.items()))


def align(rep, mem):
    """position-wise matching of member rows to representative rows by EXACT gradient"""
    pool = {}
    for sid in mem:
        pool.setdefault(sig(sid), []).append(sid)
    out = []
    for sid in rep:
        out.append(pool[sig(sid)].pop())
    assert all(len(v) == 0 for v in pool.values())
    return out


MODULI_PATH = A1B + "/moduli_Bprime.json"


def build_classes(hess_path, need_moduli=True):
    """32 first-order classes (representative row order from a1b's moduli_Bprime.json), members = raw
    branches with the same multiset of exact gradients, aligned position-wise; Hpos = entrywise max of the
    Hessian box bounds over the members (valid for every member branch); Kpos = max K_r."""
    HB = json.load(open(hess_path))
    MOD = json.load(open(MODULI_PATH))
    classes = []
    covered = []
    for br in MOD["branches"]:
        rep = br["rows"]
        key = sorted(sig(s) for s in rep)
        mem = [bi for bi, rows in enumerate(RAW) if sorted(sig(s) for s in rows) == key]
        al = [align(rep, RAW[bi]) for bi in mem]
        Hpos, Kpos = [], []
        for p in range(len(rep)):
            ent = {}
            for a in al:
                for va, vb, bd in HB["rows"][a[p]]["entries"]:
                    ia, ib = VNAME[va], VNAME[vb]
                    key2 = (min(ia, ib), max(ia, ib))
                    b = Fraction(bd)
                    if key2 not in ent or b > ent[key2]:
                        ent[key2] = b
            Hpos.append(ent)
            Kpos.append(max(Fraction(HB["rows"][a[p]]["K"]) for a in al))
        classes.append(dict(rep=rep, members=mem, aligned=al, Hpos=Hpos, Kpos=Kpos,
                            modK=br["K"] if need_moduli else None, modC=br["C"] if need_moduli else None))
        covered += mem
    assert sorted(covered) == list(range(len(RAW))) == list(range(128)), "class cover"
    return HB, classes
