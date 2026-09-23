"""jx_verify.py -- independent verifier of the A-JX tiling certificates.

Imports nothing from jx_lp.py / jx_tile.py.  For every leaf record of a tiling
file it re-derives, with its own code:
  * the tilt enclosures (c, a, w, f, K) of both tilt boxes;
  * the variable box (fat containment ranges, b in [d, s]) and its centre;
  * every constraint row named in the certificate, as interval data
    (coefficient intervals C_i, right-hand side interval R) such that the exact
    constraint of an actual configuration reads  sum_i c_i delta_i <= rho  with
    c_i in C_i, rho in R  (delta = z - centre);
and checks:
  (T) the certificate tree: every split names a disjunction of the class that is
      not yet split on the path and lists ALL its options in canonical order;
      every leaf uses only rows active on its path (always-rows + chosen options);
  (F) every leaf: multipliers y >= 0 and
         min_{delta in box, c_j in sum_i y_i C_ij} sum_j c_j delta_j  >  (sum_i y_i R_i).hi,
      a direct interval Farkas contradiction (no linearisation is trusted);
  (O) every 'outF' record: f1_lo + f2_lo > D (regime F <= D excluded there);
  (E) a leaf whose variable box (fat containment with f >= f_lo, b in [d,s]) is EMPTY is
      infeasible by that containment alone (counted as 'empty box'; no Farkas check needed);
  (Q) coverage: per initial cell pair (8 x 8 per sign pair; for symmetric classes
      only pairs with key1 <= key2), the leaves form a complete quadtree of it.
Also reports the smallest normalised Farkas slack per class.

Usage: /opt/homebrew/bin/python3 jx_verify.py certs [--classes C1c:1,...] [--mode X|R] [--scale s] [--sc1]
  --sc1: an LP-open leaf whose tilt box lies entirely in F > D (f1_lo + f2_lo > D, checked here)
         is counted as covered by SC1 (audited) instead of open.
Expected output: one line per class ending in 'OK', and the final line 'VERIFY PASS'.
"""
import sys, os, json, gzip, hashlib
from fractions import Fraction as Q

V = Q(11689, 2500)
GAM = V - 4
SC1 = "--sc1" in sys.argv     # accept LP-open boxes lying entirely in F > D (cite SC1, audited)


# ---------------------------------------------------------------- interval tuples
def I(a, b=None):
    a = Q(a)
    return (a, a if b is None else Q(b))


def iadd(*xs):
    return (sum(x[0] for x in xs), sum(x[1] for x in xs))


def ineg(x):
    return (-x[1], -x[0])


def isub(x, y):
    return (x[0] - y[1], x[1] - y[0])


def imul(x, y):
    p = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(p), max(p))


def iscale(k, x):
    k = Q(k)
    return (k * x[0], k * x[1]) if k >= 0 else (k * x[1], k * x[0])


def iabs(x):
    if x[0] >= 0:
        return x
    if x[1] <= 0:
        return ineg(x)
    return (Q(0), max(-x[0], x[1]))


# ---------------------------------------------------------------- scale and tilts
def scale(s):
    s = Q(s)
    d = V - 4 * s
    io = (1 - s) / 2
    de = 1 - d / 64 - s
    assert de > 0
    return {"s": s, "d": d, "io": io, "de": de}


MMAX = Q(41422, 100000)
M45 = Q(4142, 10000)
S2HI = Q(141421357, 100000000)
assert S2HI * S2HI > 2 and M45 ** 2 + 2 * M45 < 1 < MMAX ** 2 + 2 * MMAX


