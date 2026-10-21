"""xc_jx_verify.py -- xaudit-closure-writeup: an independent (fourth) replay of the Route I (A-JX)
Farkas certificates, written from this auditor's own derivation of the rows.

Imports NOTHING from the producer (jx_*.py) or from the Route I adversary (ax_*.py).  It reads the
certificate files (*.jsonl.gz) as data only.  Exact arithmetic: fractions.Fraction throughout.

Own derivation (summary; full text in the audit report):
  square j: centre z_j=(x_j,y_j), signed tilt theta_j = sig_j * t_j, m_j = tan(t_j/2) in [0, MMAX],
    c=(1-m^2)/(1+m^2), a=2m/(1+m^2), S=sig*a, u=(c,S), v=(-S,c); Q = {p: |u.(p-z)|<=1/2, |v.(p-z)|<=1/2};
    w=c+a (projection length), K=a*c=(w^2-1)/2, f=w-gam(w^2-1) (length of {chord > gam}).
  enclosures on [m0,m1]: c decreasing, a increasing (m<=1); w' has the sign of 1-2m-m^2, so w is
    monotone on each side of sqrt2-1; if the box straddles sqrt2-1, w_hi := SQ2U (a Pell upper bound);
    K increasing in w>=1; f decreasing in w>=1>1/(2 gam).
  class geometry (component ends; X-mode needs STRUCT W1-W5, R-mode only R): see geometry().
  rows (each implied by every packing of the class with tilts in the box):
    cont  container;  fat  fat interval inside the component;  side disjunction np | (pe & pw_lo & pw_hi)(m=0..4);
    psum  p_0 K_1 + p_1 K_0 <= gam K_0 K_1 at a shared non-wall end;  sat  8 separating-axis options.
  leaf check: y>=0 and  sum_v min_{A_v in sum_i y_i C_iv, dz_v in Z_v - zc_v} A_v dz_v  >  sum_i y_i rho_i^hi.
  coverage: per sign pair the leaf boxes (and, for classes symmetric under Q0<->Q1, their mirror images)
    must cover [0,MMAX]^2; checked by merging exact integer intervals row by row on the finest dyadic grid.

Usage: /opt/homebrew/bin/python3 xc_jx_verify.py CERTDIR --mode X|R [--scale p/q] [--sc1] [--procs N]
          [--classes C0:0,SW:1,...] [--out FILE.json]
Expected final line: XC-JX-VERIFY PASS  (with totals).
"""
import sys, os, json, gzip, time
from fractions import Fraction as Fr
from multiprocessing import Pool

V = Fr(11689, 2500)
GAM = V - 4
MMAX = Fr(41422, 100000)
SQ2U = Fr(3880899, 2744210)          # Pell convergent, p^2 - 2 q^2 = +1 > 0, so SQ2U > sqrt2
assert SQ2U.numerator ** 2 - 2 * SQ2U.denominator ** 2 == 1
assert (1 + MMAX) ** 2 > 2           # MMAX > sqrt2 - 1: the m-range covers every tilt in [0, pi/4]
TYPES = ["C0", "C1c", "C2c", "C3", "C1i", "C2i", "C1f", "C2f", "SW"]


# ------------------------------------------------------------------ interval helpers (lo, hi)
def I(a, b=None):
    return (a, a) if b is None else (a, b)


def iadd(*xs):
    return (sum(x[0] for x in xs), sum(x[1] for x in xs))


def ineg(x):
    return (-x[1], -x[0])


def isub(x, y):
    return (x[0] - y[1], x[1] - y[0])


def imul(x, y):
    p = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(p), max(p))


def isc(k, x):
    return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])


def iabs_lo(x):
    if x[0] >= 0:
        return x[0]
    if x[1] <= 0:
        return -x[1]
    return Fr(0)


# ------------------------------------------------------------------ tilt enclosure (own)
def cm(m):
    return (1 - m * m) / (1 + m * m)


def am(m):
    return 2 * m / (1 + m * m)


def wm(m):
    return cm(m) + am(m)


def tilt(sig, m0, m1):
    assert sig in (1, -1) and 0 <= m0 <= m1 <= MMAX
    rising = lambda m: m * m + 2 * m <= 1          # w'(m) >= 0
    if rising(m1):
        wl, wh = wm(m0), wm(m1)
    elif m0 * m0 + 2 * m0 >= 1:
        wl, wh = wm(m1), wm(m0)
    else:
        wl, wh = min(wm(m0), wm(m1)), SQ2U
    assert 1 <= wl <= wh
    f = lambda w: w - GAM * (w * w - 1)
    c = (cm(m1), cm(m0))
    a = (am(m0), am(m1))
    S = a if sig == 1 else ineg(a)
    return {"sig": sig, "c": c, "a": a, "S": S, "w": (wl, wh), "K": ((wl * wl - 1) / 2, (wh * wh - 1) / 2),
            "f": (f(wh), f(wl))}


