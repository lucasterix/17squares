"""xa_check.py -- Team B independent exact checker for Team A Route I (joint-x-decide)
Farkas certificates (X-mode and R-mode).  Author: Team B worker xaudit-a-fifteen.
Imports NOTHING from Team A code.  Python 3.12 standard library only; exact Fractions.

Every row below is re-derived in AUDIT.md section 3 (packing in the class => row).
Model per class (column type ct, missing row r, mode X or R):
  variables z = (x0, y0, x1, y1[, b]); b in [d, s] is the kappa jump.
  square j: centre (xj, yj), tilt theta_j = sigma_j t_j, m_j = tan(t_j/2) in a box
  [m0, m1] subset [0, MMAX]; c = cos t, a = sin t, u = (c, sigma a), v = (-sigma a, c).
  component of A_j (columns) [XL, XR] and of A'_j (rows) [YB, YT]; each end is
  ('wall',), ('fix', value) or ('var', off) meaning off + b.
Rows (all of the form  sum_i coef_i(theta) * (z_i - zc_i) <= rhs(theta)):
  cont:j:S   container;  fat:j:S  fat containment (non-wall S);
  np:j:S | (pe:j:S:m AND pw:j:S:m:lo AND pw:j:S:m:hi), m = 0..4   (side disjunction);
  psum:S     shared non-wall side (same end spec for both squares);
  sat:<n><sign>  8 separating-axis options.
A leaf certificate y >= 0 proves infeasibility iff
  min over delta in the variable box of sum_i (sum_k y_k C_ki) delta_i  >  (sum_k y_k rhs_k).hi
with C_ki interval enclosures over the tilt box (valid: for every actual theta and z the
combined exact row holds, but its left side is >= that minimum).

Usage: python xa_check.py <certdir> --mode X|R [--scale 3937/4000] [--procs 8] [--classes ...]
       [--sc1] (accept LP-open leaves only if f0_lo + f1_lo > D exactly; reported separately)
       [--files f1,f2] explicit file names (for regenerated samples)
"""
import sys, os, gzip, json, argparse, hashlib, time
from fractions import Fraction as F
from multiprocessing import Pool

V = F(11689, 2500)
GAM = V - 4
MMAX = F(41422, 100000)
SQ2_HI = F(14142135624, 10 ** 10)        # > sqrt 2
assert SQ2_HI ** 2 > 2
assert (MMAX + 1) ** 2 > 2                # MMAX > sqrt2 - 1: covers every unsigned tilt <= pi/4
assert MMAX < 1


# ------------------------------------------------------------------ intervals (exact)
def I(lo, hi=None):
    lo = F(lo)
    hi = lo if hi is None else F(hi)
    assert lo <= hi, (lo, hi)
    return (lo, hi)


def iadd(p, q):
    return (p[0] + q[0], p[1] + q[1])


def isub(p, q):
    return (p[0] - q[1], p[1] - q[0])


def ineg(p):
    return (-p[1], -p[0])


def imul(p, q):
    xs = (p[0] * q[0], p[0] * q[1], p[1] * q[0], p[1] * q[1])
    return (min(xs), max(xs))


def iscale(k, p):
    k = F(k)
    return (k * p[0], k * p[1]) if k >= 0 else (k * p[1], k * p[0])


def iabs(p):
    if p[0] >= 0:
        return p
    if p[1] <= 0:
        return ineg(p)
    return (F(0), max(-p[0], p[1]))


# ------------------------------------------------------------------ tilt enclosures
def cfun(m):
    return (1 - m * m) / (1 + m * m)


def afun(m):
    return 2 * m / (1 + m * m)


def wfun(m):
    return cfun(m) + afun(m)


def ffun(w):
    return w - GAM * (w * w - 1)