def tilt(sig, m0, m1):
    """own enclosures: c(m) = (1-m^2)/(1+m^2) decreasing, a(m) = 2m/(1+m^2) increasing
    on [0,1]; w = c + a has w'(m) = 2(1-2m-m^2)/(1+m^2)^2, so w increases up to
    m = sqrt2-1 (> M45) and w <= sqrt2 < S2HI always; min over [m0,m1] at an endpoint.
    f(w) = w - GAM(w^2-1) has f'(w) = 1 - 2 GAM w < 0 for w >= 1."""
    m0, m1 = Q(m0), Q(m1)
    assert 0 <= m0 <= m1 <= MMAX and sig in (1, -1)
    cf = lambda m: (1 - m * m) / (1 + m * m)
    af = lambda m: 2 * m / (1 + m * m)
    wf = lambda m: (1 + 2 * m - m * m) / (1 + m * m)
    ff = lambda w: w - GAM * (w * w - 1)
    wlo = min(wf(m0), wf(m1))
    whi = wf(m1) if m1 <= M45 else S2HI
    t = {"sig": sig, "c": (cf(m1), cf(m0)), "a": (af(m0), af(m1)), "w": (wlo, whi),
         "f": (ff(whi), ff(wlo)), "K": ((wlo * wlo - 1) / 2, (whi * whi - 1) / 2)}
    sn = t["a"] if sig > 0 else ineg(t["a"])
    t["u"] = (t["c"], sn)
    t["v"] = (ineg(sn), t["c"])
    return t


# ---------------------------------------------------------------- classes (JX.md section 3)
def components(ct, r, sc, mode):
    s, d = sc["s"], sc["d"]
    io, de = (sc["io"], sc["de"]) if mode == "X" else (Q(0), Q(0))
    W = ("wall", None)
    F = lambda v: ("fixed", v)
    Vr = lambda off: ("var", off)
    lo = {0: None, 1: s + io, 2: 2 * s + io + de, 3: 3 * s + io + 2 * de}     # left end, component of index k
    hi = {0: s + d - io - 2 * de, 1: 2 * s + d - io - de, 2: 3 * s + d - io, 3: None}
    const = lambda k: (W if lo[k] is None else F(lo[k]), W if hi[k] is None else F(hi[k]))
    col = {"C0": const(0), "C1c": const(1), "C2c": const(2), "C3": const(3),
           "C1i": (F(lo[1]), Vr(s)), "C1f": (Vr(s), F(hi[1])),
           "C2i": (F(lo[2]), Vr(2 * s)), "C2f": (Vr(2 * s), F(hi[2]))}
    if ct == "SW":
        cols = [(F(lo[1]), Vr(s)), (Vr(2 * s), F(hi[2]))]
    else:
        cols = [col[ct], col[ct]]
    rows = const(r)
    return [{"L": cols[j][0], "R": cols[j][1], "B": rows[0], "T": rows[1]} for j in (0, 1)]


AXIS = {"L": 0, "R": 0, "B": 1, "T": 1}
SIGN = {"L": -1, "R": 1, "B": -1, "T": 1}


def varbox(sides, T, sc, nvar):
    out = []
    for j in (0, 1):
        h = T[j]["f"][0] / 2
        for lo_key, hi_key in (("L", "R"), ("B", "T")):
            def end(side, low):
                if side[0] == "wall":
                    return Q(0) if low else V
                if side[0] == "fixed":
                    return side[1]
                return side[1] + (sc["d"] if low else sc["s"])
            out.append((end(sides[j][lo_key], True) + h, end(sides[j][hi_key], False) - h))
    if nvar == 5:
        out.append((sc["d"], sc["s"]))
    return out


