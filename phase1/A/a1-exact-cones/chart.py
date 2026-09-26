"""(3) Reduced charts A and B around E1: exact row definitions (constraint functions g >= 0, g(E1) = 0)
and their exact gradients in K.  See CHART.md for the formulas.

Row specs (tuples):
  ("wall", i, k, w)          w in {x>=0, y>=0, x<=L, y<=L}: coordinate of P_{i,k} vs the wall, side L = U FIXED
  ("pair", o, m, q, k)       n_{o,m}.(P_{q,k} - a_o) - 1/2     (separating line = edge m of square o)
  ("strut", o, m, q, k)      n_{o,m}.(P_{q,k} - a_o) - 3/2     (S4 = (8,3,16,1), S13 = (3,3,12,1))
  ("shelf", 6, k)            y(P_{6,k}) - 1, k in {2,3}        (lower vertices of square 6 on the shelf y = 1)
Variables: (x_i, y_i, th_i) for i in the chart's squares; th_i is the signed rotation angle relative
to E1's angle of square i (local coordinate, no folding).
"""
import itertools, json
from kfield import *

INV = json.load(open(__file__.replace("chart.py", "inventory.json")))
STRUTS = [("strut", 8, 3, 16, 1), ("strut", 3, 3, 12, 1)]
SHELF = [("shelf", 6, 2), ("shelf", 6, 3)]


def chart_def(name):
    if name == "B":
        sq = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
        extra = STRUTS + SHELF
    elif name == "A":
        sq = [0, 1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
        extra = list(STRUTS)
    elif name == "B-noS4":        # negative control: strut S4 dropped
        sq = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
        extra = [STRUTS[1]] + SHELF
    elif name == "B-noS13":       # negative control: strut S13 dropped
        sq = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
        extra = [STRUTS[0]] + SHELF
    elif name == "B-noshelf":     # negative control: shelf rows dropped (square 2 removed without replacement)
        sq = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
        extra = list(STRUTS)
    elif name == "FULL":         # all 17 squares, no reduction (reconciliation with the float literature)
        sq = list(range(17))
        extra = []
    else:
        raise ValueError(name)
    S = set(sq)
    walls = [("wall", i, k, w) for (i, k, w) in INV["wall_zeros"] if i in S]
    fixed = walls + extra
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


def row_value(spec):
    t = spec[0]
    if t == "wall":
        return wall_val(spec[1], spec[2], spec[3])
    if t == "pair":
        return line_val(spec[1], spec[2], spec[3], spec[4], half)
    if t == "strut":
        return line_val(spec[1], spec[2], spec[3], spec[4], h3)
    if t == "shelf":
        return vert(spec[1], spec[2])[1] - 1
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
    elif t == "shelf":
        _, i, k = spec
        P = vert(i, k); r = sub(P, center(i))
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