class Tilt:
    """sigma = +-1, m in [m0, m1] subset [0, MMAX] (MMAX < 1).
    c = (1-m^2)/(1+m^2) decreasing and a = 2m/(1+m^2) increasing on [0, 1].
    w = c + a has derivative 2(1-2m-m^2)/(1+m^2)^2: increasing for m < sqrt2-1,
    decreasing after (max sqrt2).  f(w) = w - GAM(w^2-1) has f' = 1 - 2 GAM w < 0 for w >= 1.
    K = a c = (w^2 - 1)/2 increasing in w >= 0."""

    def __init__(self, sigma, m0, m1):
        m0, m1 = F(m0), F(m1)
        assert sigma in (1, -1) and 0 <= m0 <= m1 <= MMAX
        self.sigma = sigma
        self.c = I(cfun(m1), cfun(m0))
        self.a = I(afun(m0), afun(m1))
        w0, w1 = wfun(m0), wfun(m1)
        wlo = min(w0, w1)
        if (m1 + 1) ** 2 <= 2:          # m1 <= sqrt2 - 1: w increasing on the box
            whi = w1
        elif (m0 + 1) ** 2 >= 2:        # m0 >= sqrt2 - 1: w decreasing on the box
            whi = w0
        else:
            whi = SQ2_HI
        self.w = I(wlo, whi)
        self.f = I(ffun(whi), ffun(wlo))
        self.K = I((wlo * wlo - 1) / 2, (whi * whi - 1) / 2)
        sa = self.a if sigma > 0 else ineg(self.a)       # sin(theta)
        self.u = (self.c, sa)
        self.v = (ineg(sa), self.c)

    def normals(self, S):
        """outward unit normals of the two edges at the extreme vertex on side S.
        L/R: (lower edge, upper edge);  B/T: (left edge, right edge)."""
        u, v = self.u, self.v
        nu, nv = (ineg(u[0]), ineg(u[1])), (ineg(v[0]), ineg(v[1]))
        if self.sigma > 0:
            tab = {"L": (nu, v), "R": (nv, u), "B": (nu, nv), "T": (v, u)}
        else:
            tab = {"L": (nv, nu), "R": (u, v), "B": (nv, u), "T": (nu, v)}
        return tab[S]


# ------------------------------------------------------------------ scale and classes
class Scale:
    def __init__(self, s, mode):
        self.s = F(s)
        self.d = V - 4 * self.s
        if mode == "X":
            self.io = (1 - self.s) / 2
            self.de = (1 - self.d / 64) - self.s
        else:
            self.io = F(0)
            self.de = F(0)
        assert 0 < self.d < self.s < 1 and self.de >= 0

    def EL(self, k):
        return k * self.s + self.io + (k - 1) * self.de

    def ER(self, k):
        return (k + 1) * self.s + self.d - self.io - (2 - k) * self.de


WALL = ("wall",)


def comp_col(sc, ct):
    fx = lambda v: ("fix", v)
    va = lambda off: ("var", off)
    s = sc.s
    t = {"C0": (WALL, fx(sc.ER(0))), "C1c": (fx(sc.EL(1)), fx(sc.ER(1))),
         "C2c": (fx(sc.EL(2)), fx(sc.ER(2))), "C3": (fx(sc.EL(3)), WALL),
         "C1i": (fx(sc.EL(1)), va(s)), "C1f": (va(s), fx(sc.ER(1))),
         "C2i": (fx(sc.EL(2)), va(2 * s)), "C2f": (va(2 * s), fx(sc.ER(2)))}
    if ct == "SW":
        return [t["C1i"], t["C2f"]]
    return [t[ct], t[ct]]


def comp_row(sc, r):
    return {0: (WALL, ("fix", sc.ER(0))), 1: (("fix", sc.EL(1)), ("fix", sc.ER(1))),
            2: (("fix", sc.EL(2)), ("fix", sc.ER(2))), 3: (("fix", sc.EL(3)), WALL)}[r]


CLASSES = ["C0", "C1c", "C2c", "C3", "C1i", "C1f", "C2i", "C2f", "SW"]


class Model:
    def __init__(self, ct, r, sc):
        self.ct, self.r, self.sc = ct, r, sc
        cc = comp_col(sc, ct)
        rr = comp_row(sc, r)
        self.sides = [{"L": cc[j][0], "R": cc[j][1], "B": rr[0], "T": rr[1]} for j in (0, 1)]
        self.hasb = any(self.sides[j][S][0] == "var" for j in (0, 1) for S in "LR")
        self.nv = 5 if self.hasb else 4
        self.same = cc[0] == cc[1]


def end_range(sc, e, low):
    if e[0] == "wall":
        return F(0) if low else V
    if e[0] == "fix":
        return e[1]
    return e[1] + (sc.d if low else sc.s)


AXIS = {"L": 0, "R": 0, "B": 1, "T": 1}
SGN = {"L": -1, "R": 1, "B": -1, "T": 1}