# ------------------------------------------------------------------ class geometry (own derivation)
def geometry(ct, r, s, mode):
    """Component ends of the column (x) and row (y) components that contain the fat intervals.
    X-mode (STRUCT W1-W5): iota=(1-s)/2, delta0=1-d/64-s; R-mode: iota=delta0=0.
    Returns per square j a dict side -> ('W',) | ('F', value) | ('B', offset) meaning offset + b."""
    d = V - 4 * s
    io = (1 - s) / 2 if mode == "X" else Fr(0)
    de = (1 - d / 64 - s) if mode == "X" else Fr(0)
    EL = lambda k: k * s + io + (k - 1) * de
    ER = lambda k: (k + 1) * s + d - io - (2 - k) * de
    def const(k):
        return (("W",) if k == 0 else ("F", EL(k)), ("W",) if k == 3 else ("F", ER(k)))
    if ct == "SW":
        cols = [(("F", EL(1)), ("B", s)), (("B", 2 * s), ("F", ER(2)))]
    else:
        k = int(ct[1])
        kind = ct[2:] if len(ct) > 2 else "c"
        if kind == "c":
            col = const(k)
        elif kind == "i":
            assert k in (1, 2)
            col = (("F", EL(k)), ("B", k * s))
        elif kind == "f":
            assert k in (1, 2)
            col = (("B", k * s), ("F", ER(k)))
        else:
            raise ValueError(ct)
        cols = [col, col]
    row = const(r)
    return [{"L": cols[j][0], "R": cols[j][1], "B": row[0], "T": row[1]} for j in (0, 1)], d


AX = {"L": 0, "R": 0, "B": 1, "T": 1}
EOUT = {"L": -1, "R": 1, "B": -1, "T": 1}
SATO = ["u0+", "u0-", "v0+", "v0-", "u1+", "u1-", "v1+", "v1-"]


def ext_normals(T, S):
    """Outward unit normals (lo, hi) of the two edges meeting at the extreme vertex on side S.
    L/R: lo bounds the vertical chord from below, hi from above.  B/T: lo = left edge, hi = right edge.
    Derived from u=(c,S), v=(-S,c) with S = sig*a:
      sig=+1: leftmost vertex z+(-u+v)/2, edges -u (lower), v (upper); rightmost z+(u-v)/2: -v (lower), u (upper);
              bottom z+(-u-v)/2: -u (left), -v (right); top z+(u+v)/2: v (left), u (right).
      sig=-1: leftmost z+(-u-v)/2: -v (lower), -u (upper); rightmost z+(u+v)/2: u (lower), v (upper);
              bottom z+(u-v)/2: -v (left), u (right); top z+(-u+v)/2: -u (left), v (right)."""
    c, Sn = T["c"], T["S"]
    u = (c, Sn)
    v = (ineg(Sn), c)
    nu = (ineg(u[0]), ineg(u[1]))
    nv = (ineg(v[0]), ineg(v[1]))
    if T["sig"] == 1:
        tab = {"L": (nu, v), "R": (nv, u), "B": (nu, nv), "T": (v, u)}
    else:
        tab = {"L": (nv, nu), "R": (u, v), "B": (nv, u), "T": (nu, v)}
    return tab[S]