# ---------------------------------------------------------------- rows
class Sys:
    def __init__(self, ct, r, sc, mode, T):
        self.sides = components(ct, r, sc, mode)
        self.nvar = 5 if any(self.sides[j][k][0] == "var" for j in (0, 1) for k in ("L", "R")) else 4
        self.T = T
        self.box = varbox(self.sides, T, sc, self.nvar)
        self.zc = [(a + b) / 2 for a, b in self.box]
        self.db = [(a - c, b - c) for (a, b), c in zip(self.box, self.zc)]
        self.symmetric = self.sides[0] == self.sides[1]

    def boundary(self, j, S):
        sd = self.sides[j][S]
        if sd[0] == "fixed":
            return I(sd[1]), False
        return I(sd[1] + self.zc[4]), True

    def normals(self, j, S):
        t = self.T[j]
        u, v, sg = t["u"], t["v"], t["sig"]
        neg = lambda n: (ineg(n[0]), ineg(n[1]))
        sv = v if sg > 0 else neg(v)
        su = u if sg > 0 else neg(u)
        cand = {"L": [neg(u), sv], "R": [u, neg(sv)], "B": [neg(v), neg(su)], "T": [v, su]}[S]
        k = 1 if AXIS[S] == 0 else 0
        if cand[0][k][1] <= 0 and cand[1][k][0] >= 0:
            return cand[0], cand[1]
        if cand[1][k][1] <= 0 and cand[0][k][0] >= 0:
            return cand[1], cand[0]
        raise ValueError("normals")

    def disjunctions(self):
        out = {"sat": [(o, [f"sat:{o}"]) for o in ("u0+", "u0-", "v0+", "v0-", "u1+", "u1-", "v1+", "v1-")]}
        for j in (0, 1):
            for S in ("L", "R", "B", "T"):
                if self.sides[j][S][0] != "wall":
                    opts = [("np", [f"np:{j}:{S}"])]
                    for m in range(5):
                        opts.append((f"m{m}", [f"pe:{j}:{S}:{m}", f"pw:{j}:{S}:{m}:lo", f"pw:{j}:{S}:{m}:hi"]))
                    out[f"side:{j}:{S}"] = opts
        return out

    def always(self):
        names = []
        for j in (0, 1):
            for S in ("L", "R", "B", "T"):
                names.append(f"cont:{j}:{S}")
                if self.sides[j][S][0] != "wall":
                    names.append(f"fat:{j}:{S}")
        for S in ("L", "R", "B", "T"):
            if self.sides[0][S][0] != "wall" and self.sides[0][S] == self.sides[1][S]:
                names.append(f"psum:{S}")
        return names

    def row(self, name):
        """returns (list of coefficient intervals, rhs interval)."""
        p = name.split(":")
        C = [I(0) for _ in range(self.nvar)]
        kind = p[0]
        if kind == "sat":
            o = p[1]
            j = int(o[1])
            sg = 1 if o[2] == "+" else -1
            n = self.T[j]["u"] if o[0] == "u" else self.T[j]["v"]
            other = self.T[1 - j]
            dz = (self.zc[2] - self.zc[0], self.zc[3] - self.zc[1])
            dot = lambda a, b: iadd(imul(a[0], b[0]), imul(a[1], b[1]))
            H = iscale(Q(1, 2), iadd(iabs(dot(n, other["u"])), iabs(dot(n, other["v"]))))
            C[0], C[1] = iscale(sg, n[0]), iscale(sg, n[1])
            C[2], C[3] = iscale(-sg, n[0]), iscale(-sg, n[1])
            R = isub(isub(iscale(sg, iadd(iscale(dz[0], n[0]), iscale(dz[1], n[1]))), I(Q(1, 2))), H)
            return C, R
        if kind == "psum":
            S = p[1]
            ax, sg = AXIS[S], SIGN[S]
            B, hv = self.boundary(0, S)
            K = [self.T[0]["K"], self.T[1]["K"]]
            R = iscale(GAM, imul(K[0], K[1]))
            for j in (0, 1):
                var = 2 * j + ax
                Ko = K[1 - j]
                zc = I(self.zc[var])
                const = iadd(isub(B, zc) if sg < 0 else isub(zc, B), iscale(Q(1, 2), self.T[j]["w"]))
                C[var] = iadd(C[var], iscale(sg, Ko))
                if hv:
                    C[4] = iadd(C[4], iscale(-sg, Ko))
                R = isub(R, imul(Ko, const))
            return C, R
        j, S = int(p[1]), p[2]
        ax, sg = AXIS[S], SIGN[S]
        X, Y = 2 * j, 2 * j + 1
        var = X if ax == 0 else Y
        vc = I(self.zc[var])
        hw = iscale(Q(1, 2), self.T[j]["w"])
        hf = iscale(Q(1, 2), self.T[j]["f"])
        if kind == "cont":
            # sg<0: z - w/2 >= 0  <=>  -delta <= zc - w/2 ;  sg>0: z + w/2 <= V  <=>  delta <= V - zc - w/2
            C[var] = I(sg)
            R = isub(vc, hw) if sg < 0 else isub(isub(I(V), vc), hw)
            return C, R
        B, hv = self.boundary(j, S)
        base = isub(vc, B) if sg < 0 else isub(B, vc)
        if kind in ("fat", "np"):
            C[var] = I(sg)
            if hv:
                C[4] = I(-sg)
            return C, isub(base, hf if kind == "fat" else hw)
        if kind == "pe":
            C[var] = I(-sg)
            if hv:
                C[4] = I(sg)
            return C, isub(hw, base)
        if kind == "pw":
            m, tag = int(p[3]), p[4]
            n1, n2 = self.normals(j, S)
            n = n1 if tag == "lo" else n2
            mv = Q(m) + (GAM if tag == "hi" else 0)
            C[X], C[Y] = n[0], n[1]
            nb = n[0] if ax == 0 else n[1]
            no = n[1] if ax == 0 else n[0]
            oc = self.zc[Y] if ax == 0 else self.zc[X]
            if hv:
                C[4] = ineg(nb)
            R = isub(iadd(imul(nb, isub(B, vc)), iscale(mv - oc, no)), I(Q(1, 2)))
            return C, R
        raise ValueError(name)