def build(model, T):
    """returns (box, zc, rows, disj): rows = dict name -> (coef list of intervals, rhs interval);
    disj = dict name -> list of options, each a list of row names."""
    sc = model.sc
    box = []
    for j in (0, 1):
        h = T[j].f[0] / 2
        sd = model.sides[j]
        box.append((end_range(sc, sd["L"], True) + h, end_range(sc, sd["R"], False) - h))
        box.append((end_range(sc, sd["B"], True) + h, end_range(sc, sd["T"], False) - h))
    if model.hasb:
        box.append((sc.d, sc.s))
    zc = [(lo + hi) / 2 for lo, hi in box]
    nv = model.nv
    rows, disj = {}, {}
    zero = I(0)

    def newrow():
        return [zero] * nv

    def endval(e):
        """end value centred: returns (constant part e_c as Fraction, uses_b)."""
        if e[0] == "fix":
            return e[1], False
        return e[1] + zc[4], True

    for j in (0, 1):
        t = T[j]
        hw = (t.w[0] / 2, t.w[1] / 2)
        hf = (t.f[0] / 2, t.f[1] / 2)
        for S in "LRBT":
            ax, sg = AXIS[S], SGN[S]
            vi = 2 * j + ax                        # coordinate index of this square on this axis
            oi = 2 * j + (1 - ax)
            vc = zc[vi]
            # cont: sg<0: z - w/2 >= 0  <=> -dz <= zc - w/2 ;  sg>0: z + w/2 <= V <=> dz <= V - zc - w/2
            co = newrow()
            co[vi] = I(sg)
            rhs = isub(I(vc), hw) if sg < 0 else isub(I(V - vc), hw)
            rows[f"cont:{j}:{S}"] = (co, rhs)
            e = model.sides[j][S]
            if e[0] == "wall":
                continue
            ec, ub = endval(e)
            # generic "z beyond end by h":  sg<0: z - h >= E  <=> -dz + dE <= zc - ec - h
            #                               sg>0: z + h <= E  <=>  dz - dE <= ec - zc - h
            base = (vc - ec) if sg < 0 else (ec - vc)

            def endrow(hint, name):
                co = newrow()
                co[vi] = I(sg)
                if ub:
                    co[4] = I(-sg)
                rows[name] = (co, isub(I(base), hint))

            endrow(hf, f"fat:{j}:{S}")
            endrow(hw, f"np:{j}:{S}")
            opts = [[f"np:{j}:{S}"]]
            nlo, nhi = t.normals(S)
            for m in range(5):
                # pe: poke >= 0: sg<0: z - w/2 <= E <=> dz - dE <= ec - zc + w/2 ; sg>0: -dz + dE <= zc - ec + w/2
                co = newrow()
                co[vi] = I(-sg)
                if ub:
                    co[4] = I(sg)
                rows[f"pe:{j}:{S}:{m}"] = (co, iadd(I(-base), hw))
                names = [f"pe:{j}:{S}:{m}"]
                for n, mv, tag in ((nlo, F(m), "lo"), (nhi, F(m) + GAM, "hi")):
                    # n.(P - z) >= 1/2, P = (E, mv) on a vertical end (ax 0), (mv, E) on a horizontal end
                    # <=> n.(dz) - n_ax dE <= n_ax (ec - zc_ax) + n_o (mv - zc_o) - 1/2
                    nax, no = (n[0], n[1]) if ax == 0 else (n[1], n[0])
                    co = newrow()
                    co[vi] = nax
                    co[oi] = no
                    if ub:
                        co[4] = ineg(nax)
                    rhs = iadd(iadd(iscale(1, imul(nax, I(ec - vc))), imul(no, I(mv - zc[oi]))), I(F(-1, 2)))
                    rows[f"pw:{j}:{S}:{m}:{tag}"] = (co, rhs)
                    names.append(f"pw:{j}:{S}:{m}:{tag}")
                opts.append(names)
            disj[f"side:{j}:{S}"] = opts
    # psum on a shared non-wall side: p0 K1 + p1 K0 <= GAM K0 K1, p_j signed poke
    K0, K1 = T[0].K, T[1].K
    for S in "LRBT":
        e0, e1 = model.sides[0][S], model.sides[1][S]
        if e0[0] == "wall" or e0 != e1:
            continue
        ax, sg = AXIS[S], SGN[S]
        ec, ub = endval(e0)
        co = newrow()
        rhs = iscale(GAM, imul(K0, K1))
        for j, Ko in ((0, K1), (1, K0)):
            vi = 2 * j + ax
            hw = (T[j].w[0] / 2, T[j].w[1] / 2)
            # sg<0: p = E - z + w/2 = (ec - zc) + dE - dz + w/2 ; sg>0: p = z + w/2 - E = (zc - ec) + dz - dE + w/2
            const = iadd(I((ec - zc[vi]) if sg < 0 else (zc[vi] - ec)), hw)
            co[vi] = iadd(co[vi], iscale(sg, Ko))
            if ub:
                co[4] = iadd(co[4], iscale(-sg, Ko))
            rhs = isub(rhs, imul(Ko, const))
        rows[f"psum:{S}"] = (co, rhs)
    # separating axis: sg n.(z1 - z0) >= 1/2 + (|n.u_o| + |n.v_o|)/2
    dz = (zc[2] - zc[0], zc[3] - zc[1])
    opts = []
    for nm, n, o in (("u0", T[0].u, T[1]), ("v0", T[0].v, T[1]), ("u1", T[1].u, T[0]), ("v1", T[1].v, T[0])):
        pu = iadd(imul(n[0], o.u[0]), imul(n[1], o.u[1]))
        pv = iadd(imul(n[0], o.v[0]), imul(n[1], o.v[1]))
        H = iadd(iabs(pu), iabs(pv))
        H = (H[0] / 2, H[1] / 2)
        for sg, tg in ((1, "+"), (-1, "-")):
            # sg n.(dz0 - dz1) <= sg n.(zc1 - zc0) - 1/2 - H
            co = newrow()
            co[0] = iscale(sg, n[0])
            co[1] = iscale(sg, n[1])
            co[2] = iscale(-sg, n[0])
            co[3] = iscale(-sg, n[1])
            rhs = isub(iadd(iscale(sg, iadd(imul(n[0], I(dz[0])), imul(n[1], I(dz[1])))), I(F(-1, 2))), H)
            rows[f"sat:{nm}{tg}"] = (co, rhs)
            opts.append([f"sat:{nm}{tg}"])
    disj["sat"] = opts
    return box, zc, rows, disj