class LeafSystem:
    def __init__(self, ct, r, s, mode, Ts):
        self.sides, self.d = geometry(ct, r, s, mode)
        self.s = s
        self.T = Ts
        self.hasb = any(self.sides[j][S][0] == "B" for j in (0, 1) for S in "LRBT")
        self.nv = 5 if self.hasb else 4
        Z = []
        for j in (0, 1):
            h = Ts[j]["f"][0] / 2
            for lo, hi in (("L", "R"), ("B", "T")):
                Z.append((self.end_extreme(self.sides[j][lo], "min") + h, self.end_extreme(self.sides[j][hi], "max") - h))
        if self.hasb:
            Z.append((self.d, s))
        self.Z = Z
        self.empty = any(a > b for a, b in Z)
        self.zc = [(a + b) / 2 for a, b in Z]
        self.dZ = [(a - c, b - c) for (a, b), c in zip(Z, self.zc)]
        self.symmetric = self.sides[0] == self.sides[1]
        self.cache = {}

    def end_extreme(self, sd, which):
        if sd[0] == "W":
            return Fr(0) if which == "min" else V
        if sd[0] == "F":
            return sd[1]
        return sd[1] + (self.d if which == "min" else self.s)

    def end_centred(self, j, S):
        """(value at dz_b = 0, has b)"""
        sd = self.sides[j][S]
        if sd[0] == "F":
            return sd[1], False
        return sd[1] + self.zc[4], True

    def disjunctions(self):
        D = {"sat": [["sat:" + o] for o in SATO]}
        for j in (0, 1):
            for S in "LRBT":
                if self.sides[j][S][0] != "W":
                    opts = [["np:%d:%s" % (j, S)]]
                    for m in range(5):
                        opts.append(["pe:%d:%s:%d" % (j, S, m), "pw:%d:%s:%d:lo" % (j, S, m),
                                     "pw:%d:%s:%d:hi" % (j, S, m)])
                    D["side:%d:%s" % (j, S)] = opts
        return D

    def always(self):
        A = set()
        for j in (0, 1):
            for S in "LRBT":
                A.add("cont:%d:%s" % (j, S))
                if self.sides[j][S][0] != "W":
                    A.add("fat:%d:%s" % (j, S))
        for S in "LRBT":
            if self.sides[0][S][0] != "W" and self.sides[0][S] == self.sides[1][S]:
                A.add("psum:" + S)
        return A

    def row(self, name):
        r = self.cache.get(name)
        if r is None:
            r = self._row(name)
            self.cache[name] = r
        return r

    def _row(self, name):
        """Row as (coefficient intervals over dz, rhs interval): sum_v C_v dz_v <= rho."""
        P = name.split(":")
        kind = P[0]
        C = [I(Fr(0)) for _ in range(self.nv)]
        if kind == "sat":
            lab = P[1]
            j, sg = int(lab[1]), (1 if lab[2] == "+" else -1)
            o = 1 - j
            Tj, To = self.T[j], self.T[o]
            n = (Tj["c"], Tj["S"]) if lab[0] == "u" else (ineg(Tj["S"]), Tj["c"])
            # sg * n.(z_1 - z_0) >= 1/2 + H,   H = (|cos phi| + |sin phi|)/2 >= 1/2,  phi = theta_o - theta_j
            cphi = iadd(imul(Tj["c"], To["c"]), imul(Tj["S"], To["S"]))
            sphi = isub(imul(To["S"], Tj["c"]), imul(To["c"], Tj["S"]))
            Hlo = max(Fr(1, 2), (iabs_lo(cphi) + iabs_lo(sphi)) / 2)
            # -> sg n.dz_0 - sg n.dz_1 <= sg n.(zc_1 - zc_0) - 1/2 - H
            C[0], C[1] = isc(sg, n[0]), isc(sg, n[1])
            C[2], C[3] = isc(-sg, n[0]), isc(-sg, n[1])
            dzc = (self.zc[2] - self.zc[0], self.zc[3] - self.zc[1])
            rho = isc(sg, iadd(isc(dzc[0], n[0]), isc(dzc[1], n[1])))
            return C, (rho[0] - Fr(1, 2) - Hlo, rho[1] - Fr(1, 2) - Hlo)
        if kind == "psum":
            S = P[1]
            e = EOUT[S]
            assert self.sides[0][S] == self.sides[1][S] and self.sides[0][S][0] != "W"
            X0, hb = self.end_centred(0, S)
            K0, K1 = self.T[0]["K"], self.T[1]["K"]
            Ks = (K0, K1)
            # p_j = e (z_j - X) + w_j/2 ;  p_0 K_1 + p_1 K_0 <= gam K_0 K_1
            rho = isc(GAM, imul(K0, K1))
            for j in (0, 1):
                vi = 2 * j + AX[S]
                Ko = Ks[1 - j]
                C[vi] = iadd(C[vi], isc(e, Ko))
                if hb:
                    C[4] = iadd(C[4], isc(-e, Ko))
                pc = iadd(I(e * (self.zc[vi] - X0)), isc(Fr(1, 2), self.T[j]["w"]))
                rho = isub(rho, imul(Ko, pc))
            return C, rho
        j, S = int(P[1]), P[2]
        e = EOUT[S]
        vi = 2 * j + AX[S]
        T = self.T[j]
        if kind == "cont":
            wall = Fr(0) if e < 0 else V
            # e z + w/2 <= e wall
            C[vi] = I(Fr(e))
            return C, isub(I(e * (wall - self.zc[vi])), isc(Fr(1, 2), T["w"]))
        X0, hb = self.end_centred(j, S)
        base = e * (X0 - self.zc[vi])
        if kind in ("fat", "np"):
            # e z + half <= e X   (half = f/2 for fat, w/2 for np)
            C[vi] = I(Fr(e))
            if hb:
                C[4] = I(Fr(-e))
            half = T["f"] if kind == "fat" else T["w"]
            return C, isub(I(base), isc(Fr(1, 2), half))
        if kind == "pe":
            # e z + w/2 >= e X
            C[vi] = I(Fr(-e))
            if hb:
                C[4] = I(Fr(e))
            return C, isub(isc(Fr(1, 2), T["w"]), I(base))
        if kind == "pw":
            m, tag = int(P[3]), P[4]
            nlo, nhi = ext_normals(T, S)
            n = nlo if tag == "lo" else nhi
            mv = Fr(m) + (GAM if tag == "hi" else 0)
            ax = AX[S]
            # n.(Pt - z) >= 1/2,  Pt = (X, mv) for L/R,  (mv, X) for B/T
            nax, noth = n[ax], n[1 - ax]
            C[2 * j], C[2 * j + 1] = n[0], n[1]
            if hb:
                C[4] = ineg(nax)
            rho = iadd(isc(X0 - self.zc[vi], nax), isc(mv - self.zc[2 * j + 1 - ax], noth))
            return C, (rho[0] - Fr(1, 2), rho[1] - Fr(1, 2))
        raise ValueError(name)