def farkas_ok(sy, y):
    """interval Farkas check; returns the slack (>0 required) normalised by sum y."""
    Cc = [I(0) for _ in range(sy.nvar)]
    Rc = I(0)
    tot = Q(0)
    for name, val in y.items():
        val = Q(val)
        assert val >= 0
        C, R = sy.row(name)
        Cc = [iadd(a, iscale(val, b)) for a, b in zip(Cc, C)]
        Rc = iadd(Rc, iscale(val, R))
        tot += val
    lhs = Q(0)
    assert all(dlo <= dhi for dlo, dhi in sy.db), "Farkas check on an empty box"
    for (clo, chi), (dlo, dhi) in zip(Cc, sy.db):
        lhs += min(clo * dlo, clo * dhi, chi * dlo, chi * dhi)
    slack = lhs - Rc[1]
    return slack > 0, (slack / tot if tot > 0 else slack)


def check_tree(sy, node, active, remaining, disj, acc):
    if "y" in node:
        for nm in node["y"]:
            if nm not in active:
                raise AssertionError(f"leaf uses inactive row {nm}")
        ok, sl = farkas_ok(sy, node["y"])
        if not ok:
            raise AssertionError("Farkas check failed")
        acc["leaves"] += 1
        acc["minslack"] = sl if acc["minslack"] is None or sl < acc["minslack"] else acc["minslack"]
        return
    dn = node["split"]
    if dn not in remaining:
        raise AssertionError(f"split on unknown or repeated disjunction {dn}")
    opts = disj[dn]
    if len(node["ch"]) != len(opts):
        raise AssertionError("split does not list all options")
    rest = remaining - {dn}
    for (lab, rows), ch in zip(opts, node["ch"]):
        check_tree(sy, ch, active | set(rows), rest, disj, acc)


# ---------------------------------------------------------------- coverage
def check_quadtree(cell, leafset):
    """cell = (s1,a1,b1,s2,a2,b2) with Fractions; leafset: set of such tuples."""
    if cell in leafset:
        return 1
    s1, a1, b1, s2, a2, b2 = cell
    if b1 - a1 < Q(1, 10 ** 7):
        raise AssertionError("coverage hole at " + str(cell))
    m1, m2 = (a1 + b1) / 2, (a2 + b2) / 2
    n = 0
    for x in ((a1, m1), (m1, b1)):
        for yy in ((a2, m2), (m2, b2)):
            n += check_quadtree((s1, x[0], x[1], s2, yy[0], yy[1]), leafset)
    return n