def leaf_ok(y, ctx, rows, dbox, nv):
    """exact Farkas check; returns slack (min lhs - rhs_hi) as Fraction or raises."""
    C = [I(0)] * nv
    Rhi = F(0)
    for name, val in y.items():
        if name not in ctx:
            raise AssertionError(f"row {name} not active in this branch")
        yk = F(val)
        if yk < 0:
            raise AssertionError("negative multiplier")
        if yk == 0:
            continue
        co, rhs = rows[name]
        for i in range(nv):
            C[i] = iadd(C[i], iscale(yk, co[i]))
        Rhi += yk * rhs[1]
    lhs_min = F(0)
    for i in range(nv):
        lhs_min += imul(C[i], dbox[i])[0]
    return lhs_min - Rhi


def check_tree(node, ctx, rows, disj, dbox, nv, stats, used_disj=()):
    if "split" in node:
        dn = node["split"]
        if dn not in disj:
            raise AssertionError(f"unknown disjunction {dn}")
        opts = disj[dn]
        ch = node["ch"]
        if len(ch) != len(opts):
            raise AssertionError(f"split {dn}: {len(ch)} children for {len(opts)} options")
        for opt, c in zip(opts, ch):
            check_tree(c, ctx | frozenset(opt), rows, disj, dbox, nv, stats)
        return
    if set(node.keys()) != {"y"}:
        raise AssertionError(f"bad leaf keys {sorted(node.keys())}")
    sl = leaf_ok(node["y"], ctx, rows, dbox, nv)
    if sl <= 0:
        raise AssertionError(f"Farkas leaf fails, slack {float(sl)}")
    stats["farkas"] += 1
    if stats["minslack"] is None or sl < stats["minslack"]:
        stats["minslack"] = sl


def check_record(args):
    rec, ct, r, s, mode, sc1 = args
    sc = Scale(F(s), mode)
    model = Model(ct, r, sc)
    out = {"farkas": 0, "minslack": None, "kind": None, "err": None}
    if not (F(rec["a1"]) < F(rec["b1"]) and F(rec["a2"]) < F(rec["b2"])):
        out["err"] = "degenerate tilt box"
        return out
    T = [Tilt(rec["s1"], F(rec["a1"]), F(rec["b1"])), Tilt(rec["s2"], F(rec["a2"]), F(rec["b2"]))]
    box, zc, rows, disj = build(model, T)
    try:
        if any(lo > hi for lo, hi in box):
            out["kind"] = "empty"          # fat rows alone contradictory (exact)
            return out
        if rec["st"] != "inf":
            if sc1 and T[0].f[0] + T[1].f[0] > sc.s + sc.d:
                out["kind"] = "sc1"
                return out
            raise AssertionError(f"status {rec['st']} not accepted")
        dbox = [(lo - c, hi - c) for (lo, hi), c in zip(box, zc)]
        always = frozenset(n for n in rows if n.split(":")[0] in ("cont", "fat", "psum"))
        check_tree(rec["cert"], always, rows, disj, dbox, model.nv, out)
        out["kind"] = "inf"
    except (AssertionError, KeyError, ValueError, TypeError) as ex:
        out["err"] = repr(ex)[:300]
    return out


