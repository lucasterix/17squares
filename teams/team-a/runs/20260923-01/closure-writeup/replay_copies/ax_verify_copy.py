"""ax_verify.py -- auditor's own replay of the A-JX tiling certificates (xaudit-joint-x-decide).

Written by the auditor from the auditor's own derivation of the rows (see the audit notes in the
structured result).  Imports NOTHING from the producer's code (jx_*.py); it only reads the
producer's certificate files (*.jsonl.gz) as data.

What is checked, per leaf record (tilt-box pair):
  (S) status is 'inf', or (R-mode with --sc1) 'open' with f1_lo + f2_lo > D (then covered by SC1);
      any other status is a failure;
  (Z) the variable box Z (fat containment with f >= f_lo, walls 0/V, b in [d,s]); if Z is empty the
      fat rows alone are contradictory (x - f/2 >= X_L >= X_L,min and x + f/2 <= X_R <= X_R,max give
      f <= X_R,max - X_L,min < f_lo): counted as 'empty';
  (T) the case tree: every split names a disjunction that is valid for the class (8-way separating
      axis, or the side disjunction of a NON-WALL side), not yet split on the path, and has exactly
      as many children as options; each leaf uses only always-rows and rows of options chosen on
      its path;
  (F) every leaf: multipliers y >= 0, and with the auditor's own interval rows
      (sum_v coef_v delta_v <= rho, delta = z - centre of Z, coef in interval, rho in interval)
          sum_v min_{A_v in sum_i y_i coef_iv, delta_v in Z_v - c_v} A_v delta_v  >  sum_i y_i rho_i.hi ;
  (C) coverage, by a different method than the producer's quadtree walk: every leaf box is a
      dyadic box of the grid MMAX/2^Dmax; on each sign pair the fine grid cells are marked; for
      classes symmetric under Q1<->Q2 the mirrored leaf is marked too; every fine cell of the full
      domain {+-1} x [0,MMAX] x {+-1} x [0,MMAX] must be marked.

Tilt enclosures (auditor's own): m = tan(t/2), c(m) = (1-m^2)/(1+m^2) decreasing, a(m) = 2m/(1+m^2)
increasing on [0,1]; w(m) = (1+2m-m^2)/(1+m^2) increasing iff m^2+2m <= 1 (exact rational test), so the
exact range of w on [m0,m1] is taken from the endpoints unless the box straddles sqrt2-1, where
w_hi := 665857/470832 > sqrt2 (665857^2 - 2*470832^2 = 1); K = (w^2-1)/2 increasing in w >= 1;
f = w - gamma(w^2-1) decreasing in w for w >= 1/(2 gamma).  Separating-axis half-width
H = W(phi)/2 with phi the relative angle, bounded below by max(1/2, interval value).

Usage: /opt/homebrew/bin/python3 ax_verify.py CERTDIR --mode X|R [--scale p/q] [--sc1] [--classes C0:0,...]
       [--procs N] [--out FILE.json]
Expected: one line per class ending in OK and a final line 'AX-VERIFY PASS'.
"""
import sys, os, json, gzip, time
from fractions import Fraction as F
from multiprocessing import Pool

V = F(11689, 2500)
GAM = V - 4
MMAX = F(41422, 100000)
S2UP = F(665857, 470832)
assert S2UP * S2UP > 2 and MMAX * MMAX + 2 * MMAX > 1


# ------------------------------------------------------------------ intervals (lo, hi) of Fractions
def iv(a, b=None):
    return (a, a if b is None else b)


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def sub(x, y):
    return (x[0] - y[1], x[1] - y[0])


def neg(x):
    return (-x[1], -x[0])


def mul(x, y):
    p = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(p), max(p))


def smul(k, x):
    return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])


def absiv(x):
    if x[0] >= 0:
        return x
    if x[1] <= 0:
        return (-x[1], -x[0])
    return (F(0), max(-x[0], x[1]))


