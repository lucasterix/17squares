"""xv_lp.py -- auditor's exact search for a POINT of a strengthened relaxation at point tilts (used to
test the producer's float-only sub-claim 'Lemma W+ alone does not kill the pm/mp witness tilts').

Exact dense simplex (Fractions, Bland's rule) for   max t  s.t.  row_i(z) + t <= b_i (chosen options),
z in the variable box.  Options are chosen by an alternating search started from a const-0 witness:
solve the LP for the current options, then switch every disjunction to its best option at the LP
point; stop when t >= 0 (exact feasible point found) or when the choice repeats.
A point with t >= 0 is re-checked by xv_verify rows (every disjunction has an option with all rows
>= 0, box, ch rows).  Only a found point is evidence; a failed search proves nothing.
Usage: python3 xv_lp.py WITNESS.json STRONG(e.g. wl) [maxiter]"""
import json
import sys
from fractions import Fraction as F

import xv_geom as G
import xv_verify as XV


def simplex_max(A, b, ncols):
    """max x_last s.t. A x <= b, x >= 0, with b >= 0 (origin feasible). Bland's rule. Returns x or None
    if unbounded."""
    m = len(A)
    n = ncols
    T = [list(A[i]) + [F(1) if j == i else F(0) for j in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    obj = [F(0)] * (n + m + 1)
    obj[n - 1] = F(-1)                                   # minimise -x_last
    while True:
        enter = None
        for j in range(n + m):
            if obj[j] < 0:
                enter = j
                break
        if enter is None:
            break
        best, leave = None, None
        for i in range(m):
            if T[i][enter] > 0:
                r = T[i][-1] / T[i][enter]
                if best is None or r < best or (r == best and basis[i] < basis[leave]):
                    best, leave = r, i
        if leave is None:
            return None
        pv = T[leave][enter]
        T[leave] = [v / pv for v in T[leave]]
        for i in range(m):
            if i != leave and T[i][enter] != 0:
                f = T[i][enter]
                T[i] = [a - f * c for a, c in zip(T[i], T[leave])]
        f = obj[enter]
        obj = [a - f * c for a, c in zip(obj, T[leave])]
        basis[leave] = enter
    x = [F(0)] * (n + m)
    for i, bi in enumerate(basis):
        x[bi] = T[i][-1]
    return x[:n]


def rows_abs(pr, nd, names):
    """absolute rows (C, b) with exact (point) coefficients."""
    out = []
    for nm in names:
        C, b, _cr = pr.row(nm, nd)
        assert b[0] == b[1] and all(c[0] == c[1] for c in C.values())
        out.append(({j: c[0] for j, c in C.items()}, b[0]))
    return out


def solve(pr, nd, names):
    rows = rows_abs(pr, nd, names)
    n = pr.nvar
    lo, hi = nd.lo, nd.hi
    # z = lo + x ; rows: C.x + t <= b - C.lo ; bounds x_j <= hi_j - lo_j ; t = t0 + y, y >= 0
    rhs = [b - sum(c * lo[j] for j, c in C.items()) for C, b in rows]
    t0 = min([F(0)] + rhs) - 1
    A, bb = [], []
    for (C, b), r in zip(rows, rhs):
        a = [F(0)] * (n + 1)
        for j, c in C.items():
            a[j] = c
        a[n] = F(1)
        A.append(a)
        bb.append(r - t0)
    for j in range(n):
        a = [F(0)] * (n + 1)
        a[j] = F(1)
        A.append(a)
        bb.append(hi[j] - lo[j])
    x = simplex_max(A, bb, n + 1)
    assert x is not None
    z = [lo[j] + x[j] for j in range(n)]
    return z, t0 + x[n]


def disjunctions(pr):
    out = []
    for i in range(pr.N):
        (xL, xR), (yL, yR) = pr.comp[i]
        for side, E in (("L", xL), ("R", xR), ("B", yL), ("T", yR)):
            if 0 < E < G.V:
                out.append("pk:%d:%s" % (i, side))
        for k in pr.keys:
            out.append("tc:%d:%s" % (i, k))
    for i in range(pr.N):
        for j in range(i + 1, pr.N):
            out.append("tt:%d:%d" % (i, j))
    if "aa" in pr.strong:
        for ia, a in enumerate(pr.keys):
            for b in pr.keys[ia + 1:]:
                out.append("aa:%s:%s" % (a, b))
    return out


def slack(pr, nd, name, z):
    C, b, _ = pr.row(name, nd)
    return b[1] - sum(c[1] * z[j] for j, c in C.items())


def main(wpath, strong, maxiter):
    w = json.load(open(wpath))
    box = [(F(m), F(m)) for m in w["m"]]
    pr = XV.Problem(XV.HOLES20, w["cells"], w["signs"], box, strong)
    nd = pr.root()
    Z = [F(v) for v in w["centres_abs"]]
    dis = disjunctions(pr)
    choice = {}
    for dn in dis:
        opts = pr.options(dn)
        choice[dn] = max(opts, key=lambda o: min(slack(pr, nd, r, Z) for r in opts[o]))
    seen = set()
    for it in range(maxiter):
        names = [r for dn in dis for r in pr.options(dn)[choice[dn]]]
        names += [nm for nm in ch_rows(pr, nd)]
        z, t = solve(pr, nd, names)
        print("iter %d: LP optimum t = %.6e" % (it, float(t)))
        if t >= 0:
            ok = check_point(pr, nd, dis, z)
            print("EXACT FEASIBLE POINT of the relaxation (strong=%s) at the witness tilts: %s" % (strong, ok))
            json.dump({"cells": w["cells"], "signs": w["signs"], "m": w["m"], "strong": strong,
                       "z": [str(v) for v in z], "t": str(t), "choice": choice},
                      open("out/lp_point_%s_%s_%s.json" % (w["cells"][0], "".join("p" if s > 0 else "m" for s in w["signs"]),
                                                          "_".join(strong) or "orig"), "w"))
            return
        key = tuple(sorted(choice.items()))
        if key in seen:
            print("choice repeats; search stops (inconclusive)")
            return
        seen.add(key)
        for dn in dis:
            opts = pr.options(dn)
            choice[dn] = max(opts, key=lambda o: min(slack(pr, nd, r, z) for r in opts[o]))
    print("max iterations; inconclusive")


def ch_rows(pr, nd):
    out = []
    for a in pr.keys:
        for b in pr.keys:
            for ax in "xy":
                nm = "ch:%s:%s:%s" % (ax, a, b)
                try:
                    pr.row(nm, nd)
                except AssertionError:
                    continue
                out.append(nm)
    return out


def check_point(pr, nd, dis, z):
    assert all(nd.lo[j] <= z[j] <= nd.hi[j] for j in range(pr.nvar))
    for nm in ch_rows(pr, nd):
        assert slack(pr, nd, nm, z) >= 0
    for dn in dis:
        opts = pr.options(dn)
        assert max(min(slack(pr, nd, r, z) for r in opts[o]) for o in opts) >= 0, dn
    return True


def check_file(path):
    d = json.load(open(path))
    box = [(F(m), F(m)) for m in d["m"]]
    pr = XV.Problem(XV.HOLES20, d["cells"], d["signs"], box, d["strong"])
    nd = pr.root()
    z = [F(v) for v in d["z"]]
    check_point(pr, nd, disjunctions(pr), z)
    # also report the Lemma S1 disjunction aa:12:21 at this point (not part of the wl relaxation)
    pra = XV.Problem(XV.HOLES20, d["cells"], d["signs"], box, ["aa"])
    nda = pra.root()
    opts = pra.options("aa:12:21")
    aa = max(min(slack(pra, nda, r, z) for r in opts[o]) for o in opts)
    print("%s: cells %s signs %s strong %s -- exact point of the relaxation: box, ch rows and all %d "
          "disjunctions hold; aa:12:21 best slack %.5f  XV LP POINT OK" % (
              path, d["cells"], d["signs"], d["strong"], len(disjunctions(pr)), float(aa)))


if __name__ == "__main__" and sys.argv[1] == "--check":
    for pth in sys.argv[2:]:
        check_file(pth)
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv[1], [x for x in sys.argv[2].split(",") if x], int(sys.argv[3]) if len(sys.argv) > 3 else 12)
