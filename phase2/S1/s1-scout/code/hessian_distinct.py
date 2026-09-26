"""Count branches of chart B' that are distinct at FIRST order (gradients) vs at SECOND order
(gradients + exact Hessians at E1).  Adapted from a1-exact-cones/hessian_distinct.py (A1); new row type
'shelfmid' (midpoint M_6 of edge 3 of square 6, a body-fixed point of square 6).  Writes hessian_distinct_Bprime.json."""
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
    elif t in ("shelf", "shelfmid"):
        i = spec[1]
        r = sub(row_point(spec), center(i))
        put((i, "t"), (i, "t"), -r[1])         # d2/dth2 of y(a_i + R(th) r0) = -(R r0)_y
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


if __name__ == "__main__":
    res = {}
    for name in ("Bp",):
        ch = chart_def(name)
        s1, s2 = set(), set()
        nraw = 0
        for sel, rows in selections(ch):
            nraw += 1
            s1.add(sig1(rows)); s2.add(sig2(rows))
        coll = []
        for (p, opts) in ch["multi"]:
            g1 = {tuple(sorted(str(sorted((kk, str(v.p)) for kk, v in row_grad(r)[0].items())) for r in o)) for o in opts}
            g2 = {tuple(sorted(str((sorted((kk, str(v.p)) for kk, v in row_grad(r)[0].items()),
                                    sorted((kk, str(v.p)) for kk, v in row_hess(r).items()))) for r in o)) for o in opts}
            coll.append((list(p), len(opts), len(g1), len(g2)))
        res[name] = dict(raw=nraw, first_order_distinct=len(s1), second_order_distinct=len(s2),
                         per_pair_lines_firstdistinct_seconddistinct=coll)
        print(name, res[name])
    hm = row_hess(("shelfmid", 6))
    res["shelfmid_hessian"] = {"%d:%s|%d:%s" % (a[0], a[1], b[0], b[1]): v.to_json() for (a, b), v in hm.items()}
    print("Hessian of shelfmid:6 at E1:", res["shelfmid_hessian"])
    json.dump(res, open("hessian_distinct_Bprime.json", "w"), indent=1)
    ok = res["Bp"]["raw"] == 128 and res["Bp"]["first_order_distinct"] == 32 and res["Bp"]["second_order_distinct"] == 128
    raise SystemExit(0 if ok else 2)