# ------------------------------------------------------------------ tilt enclosure
def enclose(sig, m0, m1):
    assert sig in (1, -1) and 0 <= m0 <= m1 <= MMAX
    c = lambda m: (1 - m * m) / (1 + m * m)
    a = lambda m: 2 * m / (1 + m * m)
    w = lambda m: (1 + 2 * m - m * m) / (1 + m * m)
    inc = lambda m: m * m + 2 * m <= 1
    if inc(m1):
        wl, wh = w(m0), w(m1)
    elif not inc(m0) or m0 * m0 + 2 * m0 == 1:
        wl, wh = w(m1), w(m0)
    else:
        wl, wh = min(w(m0), w(m1)), S2UP
    assert wl >= 1
    fw = lambda x: x - GAM * (x * x - 1)
    T = {"sig": sig, "c": (c(m1), c(m0)), "a": (a(m0), a(m1)), "w": (wl, wh),
         "K": ((wl * wl - 1) / 2, (wh * wh - 1) / 2), "f": (fw(wh), fw(wl))}
    T["S"] = T["a"] if sig > 0 else neg(T["a"])          # signed sine
    return T


# ------------------------------------------------------------------ class geometry (auditor's derivation)
def geometry(ct, r, s, mode):
    d = V - 4 * s
    io = (1 - s) / 2 if mode == "X" else F(0)
    de = (1 - d / 64 - s) if mode == "X" else F(0)
    EL = lambda k: k * s + io + (k - 1) * de            # left end of a column/row-k component, k >= 1
    ER = lambda k: (k + 1) * s + d - io - (2 - k) * de  # right end, k <= 2
    W = ("wall",)
    fx = lambda v: ("fixed", v)
    vb = lambda off: ("var", off)                       # boundary = off + b
    def const(k):
        return (W if k == 0 else fx(EL(k)), W if k == 3 else fx(ER(k)))
    if ct == "SW":
        cols = [(fx(EL(1)), vb(s)), (vb(2 * s), fx(ER(2)))]
    else:
        k = int(ct[1])
        kind = ct[2:] or "c"
        if ct in ("C0", "C3") or kind == "c":
            col = const(k)
        elif kind == "i":
            col = (fx(EL(k)), vb(k * s))
        elif kind == "f":
            col = (vb(k * s), fx(ER(k)))
        else:
            raise ValueError(ct)
        cols = [col, col]
    rows = const(r)
    return [{"L": cols[j][0], "R": cols[j][1], "B": rows[0], "T": rows[1]} for j in (0, 1)], d


AXIS = {"L": 0, "R": 0, "B": 1, "T": 1}
OUT = {"L": -1, "R": 1, "B": -1, "T": 1}
SATL = ["u0+", "u0-", "v0+", "v0-", "u1+", "u1-", "v1+", "v1-"]