def farkas_ok(sy, ymap):
    A = [I(Fr(0)) for _ in range(sy.nv)]
    Rhi = Fr(0)
    tot = Fr(0)
    for nm, val in ymap.items():
        y = Fr(val)
        if y < 0:
            return False, "negative multiplier"
        if y == 0:
            continue
        Cv, rho = sy.row(nm)
        A = [(A[i][0] + y * Cv[i][0], A[i][1] + y * Cv[i][1]) for i in range(sy.nv)]
        Rhi += y * rho[1]
        tot += y
    lo = Fr(0)
    for (al, ah), (dl, dh) in zip(A, sy.dZ):
        lo += min(al * dl, al * dh, ah * dl, ah * dh)
    return (tot > 0 and lo - Rhi > 0), (lo - Rhi) / tot if tot > 0 else None


def check_tree(sy, node, active, used, D, acc):
    if "y" in node:
        for nm in node["y"]:
            if nm not in active:
                raise AssertionError("inactive row " + nm)
        ok, slack = farkas_ok(sy, node["y"])
        if not ok:
            raise AssertionError("Farkas leaf rejected")
        acc["leaves"] += 1
        if acc["min"] is None or slack < acc["min"]:
            acc["min"] = slack
        return
    dn = node["split"]
    if dn not in D or dn in used:
        raise AssertionError("bad split " + str(dn))
    opts = D[dn]
    if len(node["ch"]) != len(opts):
        raise AssertionError("wrong child count at " + dn)
    for rows, ch in zip(opts, node["ch"]):
        check_tree(sy, ch, active | set(rows), used | {dn}, D, acc)


def cover(boxes, symmetric):
    """boxes: (s1, a1, b1, s2, a2, b2).  Exact dyadic grid; merge integer intervals per fine row."""
    depth = 0
    for b in boxes:
        for lo, hi in ((b[1], b[2]), (b[4], b[5])):
            q = (hi - lo) / MMAX
            if q <= 0 or q.numerator != 1 or q.denominator & (q.denominator - 1):
                raise AssertionError("non-dyadic leaf")
            depth = max(depth, q.denominator.bit_length() - 1)
    N = 1 << depth
    unit = MMAX / N
    rows = {}
    for b in boxes:
        imgs = [b, (b[3], b[4], b[5], b[0], b[1], b[2])] if symmetric else [b]
        for s1, a1, b1, s2, a2, b2 in imgs:
            q = [a1 / unit, b1 / unit, a2 / unit, b2 / unit]
            if any(x.denominator != 1 for x in q):
                raise AssertionError("leaf off grid")
            i0, i1, j0, j1 = (int(x) for x in q)
            for i in range(i0, i1):
                rows.setdefault((s1, s2, i), []).append((j0, j1))
    for s1 in (1, -1):
        for s2 in (1, -1):
            for i in range(N):
                iv = sorted(rows.get((s1, s2, i), []))
                reach = 0
                for a, b in iv:
                    if a > reach:
                        raise AssertionError("coverage hole %s row %d at %d" % ((s1, s2), i, reach))
                    reach = max(reach, b)
                if reach < N:
                    raise AssertionError("coverage hole %s row %d at %d" % ((s1, s2), i, reach))
    return {"depth": depth, "N": N, "boxes": len(boxes)}