def verify_file(path, ct, r, sc, mode, N=8):
    acc = {"leaves": 0, "minslack": None}
    counts = {"inf": 0, "outF": 0, "open": 0, "sc1": 0, "empty": 0}
    leafset = set()
    symmetric = None
    with gzip.open(path, "rt") as fh:
        for line in fh:
            rec = json.loads(line)
            key = (rec["s1"], Q(rec["a1"]), Q(rec["b1"]), rec["s2"], Q(rec["a2"]), Q(rec["b2"]))
            if key in leafset:
                raise AssertionError("duplicate leaf")
            leafset.add(key)
            T = [tilt(rec["s1"], rec["a1"], rec["b1"]), tilt(rec["s2"], rec["a2"], rec["b2"])]
            counts[rec["st"]] += 1
            if rec["st"] == "outF":
                assert T[0]["f"][0] + T[1]["f"][0] > sc["s"] + sc["d"], "outF claim false"
                continue
            if rec["st"] == "open" and SC1 and T[0]["f"][0] + T[1]["f"][0] > sc["s"] + sc["d"]:
                counts["open"] -= 1
                counts["sc1"] += 1            # unresolved by the LP but entirely in F > D: excluded by SC1
                continue
            if rec["st"] != "inf":
                continue
            sy = Sys(ct, r, sc, mode, T)
            symmetric = sy.symmetric
            if any(lo > hi for lo, hi in sy.box):
                # empty variable box: fat containment x - f/2 >= X_L >= X_L_min, x + f/2 <= X_R <= X_R_max
                # (b in [d, s]) and f >= f_lo force X_L_min + f_lo/2 <= x <= X_R_max - f_lo/2, impossible.
                counts["empty"] += 1
                continue
            disj = sy.disjunctions()
            check_tree(sy, rec["cert"], set(sy.always()), set(disj), disj, acc)
    if symmetric is None:
        symmetric = Sys(ct, r, sc, mode, [tilt(1, 0, 0), tilt(1, 0, 0)]).symmetric
    cells = [(sg, MMAX * i / N, MMAX * (i + 1) / N, i) for sg in (-1, 1) for i in range(N)]
    ncells = 0
    covered = 0
    for c1 in cells:
        for c2 in cells:
            if symmetric and (c1[0], c1[3]) > (c2[0], c2[3]):
                continue
            ncells += 1
            covered += check_quadtree((c1[0], c1[1], c1[2], c2[0], c2[1], c2[2]), leafset)
    if covered != len(leafset):
        raise AssertionError(f"leaves outside the initial cells: {len(leafset) - covered}")
    return counts, acc, ncells


def main():
    args = sys.argv[1:]
    d = args[0]
    mode = "X"
    classes = None
    s = "3937/4000"
    for i, a in enumerate(args):
        if a == "--mode":
            mode = args[i + 1]
        if a == "--classes":
            classes = args[i + 1].split(",")
        if a == "--scale":
            s = args[i + 1]
    sc = scale(s)
    CTS = ["C0", "C1c", "C2c", "C3", "C1i", "C1f", "C2i", "C2f", "SW"]
    todo = classes or [f"{ct}:{r}" for ct in CTS for r in range(4)]
    allok = True
    report = {}
    for c in todo:
        ct, r = c.split(":")
        r = int(r)
        fn = os.path.join(d, f"{ct}_r{r}{'' if mode == 'X' else '_' + mode}.jsonl.gz")
        if not os.path.exists(fn):
            print(f"{c}: MISSING")
            allok = False
            continue
        try:
            counts, acc, nc = verify_file(fn, ct, r, sc, mode)
            h = hashlib.sha256()          # canonical digest: records without timing, sorted keys
            with gzip.open(fn, "rt") as fh:
                for line in fh:
                    rec = json.loads(line)
                    rec.pop("secs", None)
                    h.update(json.dumps(rec, sort_keys=True).encode())
            digest = h.hexdigest()
            ok = counts["open"] == 0
            ms = acc["minslack"]
            print(f"{c:7s} cells={nc:3d} inf={counts['inf']:5d} (empty box {counts['empty']:4d}) outF={counts['outF']:4d} sc1={counts['sc1']:4d} open={counts['open']:3d}"
                  f" farkas_leaves={acc['leaves']:7d} min_norm_slack={float(ms) if ms is not None else None:.3e}"
                  f" {'OK' if ok else 'OPEN BOXES'}", flush=True)
            report[c] = {"cells": nc, **counts, "farkas_leaves": acc["leaves"],
                         "min_norm_slack": str(ms), "min_norm_slack_float": float(ms) if ms is not None else None,
                         "complete": ok, "sha256_canonical": digest}
            allok &= ok
        except AssertionError as e:
            print(f"{c}: FAIL {e}", flush=True)
            report[c] = {"fail": str(e)}
            allok = False
    rname = f"verify_{mode}.json"
    for i, a in enumerate(args):
        if a == "--report":
            rname = args[i + 1]
    out = os.path.join(d, rname)
    json.dump(report, open(out, "w"), indent=1)
    print("VERIFY", "PASS" if allok else "FAIL")


if __name__ == "__main__":
    main()