class Leafsys:
    def __init__(self, ct, r, s, mode, T):
        self.sides, self.d = geometry(ct, r, s, mode)
        self.s = s
        self.T = T
        self.hasb = any(self.sides[j][S][0] == "var" for j in (0, 1) for S in "LRBT")
        self.nv = 5 if self.hasb else 4
        box = []
        for j in (0, 1):
            h = T[j]["f"][0] / 2
            for lo, hi in (("L", "R"), ("B", "T")):
                box.append((self.endval(self.sides[j][lo], True) + h, self.endval(self.sides[j][hi], False) - h))
        if self.hasb:
            box.append((self.d, s))
        self.box = box
        self.empty = any(l > h for l, h in box)
        self.zc = [(l + h) / 2 for l, h in box]
        self.db = [(l - c, h - c) for (l, h), c in zip(box, self.zc)]
        self.bc = self.zc[4] if self.hasb else None
        self.symm = self.sides[0] == self.sides[1]
        self.cache = {}

    def endval(self, side, low):
        if side[0] == "wall":
            return F(0) if low else V
        if side[0] == "fixed":
            return side[1]
        return side[1] + (self.d if low else self.s)

    def disjunctions(self):
        D = {"sat": [["sat:" + l] for l in SATL]}
        for j in (0, 1):
            for S in "LRBT":
                if self.sides[j][S][0] != "wall":
                    opts = [[f"np:{j}:{S}"]]
                    for m in range(5):
                        opts.append([f"pe:{j}:{S}:{m}", f"pw:{j}:{S}:{m}:lo", f"pw:{j}:{S}:{m}:hi"])
                    D[f"side:{j}:{S}"] = opts
        return D

    def always(self):
        out = set()
        for j in (0, 1):
            for S in "LRBT":
                out.add(f"cont:{j}:{S}")
                if self.sides[j][S][0] != "wall":
                    out.add(f"fat:{j}:{S}")
        for S in "LRBT":
            if self.sides[0][S][0] != "wall" and self.sides[0][S] == self.sides[1][S]:
                out.add(f"psum:{S}")
        return out

    # ---- boundary of side S of square j, in centred form: X = X0c + (delta_b if var)
    def bnd(self, j, S):
        sd = self.sides[j][S]
        if sd[0] == "fixed":
            return sd[1], False
        return sd[1] + self.bc, True

    def varidx(self, j, S):
        return 2 * j + AXIS[S]

    def edge_normals(self, j, S):
        """outward normals (lo, hi) of the two edges at the extreme vertex on side S.
        lo = lower edge for L/R (bounds the vertical chord from below), left edge for B/T."""
        T = self.T[j]
        c, a = T["c"], T["a"]
        nc, na = neg(c), neg(a)
        tab = {("L", 1): ((nc, na), (na, c)), ("L", -1): ((na, nc), (nc, a)),
               ("R", 1): ((a, nc), (c, a)), ("R", -1): ((c, na), (a, c)),
               ("B", 1): ((nc, na), (a, nc)), ("B", -1): ((na, nc), (c, na)),
               ("T", 1): ((na, c), (c, a)), ("T", -1): ((nc, a), (a, c))}
        return tab[(S, T["sig"])]

    def row(self, name):
        if name in self.cache:
            return self.cache[name]
        r = self._row(name)
        self.cache[name] = r
        return r

    def _row(self, name):
        p = name.split(":")
        k = p[0]
        co = [iv(F(0)) for _ in range(self.nv)]
        if k == "sat":
            lab = p[1]
            j, sg = int(lab[1]), (1 if lab[2] == "+" else -1)
            o = 1 - j
            Tj, To = self.T[j], self.T[o]
            n = (Tj["c"], Tj["S"]) if lab[0] == "u" else (neg(Tj["S"]), Tj["c"])
            # sg * n . (z1 - z0) >= 1/2 + H   <=>  sg n.d0 - sg n.d1 <= sg n.(zc1 - zc0) - 1/2 - H
            cph = add(mul(Tj["c"], To["c"]), mul(Tj["S"], To["S"]))
            sph = sub(mul(Tj["S"], To["c"]), mul(Tj["c"], To["S"]))
            Hlo = max(F(1, 2), (absiv(cph)[0] + absiv(sph)[0]) / 2)
            co[0], co[1] = smul(sg, n[0]), smul(sg, n[1])
            co[2], co[3] = smul(-sg, n[0]), smul(-sg, n[1])
            dz = (self.zc[2] - self.zc[0], self.zc[3] - self.zc[1])
            rho = smul(sg, add(smul(dz[0], n[0]), smul(dz[1], n[1])))
            rho = (rho[0] - F(1, 2) - Hlo, rho[1] - F(1, 2) - Hlo)  # only rho.hi is used; rho.lo is a dummy
            rho = (min(rho[0], rho[1]), rho[1])
            return co, rho
        if k == "psum":
            S = p[1]
            e = OUT[S]
            X0, hv = self.bnd(0, S)
            assert self.sides[0][S] == self.sides[1][S]
            K = (self.T[0]["K"], self.T[1]["K"])
            rho = smul(GAM, mul(K[0], K[1]))
            for j in (0, 1):
                v = self.varidx(j, S)
                Ko = K[1 - j]
                co[v] = add(co[v], smul(e, Ko))
                if hv:
                    co[4] = add(co[4], smul(-e, Ko))
                g = add(iv(e * (self.zc[v] - X0)), smul(F(1, 2), self.T[j]["w"]))   # centred poke at delta=0
                rho = sub(rho, mul(Ko, g))
            return co, rho
        j, S = int(p[1]), p[2]
        e = OUT[S]
        v = self.varidx(j, S)
        T = self.T[j]
        if k == "cont":
            Wv = F(0) if e < 0 else V
            co[v] = iv(F(e))
            return co, sub(iv(e * (Wv - self.zc[v])), smul(F(1, 2), T["w"]))
        X0, hv = self.bnd(j, S)
        base = e * (X0 - self.zc[v])                    # e*(X - z) at delta = 0
        if k in ("fat", "np"):                         # e z + half <= e X
            co[v] = iv(F(e))
            if hv:
                co[4] = iv(F(-e))
            half = T["f"] if k == "fat" else T["w"]
            return co, sub(iv(base), smul(F(1, 2), half))
        if k == "pe":                                  # e z + w/2 >= e X
            co[v] = iv(F(-e))
            if hv:
                co[4] = iv(F(e))
            return co, sub(smul(F(1, 2), T["w"]), iv(base))
        if k == "pw":
            m, tag = int(p[3]), p[4]
            nlo, nhi = self.edge_normals(j, S)
            n = nlo if tag == "lo" else nhi
            mv = F(m) + (GAM if tag == "hi" else 0)
            ax = AXIS[S]
            # n . (P - z) >= 1/2 with P = (X, mv) (ax 0) or (mv, X) (ax 1)
            nb, no = n[ax], n[1 - ax]
            co[2 * j], co[2 * j + 1] = n[0], n[1]
            if hv:
                co[4] = neg(nb)
            oc = self.zc[2 * j + 1 - ax]
            rho = add(smul(X0 - self.zc[v], nb), smul(mv - oc, no))
            rho = (rho[0] - F(1, 2), rho[1] - F(1, 2))
            return co, rho
        raise ValueError(name)