def coverage(recs, symmetric):
    """exact coverage of [0, MMAX]^2 for each of the four ordered sign pairs: the fine grid unit is
    the smallest box width occurring (every box end must be an exact multiple of it); every fine
    closed cell must lie inside some leaf box (or the mirror of one, for symmetric classes).
    Finitely many closed cells covering the square => the union of leaf boxes is the square."""
    unit = min(min(F(r["b1"]) - F(r["a1"]), F(r["b2"]) - F(r["a2"])) for r in recs)
    G = MMAX / unit
    assert G.denominator == 1, "MMAX not a multiple of the finest width"
    G = int(G)
    assert G <= 8192
    marks = {sp: bytearray(G * G) for sp in ((-1, -1), (-1, 1), (1, -1), (1, 1))}

    def idx(v):
        q = F(v) / unit
        assert q.denominator == 1, "box end not on the fine grid"
        return int(q)

    def mark(s1, i0, i1, s2, j0, j1):
        mk = marks[(s1, s2)]
        for i in range(i0, i1):
            base = i * G
            mk[base + j0: base + j1] = b"\x01" * (j1 - j0)

    for rec in recs:
        i0, i1, j0, j1 = idx(rec["a1"]), idx(rec["b1"]), idx(rec["a2"]), idx(rec["b2"])
        mark(rec["s1"], i0, i1, rec["s2"], j0, j1)
        if symmetric:
            mark(rec["s2"], j0, j1, rec["s1"], i0, i1)
    return all(all(mk) for mk in marks.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("certdir")
    ap.add_argument("--mode", default="X")
    ap.add_argument("--scale", default="3937/4000")
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--classes", default="all")
    ap.add_argument("--sc1", action="store_true")
    ap.add_argument("--suffix", default=None, help="file suffix, default '' (X) or '_R' (R)")
    ap.add_argument("--nocover", action="store_true", help="skip coverage (partial samples)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    suffix = a.suffix if a.suffix is not None else ("" if a.mode == "X" else "_R")
    if a.classes == "all":
        classes = [(ct, r) for ct in CLASSES for r in range(4)]
    else:
        classes = [(t.split(":")[0], int(t.split(":")[1])) for t in a.classes.split(",")]
    result = {}
    allok = True
    tot = {"pairs": 0, "farkas": 0, "empty": 0, "sc1": 0, "err": 0}
    t0 = time.time()
    with Pool(a.procs) as pool:
        for ct, r in classes:
            fn = os.path.join(a.certdir, f"{ct}_r{r}{suffix}.jsonl.gz")
            gzbytes = open(fn, "rb").read()
            sha = hashlib.sha256(gzbytes).hexdigest()              # hash of the .gz file bytes
            raw = gzip.decompress(gzbytes)
            recs = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]
            model = Model(ct, r, Scale(F(a.scale), a.mode))
            cov = True if a.nocover else coverage(recs, model.same)
            res = pool.map(check_record, [(rec, ct, r, a.scale, a.mode, a.sc1) for rec in recs], chunksize=8)
            errs = [(i, x["err"]) for i, x in enumerate(res) if x["err"]]
            kinds = {}
            for x in res:
                kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
            fk = sum(x["farkas"] for x in res)
            ms = [x["minslack"] for x in res if x["minslack"] is not None]
            ok = cov and not errs
            allok &= ok
            result[f"{ct}:r{r}"] = {"file_sha256_gz": sha, "pairs": len(recs), "kinds": kinds, "farkas": fk,
                                   "min_slack": float(min(ms)) if ms else None, "coverage": cov,
                                   "errors": errs[:5], "n_err": len(errs), "ok": ok}
            tot["pairs"] += len(recs); tot["farkas"] += fk; tot["err"] += len(errs)
            tot["empty"] += kinds.get("empty", 0); tot["sc1"] += kinds.get("sc1", 0)
            print(f"{ct}:r{r} pairs={len(recs)} farkas={fk} kinds={kinds} cover={cov} errs={len(errs)}"
                  f" {'OK' if ok else 'FAIL'} t={time.time()-t0:.0f}s", flush=True)
    print("TOTAL", tot, "XA-CHECK", "PASS" if allok else "FAIL", flush=True)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"mode": a.mode, "scale": a.scale, "sc1": a.sc1, "total": tot,
                       "pass": allok, "classes": result}, fh, indent=1)


if __name__ == "__main__":
    main()
