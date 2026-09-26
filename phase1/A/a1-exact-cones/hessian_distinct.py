"""Count branches of charts A/B that are distinct at FIRST order (gradients) vs at SECOND order
(gradients + exact Hessians at E1).  Explains the '64 derivative-distinct' of arch-computer-assisted."""
import json
from kfield import *
from chart import *


def row_hess(spec):
    """exact Hessian at E1 (dict {(var1,var2): K}, var = (i,'x'|'y'|'t'), symmetric, upper keys sorted)"""
    H = {}
    def put(a, b, v):
        if v.is_zero():
            return
        k = tuple(sorted([a, b]))
        H[k] = H[k] + v if k in H else v
    t = spec[0]
    if t == "wall":
        _, i, k, w = spec
        r = sub(vert(i, k), center(i))
        # d2 P/dth2 = -r
        put((i, "t"), (i, "t"), {"x>=0": -r[0], "y>=0": -r[1], "x<=L": r[0], "y<=L": r[1]}[w])
    elif t in ("pair", "strut"):
        _, o, m, q, k = spec
        n = nrm(o, m); Jn = Jr(n); P = vert(q, k)
        rq = sub(P, center(q)); ro = sub(P, center(o))
        put((o, "t"), (o, "t"), -dot(n, ro))
        put((q, "t"), (q, "t"), -dot(n, rq))
        put((o, "t"), (q, "t"), dot(Jn, Jr(rq)))
        put((o, "t"), (q, "x"), Jn[0]); put((o, "t"), (q, "y"), Jn[1])
        put((o, "t"), (o, "x"), -Jn[0]); put((o, "t"), (o, "y"), -Jn[1])
    elif t == "shelf":
        _, i, k = spec
        r = sub(vert(i, k), center(i))
        put((i, "t"), (i, "t"), -r[1])
    return {kk: v for kk, v in H.items() if not v.is_zero()}


def sig1(rows):
    out = []
    for r in rows:
        g, dL = row_grad(r)
        out.append((dL,) + tuple(sorted((kk, str(v.p)) for kk, v in g.items())))
    return tuple(sorted(out))


def sig2(rows):
    out = []
    for r in rows:
        g, dL = row_grad(r)
        h = row_hess(r)
        out.append(((dL,) + tuple(sorted((kk, str(v.p)) for kk, v in g.items())),
                    tuple(sorted((kk, str(v.p)) for kk, v in h.items()))))
    return tuple(sorted(out))


res = {}
for name in ("B", "A"):
    ch = chart_def(name)
    s1, s2 = set(), set()
    nraw = 0
    for sel, rows in selections(ch):
        nraw += 1
        s1.add(sig1(rows)); s2.add(sig2(rows))
    # which multi-line pairs collapse at first order / second order
    coll = []
    for (p, opts) in ch["multi"]:
        g1 = {tuple(sorted(str(sorted((kk, str(v.p)) for kk, v in row_grad(r)[0].items())) for r in o)) for o in opts}
        g2 = {tuple(sorted(str((sorted((kk, str(v.p)) for kk, v in row_grad(r)[0].items()),
                                sorted((kk, str(v.p)) for kk, v in row_hess(r).items()))) for r in o)) for o in opts}
        coll.append((list(p), len(opts), len(g1), len(g2)))
    res[name] = dict(raw=nraw, first_order_distinct=len(s1), second_order_distinct=len(s2),
                     per_pair_lines_firstdistinct_seconddistinct=coll)
    print(name, res[name])
json.dump(res, open("hessian_distinct.json", "w"), indent=1)