def farkas(sy, y):
    A = [iv(F(0)) for _ in range(sy.nv)]
    Rh = F(0)
    tot = F(0)
    for nm, val in y.items():
        val = F(val)
        if val < 0:
            raise AssertionError("negative multiplier")
        if val == 0:
            continue
        co, rho = sy.row(nm)
        for i in range(sy.nv):
            A[i] = (A[i][0] + val * co[i][0], A[i][1] + val * co[i][1])
        Rh += val * rho[1]
        tot += val
    lhs = F(0)
    for (al, ah), (dl, dh) in zip(A, sy.db):
        lhs += min(al * dl, al * dh, ah * dl, ah * dh)
    return lhs - Rh, tot


def walk(sy, node, active, remaining, D, acc):
    if "y" in node:
        for nm in node["y"]:
            if nm not in active:
                raise AssertionError("leaf uses inactive row " + nm)
        sl, tot = farkas(sy, node["y"])
        if not (sl > 0 and tot > 0):
            raise AssertionError("Farkas FAIL")
        acc["leaves"] += 1
        ns = sl / tot
        if acc["min"] is None or ns < acc["min"]:
            acc["min"] = ns
        return
    dn = node["split"]
    if dn not in remaining:
        raise AssertionError("invalid split " + dn)
    opts = D[dn]
    if len(node["ch"]) != len(opts):
        raise AssertionError("split lists wrong number of options")
    for rows, ch in zip(opts, node["ch"]):
        walk(sy, ch, active | set(rows), remaining - {dn}, D, acc)


def verify_class(args):
    path, ct, r, s, mode, sc1 = args
    t0 = time.time()
    acc = {"leaves": 0, "min": None}
    cnt = {"inf": 0, "empty": 0, "sc1": 0, "other": 0}
    boxes = []
    symm = None
    fail = None
    try:
        with gzip.open(path, "rt") as fh:
            for line in fh:
                rec = json.loads(line)
                s1, s2 = rec["s1"], rec["s2"]
                m = [F(rec[k]) for k in ("a1", "b1", "a2", "b2")]
                boxes.append((s1, m[0], m[1], s2, m[2], m[3]))
                T = [enclose(s1, m[0], m[1]), enclose(s2, m[2], m[3])]
                st = rec["st"]
                if st == "open":
                    if sc1 and T[0]["f"][0] + T[1]["f"][0] > s + (V - 4 * s):
                        cnt["sc1"] += 1
                        continue
                    raise AssertionError("open leaf not covered")
                if st != "inf":
                    raise AssertionError("unexpected status " + str(st))
                sy = Leafsys(ct, r, s, mode, T)
                symm = sy.symm
                if sy.empty:
                    cnt["empty"] += 1
                    continue
                cnt["inf"] += 1
                D = sy.disjunctions()
                walk(sy, rec["cert"], sy.always(), set(D), D, acc)
        if symm is None:
            symm = Leafsys(ct, r, s, mode, [enclose(1, F(0), F(0))] * 2).symm
        cov = coverage(boxes, symm)
    except AssertionError as e:
        fail = str(e)
        cov = None
    return {"class": f"{ct}:{r}", "counts": cnt, "farkas_leaves": acc["leaves"],
            "min_norm_slack": None if acc["min"] is None else str(acc["min"]),
            "min_norm_slack_float": None if acc["min"] is None else float(acc["min"]),
            "coverage": cov, "fail": fail, "secs": round(time.time() - t0, 1), "symmetric": symm}


