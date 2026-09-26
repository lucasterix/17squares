"""Reduced chart B' around E1 (A-M1', a1b-chartBprime): exact row definitions (constraint functions g >= 0,
g(E1) = 0) and their exact gradients in K.  Adapted from a1-exact-cones/chart.py (A1).

CHANGE w.r.t. A1's chart B: the two VERTEX shelf rows shelf:6:2, shelf:6:3 (y(P_{6,2}) - 1 >= 0,
y(P_{6,3}) - 1 >= 0; refuted as implied constraints by A4, Remark 5.3 of local_e1.tex) are replaced by the
single MIDPOINT shelf row (A4 Lemma 5.1)
      shelfmid:6 :  y(M_6) - 1 = y_6 - cos(th_6)/2 - 1 >= 0,     M_6 = a_6 - v_6/2 = (P_{6,2} + P_{6,3})/2.

Row specs (tuples):
  ("wall", i, k, w)          w in {x>=0, y>=0, x<=L, y<=L}: coordinate of P_{i,k} vs the wall, side L = U FIXED
  ("pair", o, m, q, k)       n_{o,m}.(P_{q,k} - a_o) - 1/2     (separating line = edge m of square o)
  ("strut", o, m, q, k)      n_{o,m}.(P_{q,k} - a_o) - 3/2     (S4 = (8,3,16,1), S13 = (3,3,12,1))
  ("shelfmid", 6)            y(M_6) - 1, M_6 = midpoint of edge 3 (bottom edge) of square 6
  ("shelf", 6, k)            y(P_{6,k}) - 1, k in {2,3}        (A1's vertex rows; ONLY in comparison/control charts)
Variables: (x_i, y_i, th_i) for i in the chart's squares; th_i is the signed rotation angle relative
to E1's angle of square i (local coordinate, no folding).
"""
import itertools, json, os
from kfield import *

INV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "inventory.json")))
STRUTS = [("strut", 8, 3, 16, 1), ("strut", 3, 3, 12, 1)]
SHELFMID = [("shelfmid", 6)]
SHELF_VERTEX = [("shelf", 6, 2), ("shelf", 6, 3)]
R13 = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]

CHARTS = {
    # primary
    "Bp": (R13, STRUTS + SHELFMID),
    # negative controls
    "Bp-noS4": (R13, [STRUTS[1]] + SHELFMID),
    "Bp-noS13": (R13, [STRUTS[0]] + SHELFMID),
    "Bp-noshelf": (R13, list(STRUTS)),                       # midpoint shelf row removed
    "Bp-v2only": (R13, STRUTS + [SHELF_VERTEX[0]]),          # only ONE vertex shelf row (lower-left)
    "Bp-v3only": (R13, STRUTS + [SHELF_VERTEX[1]]),          # only ONE vertex shelf row (lower-right)
    # comparison (A1's chart B with the refuted vertex rows)
    "B": (R13, STRUTS + SHELF_VERTEX),
}


def chart_def(name):
    sq, extra = CHARTS[name]
    S = set(sq)
    walls = [("wall", i, k, w) for (i, k, w) in INV["wall_zeros"] if i in S]
    fixed = walls + list(extra)
    multi = []   # list of (pair, [options]); option = list of row specs
    for p in INV["contact_pairs"]:
        i, j = p["pair"]
        if i not in S or j not in S:
            continue
        opts = []
        for tl in p["tight_lines"]:
            opts.append([("pair", tl["owner"], tl["edge"], tl["other"], k) for k in tl["zverts"]])
        if len(opts) == 1:
            fixed += opts[0]
        else:
            multi.append(((i, j), opts))
    var = [(i, c) for i in sq for c in "xyt"]
    return dict(name=name, squares=sq, fixed=fixed, multi=multi, var=var)


def midpoint6():
    """M_6 = (P_{6,2} + P_{6,3})/2 (exact, in K)"""
    P2, P3 = vert(6, 2), vert(6, 3)
    return ((P2[0] + P3[0]) * half, (P2[1] + P3[1]) * half)


def row_point(spec):
    """the moving point of a shelf-type row (vertex or midpoint of square 6)"""
    if spec[0] == "shelf":
        return vert(spec[1], spec[2])
    if spec[0] == "shelfmid":
        assert spec[1] == 6
        return midpoint6()
    raise ValueError(spec)


def row_value(spec):
    t = spec[0]
    if t == "wall":
        return wall_val(spec[1], spec[2], spec[3])
    if t == "pair":
        return line_val(spec[1], spec[2], spec[3], spec[4], half)
    if t == "strut":
        return line_val(spec[1], spec[2], spec[3], spec[4], h3)
    if t in ("shelf", "shelfmid"):
        return row_point(spec)[1] - 1
    raise ValueError(spec)


def row_grad(spec):
    """exact gradient at E1 as dict {(i,'x'|'y'|'t'): K} (side fixed; also returns dL coefficient)"""
    g = {}
    def acc(key, val):
        if val.is_zero():
            return
        g[key] = g[key] + val if key in g else val
    t = spec[0]
    dL = 0
    if t == "wall":
        _, i, k, w = spec
        P = vert(i, k); r = sub(P, center(i)); Jr_ = Jr(r)
        if w == "x>=0":
            acc((i, "x"), ONE); acc((i, "t"), Jr_[0])
        elif w == "y>=0":
            acc((i, "y"), ONE); acc((i, "t"), Jr_[1])
        elif w == "x<=L":
            acc((i, "x"), -ONE); acc((i, "t"), -Jr_[0]); dL = 1
        else:
            acc((i, "y"), -ONE); acc((i, "t"), -Jr_[1]); dL = 1
    elif t in ("pair", "strut"):
        _, o, m, q, k = spec
        n = nrm(o, m); P = vert(q, k)
        acc((q, "x"), n[0]); acc((q, "y"), n[1])
        acc((o, "x"), -n[0]); acc((o, "y"), -n[1])
        acc((q, "t"), dot(n, Jr(sub(P, center(q)))))
        acc((o, "t"), dot(Jr(n), sub(P, center(o))))
    elif t in ("shelf", "shelfmid"):
        i = spec[1]
        P = row_point(spec); r = sub(P, center(i))      # body-fixed point of square i: d/dth r = J r
        acc((i, "y"), ONE); acc((i, "t"), Jr(r)[1])
    g = {kk: v for kk, v in g.items() if not v.is_zero()}
    return g, dL


def selections(ch):
    for sel in itertools.product(*[range(len(o)) for _, o in ch["multi"]]):
        rows = list(ch["fixed"])
        for (p, opts), b in zip(ch["multi"], sel):
            rows += opts[b]
        yield sel, rows


def spec_str(spec):
    return ":".join(str(x) for x in spec)


def parse_spec(s):
    f = s.split(":")
    if f[0] == "wall":
        return ("wall", int(f[1]), int(f[2]), f[3])
    if f[0] in ("pair", "strut"):
        return (f[0], int(f[1]), int(f[2]), int(f[3]), int(f[4]))
    if f[0] == "shelfmid":
        return ("shelfmid", int(f[1]))
    return ("shelf", int(f[1]), int(f[2]))