def run_class(args):
    path, ct, r, s, mode, sc1 = args
    t0 = time.time()
    acc = {"leaves": 0, "min": None}
    cnt = {"inf": 0, "empty": 0, "sc1": 0}
    boxes = []
    err = None
    symmetric = LeafSystem(ct, r, s, mode, [tilt(1, Fr(0), Fr(0))] * 2).symmetric
    try:
        with gzip.open(path, "rt") as fh:
            for line in fh:
                rec = json.loads(line)
                s1, s2 = rec["s1"], rec["s2"]
                a1, b1, a2, b2 = (Fr(rec[k]) for k in ("a1", "b1", "a2", "b2"))
                boxes.append((s1, a1, b1, s2, a2, b2))
                Ts = [tilt(s1, a1, b1), tilt(s2, a2, b2)]
                D = s + (V - 4 * s)
                if rec["st"] == "open":
                    if sc1 and Ts[0]["f"][0] + Ts[1]["f"][0] > D:
                        cnt["sc1"] += 1
                        continue
                    raise AssertionError("open leaf not covered")
                if rec["st"] != "inf":
                    raise AssertionError("status " + str(rec["st"]))
                sy = LeafSystem(ct, r, s, mode, Ts)
                if sy.empty:
                    cnt["empty"] += 1
                    continue
                cnt["inf"] += 1
                Dj = sy.disjunctions()
                check_tree(sy, rec["cert"], sy.always(), frozenset(), Dj, acc)
        cov = cover(boxes, symmetric)
    except AssertionError as ex:
        err = str(ex)
        cov = None
    return {"class": "%s:%d" % (ct, r), "counts": cnt, "farkas_leaves": acc["leaves"],
            "min_slack": None if acc["min"] is None else float(acc["min"]), "coverage": cov,
            "error": err, "symmetric": symmetric, "secs": round(time.time() - t0, 1)}


def main():
    a = sys.argv[1:]
    cdir = a[0]
    opt = lambda k, dflt: a[a.index(k) + 1] if k in a else dflt
    mode = opt("--mode", "X")
    s = Fr(opt("--scale", "3937/4000"))
    sc1 = "--sc1" in a
    procs = int(opt("--procs", "3"))
    out = opt("--out", None)
    want = opt("--classes", None)
    suffix = "_R" if mode == "R" else ""
    jobs = []
    for ct in TYPES:
        for r in range(4):
            if want and "%s:%d" % (ct, r) not in want.split(","):
                continue
            p = os.path.join(cdir, "%s_r%d%s.jsonl.gz" % (ct, r, suffix))
            jobs.append((p, ct, r, s, mode, sc1))
    if not want:
        assert len(jobs) == 36
    jobs.sort(key=lambda j: -os.path.getsize(j[0]))
    res = []
    with Pool(procs) as pool:
        for rr in pool.imap_unordered(run_class, jobs):
            res.append(rr)
            print("%-7s inf=%6d empty=%4d sc1=%4d farkas=%8d min_slack=%s cov=%s %s secs=%s" % (
                rr["class"], rr["counts"]["inf"], rr["counts"]["empty"], rr["counts"]["sc1"], rr["farkas_leaves"],
                rr["min_slack"], rr["coverage"]["depth"] if rr["coverage"] else None,
                "OK" if rr["error"] is None else "FAIL:" + rr["error"], rr["secs"]), flush=True)
    tot = {"inf": 0, "empty": 0, "sc1": 0, "farkas_leaves": 0}
    for rr in res:
        for k in ("inf", "empty", "sc1"):
            tot[k] += rr["counts"][k]
        tot["farkas_leaves"] += rr["farkas_leaves"]
    ok = all(rr["error"] is None for rr in res)
    if out:
        with open(out, "w") as fh:
            json.dump({"certdir": cdir, "mode": mode, "scale": str(s), "sc1": sc1, "totals": tot, "pass": ok,
                       "classes": sorted(res, key=lambda z: z["class"])}, fh, indent=1)
    print("TOTALS", tot)
    print("XC-JX-VERIFY PASS" if ok else "XC-JX-VERIFY FAIL")


if __name__ == "__main__":
    main()