def coverage(boxes, symm):
    # common dyadic grid
    Dmax = 0
    for b in boxes:
        for lo, hi in ((b[1], b[2]), (b[4], b[5])):
            q = (hi - lo) / MMAX
            if q <= 0 or q.numerator != 1 or (q.denominator & (q.denominator - 1)) != 0:
                raise AssertionError("non-dyadic box")
            Dmax = max(Dmax, q.denominator.bit_length() - 1)
    N = 1 << Dmax
    unit = MMAX / N
    marks = {}
    for b in boxes:
        imgs = [b] + ([(b[3], b[4], b[5], b[0], b[1], b[2])] if symm else [])
        for s1, a1, b1, s2, a2, b2 in imgs:
            i0, i1, j0, j1 = a1 / unit, b1 / unit, a2 / unit, b2 / unit
            for q in (i0, i1, j0, j1):
                if q.denominator != 1:
                    raise AssertionError("box off grid")
            grid = marks.setdefault((s1, s2), bytearray(N * N))
            for i in range(int(i0), int(i1)):
                row = i * N
                for jj in range(int(j0), int(j1)):
                    grid[row + jj] = 1
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            g = marks.get((s1, s2))
            if g is None or g.count(0) != 0:
                raise AssertionError(f"coverage hole on sign pair {(s1, s2)}")
    return {"Dmax": Dmax, "fine_cells_per_sign_pair": N * N, "boxes": len(boxes)}


def main():
    a = sys.argv[1:]
    cdir = a[0]
    opt = lambda k, dflt: a[a.index(k) + 1] if k in a else dflt
    mode = opt("--mode", "X")
    s = F(opt("--scale", "3937/4000"))
    sc1 = "--sc1" in a
    procs = int(opt("--procs", "3"))
    CT = ["C0", "C1c", "C2c", "C3", "C1i", "C1f", "C2i", "C2f", "SW"]
    classes = opt("--classes", None)
    todo = classes.split(",") if classes else [f"{c}:{r}" for c in CT for r in range(4)]
    suffix = "" if mode == "X" else "_" + mode
    jobs = []
    for c in todo:
        ct, r = c.split(":")
        jobs.append((os.path.join(cdir, f"{ct}_r{r}{suffix}.jsonl.gz"), ct, int(r), s, mode, sc1))
    jobs.sort(key=lambda j: -os.path.getsize(j[0]))
    res = []
    with Pool(procs) as pool:
        for out in pool.imap_unordered(verify_class, jobs):
            ok = out["fail"] is None
            c = out["counts"]
            print(f"{out['class']:7s} inf={c['inf']:6d} empty={c['empty']:4d} sc1={c['sc1']:4d} "
                  f"farkas={out['farkas_leaves']:8d} minslack={out['min_norm_slack_float']} "
                  f"secs={out['secs']} {'OK' if ok else 'FAIL: ' + out['fail']}", flush=True)
            res.append(out)
    allok = all(o["fail"] is None for o in res) and len(res) == len(todo)
    tot = {k: sum(o["counts"][k] for o in res) for k in ("inf", "empty", "sc1")}
    tot["farkas_leaves"] = sum(o["farkas_leaves"] for o in res)
    summary = {"certdir": cdir, "mode": mode, "scale": str(s), "sc1": sc1, "classes": sorted(res, key=lambda o: o["class"]),
               "totals": tot, "pass": allok}
    outf = opt("--out", None)
    if outf:
        json.dump(summary, open(outf, "w"), indent=1)
    print("TOTALS", tot)
    print("AX-VERIFY", "PASS" if allok else "FAIL")


if __name__ == "__main__":
    main()
