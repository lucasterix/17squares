"""verify_certs.py -- INDEPENDENT verifier of the tiling certificates written by tile.py.

Imports nothing from jlp.py / tile.py.  Every constraint function is re-derived here from the
geometry (JOINT_BUDGET.md sections 2-3) and evaluated with this file's own interval class.

For every certificate leaf with multipliers y_i >= 0 on necessary conditions g_i(theta, z) <= 0,
the verifier proves   min over theta in the tilt box, z in the variable box of sum_i y_i g_i > 0
by writing sum_i y_i g_i = sum_v C_v(theta) delta_v + E(theta) in centred variables
delta = z - z_c (z_c = centre of the variable box) and bounding
      E.lo - sum_v h_v * max(|C_v.lo|, |C_v.hi|) > 0      (h_v = half-width of the variable box).
This contradicts g_i <= 0 for all i on that branch.  The verifier also checks:
  * each branch uses only rows that hold on that branch (always-rows + the options chosen);
  * every disjunction is split into ALL its options (poke sides: nopoke, m = 0..4; separation:
    the eight signed edge normals); every surviving single-square leaf pair is certified;
  * the boxes of each class partition the tilt domain (split children = the four exact quadrants;
    const types: each unordered tilt pair is covered once up to relabelling of the squares);
  * 'regime' boxes satisfy f1_lo + f2_lo > s + d (outside F <= D).
Usage: /opt/homebrew/bin/python3 verify_certs.py [--dir=certs|certs_full|certs_patch] CLASS [CLASS ...]
(certs_patch: the roots are the 'regime' boxes of the weak run named in the header; weak run +
patch together cover the class without the F <= D pruning.)
Prints per class: boxes by status, leaves checked, minimum certified margin; exit code 1 on failure.
"""
import sys
import os
import gzip
import json
from fractions import Fraction as Q

VV = Q(11689, 2500)
GAM = VV - 4
SS = Q(3937, 4000)
DD = VV - 4 * SS
QMAX = Q(41422, 100000)
R2HI = Q(141421357, 100000000)
assert R2HI ** 2 > 2 and QMAX ** 2 + 2 * QMAX - 1 > 0      # QMAX > sqrt2 - 1 = tan(22.5 deg)


class I:
    """closed rational interval"""
    __slots__ = ("l", "h")

    def __init__(self, l, h=None):
        self.l = Q(l)
        self.h = self.l if h is None else Q(h)
        if self.l > self.h:
            raise ValueError("bad interval")

    def __add__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(self.l + o.l, self.h + o.h)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.h, -self.l)

    def __sub__(self, o):
        o = o if isinstance(o, I) else I(o)
        return I(self.l - o.h, self.h - o.l)

    def __rsub__(self, o):
        return (o if isinstance(o, I) else I(o)) - self

    def __mul__(self, o):
        o = o if isinstance(o, I) else I(o)
        p = [self.l * o.l, self.l * o.h, self.h * o.l, self.h * o.h]
        return I(min(p), max(p))

    __rmul__ = __mul__

    def mag(self):
        return max(abs(self.l), abs(self.h))

    def absv(self):
        if self.l >= 0:
            return I(self.l, self.h)
        if self.h <= 0:
            return I(-self.h, -self.l)
        return I(0, self.mag())


def cosm(m):
    return (1 - m * m) / (1 + m * m)


def sinm(m):
    return 2 * m / (1 + m * m)


class Sq:
    """Tilt enclosure for sigma, m in [m0, m1] (0 <= m0 <= m1 <= 1):
    cos decreasing, |sin| increasing in m; width w = cos + |sin| unimodal with max sqrt2 at
    m = sqrt2 - 1 (m^2 + 2m - 1 = 0); f = w - gamma (w^2 - 1) is decreasing for w > 1/(2 gamma)."""

    def __init__(self, sigma, m0, m1):
        assert sigma in (1, -1) and 0 <= m0 <= m1 <= QMAX
        self.sg = sigma
        self.c = I(cosm(m1), cosm(m0))
        self.s = I(sinm(m0), sinm(m1))
        w0, w1 = cosm(m0) + sinm(m0), cosm(m1) + sinm(m1)
        lo = min(w0, w1)
        crosses = (m0 * m0 + 2 * m0 - 1 <= 0) and (m1 * m1 + 2 * m1 - 1 >= 0)
        hi = R2HI if crosses else max(w0, w1)
        assert lo >= 1 and 2 * GAM * lo > 1
        self.w = I(lo, hi)
        self.f = I(hi - GAM * (hi * hi - 1), lo - GAM * (lo * lo - 1))
        self.K = self.s * self.c
        sn = self.s if sigma > 0 else -self.s
        self.U = (self.c, sn)                 # edge direction u = (cos t, sin t)
        self.Vd = (-sn, self.c)               # v = (-sin t, cos t)

    def normal(self, name):
        u, v = self.U, self.Vd
        return {"u": u, "-u": (-u[0], -u[1]), "v": v, "-v": (-v[0], -v[1])}[name]


# outward normals of the two edges at the extreme vertex of each side, (lo, hi) = (lower, upper)
# for L/R, (left, right) for B/T; derived in JOINT_BUDGET.md sec. 2 (K)
POKE_NORMALS = {
    1: {"L": ("-u", "v"), "R": ("-v", "u"), "B": ("-u", "-v"), "T": ("v", "u")},
    -1: {"L": ("-v", "-u"), "R": ("u", "v"), "B": ("-v", "u"), "T": ("-u", "v")},
}


def geometry(cls):
    """Component boundaries per square and side: ('wall', value) or ('fix', value) or
    ('var', offset) meaning offset + a (a = kappa breakpoint a_2 in [d, s])."""
    if cls.startswith("const"):
        k, r = int(cls[5]), int(cls[6])
        xs = {"L": ("wall", Q(0)) if k == 0 else ("fix", k * SS),
              "R": ("wall", VV) if k == 3 else ("fix", (k + 1) * SS + DD)}
        sq = [dict(xs), dict(xs)]
        nv = 4
    else:
        r = int(cls[6])
        sq = [{"L": ("fix", SS), "R": ("var", SS)}, {"L": ("var", 2 * SS), "R": ("fix", 3 * SS + DD)}]
        nv = 5
    ys = {"B": ("wall", Q(0)) if r == 0 else ("fix", r * SS),
          "T": ("wall", VV) if r == 3 else ("fix", (r + 1) * SS + DD)}
    for g in sq:
        g.update(ys)
    return sq, nv, r


def var_box(cls, sqs):
    geo, nv, r = geometry(cls)
    box = {}
    for j in (0, 1):
        f = sqs[j].f.l
        for ax, (lk, rk) in (("x", ("L", "R")), ("y", ("B", "T"))):
            kl, vl = geo[j][lk]
            kr, vr = geo[j][rk]
            lo = vl if kl in ("wall", "fix") else vl + DD          # a >= d
            hi = vr if kr in ("wall", "fix") else vr + SS          # a <= s
            box[f"{ax}{j + 1}"] = (lo + f / 2, hi - f / 2)
    if nv == 5:
        box["a"] = (DD, SS)
    return box


class Lin:
    """affine form in centred variables with interval coefficients"""

    def __init__(self):
        self.co = {}
        self.k = I(0)

    def add(self, v, c):
        self.co[v] = self.co.get(v, I(0)) + c
        return self

    def const(self, c):
        self.k = self.k + c
        return self


def boundary(geo_side, zc):
    """value of the boundary as (constant interval at centre, variable or None)"""
    kind, val = geo_side
    if kind == "var":
        return I(val + zc["a"]), "a"
    return I(val), None


def row(name, cls, sqs, zc):
    """g(theta, zc + delta) as a Lin (g <= 0 is a necessary condition of R on its branch)."""
    geo, nv, r = geometry(cls)
    p = name.split()
    if p[0] == "sep":
        nm, sg = p[1][:2], p[1][2]
        j = int(nm[1]) - 1
        n = sqs[j].U if nm[0] == "u" else sqs[j].Vd
        o = sqs[1 - j]
        H = ((n[0] * o.U[0] + n[1] * o.U[1]).absv() + (n[0] * o.Vd[0] + n[1] * o.Vd[1]).absv()) * Q(1, 2)
        dx, dy = zc["x2"] - zc["x1"], zc["y2"] - zc["y1"]
        e = 1 if sg == "+" else -1
        # g = 1/2 + H - e n.(z2 - z1)
        L = Lin()
        L.add("x2", -e * n[0]).add("y2", -e * n[1]).add("x1", e * n[0]).add("y1", e * n[1])
        L.const(Q(1, 2) + H - e * (n[0] * dx + n[1] * dy))
        return L
    if p[0] == "pokesum":
        side = p[1]
        ax = "x" if side in "LR" else "y"
        K1, K2 = sqs[0].K, sqs[1].K
        B, bv = boundary(geo[0][side], zc)
        assert bv is None and geo[0][side] == geo[1][side] and geo[0][side][0] == "fix"
        L = Lin()
        tot = I(0) - GAM * K1 * K2
        for j, Ko in ((0, K2), (1, K1)):
            v = f"{ax}{j + 1}"
            hw = sqs[j].w * Q(1, 2)
            if side in "LB":      # p_j = B - z_j + w_j/2
                L.add(v, -Ko)
                tot = tot + Ko * (B - zc[v] + hw)
            else:                 # p_j = z_j + w_j/2 - B
                L.add(v, Ko)
                tot = tot + Ko * (zc[v] + hw - B)
        L.const(tot)
        return L
    j = int(p[0][1]) - 1
    sq = sqs[j]
    what, side = p[1], p[2]
    ax = "x" if side in "LR" else "y"
    oax = "y" if ax == "x" else "x"
    v, ov = f"{ax}{j + 1}", f"{oax}{j + 1}"
    lowside = side in "LB"
    hw, hf = sq.w * Q(1, 2), sq.f * Q(1, 2)
    L = Lin()
    if what == "wall":
        assert geo[j][side][0] == "wall"
        if lowside:     # w/2 - z <= 0
            return L.add(v, I(-1)).const(hw - zc[v])
        return L.add(v, I(1)).const(zc[v] + hw - VV)
    B, bvar = boundary(geo[j][side], zc)
    assert geo[j][side][0] != "wall"
    sgn = -1 if lowside else 1

    def dist(extra):
        """lowside: B + extra - z ; highside: z + extra - B"""
        Lx = Lin()
        if lowside:
            Lx.add(v, I(-1)).const(B + extra - zc[v])
            if bvar:
                Lx.add(bvar, I(1))
        else:
            Lx.add(v, I(1)).const(zc[v] + extra - B)
            if bvar:
                Lx.add(bvar, I(-1))
        return Lx

    if what == "fat":
        return dist(hf)
    if what == "nopoke":
        return dist(hw)
    assert what == "poke"
    if p[3] == "exists":
        # poke depth >= 0: lowside: z - w/2 - B <= 0 ; highside: B - z - w/2 <= 0
        # (the negative of the nopoke form dist(w/2))
        Lx = dist(hw)
        Ly = Lin()
        for key, c in Lx.co.items():
            Ly.add(key, -c)
        return Ly.const(-Lx.k)
    M = Q(int(p[3][2:]))
    tag = p[4]
    nname = POKE_NORMALS[sq.sg][side][0 if tag == "lo" else 1]
    n = sq.normal(nname)
    pt_other = M if tag == "lo" else M + GAM
    # g = 1/2 - n.(P - z), P = (B, pt_other) for L/R, (pt_other, B) for B/T
    nb, no = (n[0], n[1]) if ax == "x" else (n[1], n[0])
    L.add(v, nb).add(ov, no)
    if bvar:
        L.add(bvar, -nb)
    L.const(Q(1, 2) - nb * (B - zc[v]) - no * (pt_other - zc[ov]))
    return L


def check_leaf(F, allowed, cls, sqs, zc, h):
    """F: {row name: multiplier}.  Returns the certified positive margin (else raises)."""
    tot = Lin()
    for nm, y in F.items():
        y = Q(y)
        if y < 0:
            raise AssertionError("negative multiplier")
        if nm not in allowed:
            raise AssertionError(f"row {nm} not valid on this branch")
        g = row(nm, cls, sqs, zc)
        for key, c in g.co.items():
            tot.add(key, c * y)
        tot.const(g.k * y)
    lb = tot.k.l - sum(h[key] * c.mag() for key, c in tot.co.items())
    if not lb > 0:
        raise AssertionError(f"leaf not certified (lower bound {float(lb)})")
    return lb


def square_rows(cls, j):
    geo, nv, r = geometry(cls)
    Qn = f"Q{j + 1}"
    always, disj = [], []
    for side in ("L", "R", "B", "T"):
        if geo[j][side][0] == "wall":
            always.append(f"{Qn} wall {side}")
            continue
        always.append(f"{Qn} fat {side}")
        opts = [("nopoke", [f"{Qn} nopoke {side}"])]
        for M in range(5):
            opts.append((f"m={M}", [f"{Qn} poke {side} exists", f"{Qn} poke {side} m={M} lo",
                                    f"{Qn} poke {side} m={M} hi"]))
        disj.append((f"{Qn} {side}", opts))
    return always, disj


def walk_single(node, disj, idx, allowed, labels, leaves, ctx, stats):
    if node == "leaf":
        if idx != len(disj):
            raise AssertionError("premature leaf")
        leaves.append((labels, allowed))
        return
    if "F" in node:
        stats["min"] = min(stats["min"], check_leaf(node["F"], allowed, *ctx))
        stats["leaves"] += 1
        return
    dname, opts = disj[idx]
    if node["split"] != dname or len(node["ch"]) != len(opts):
        raise AssertionError("split does not match the disjunction " + dname)
    for (lab, rows), ch in zip(opts, node["ch"]):
        walk_single(ch, disj, idx + 1, allowed | set(rows), labels + [[dname, lab]], leaves, ctx, stats)


SEP = [f"{n}{s}" for n in ("u1", "v1", "u2", "v2") for s in "+-"]


def check_box(cls, rec, stats):
    s1, a0, a1, s2, b0, b1 = rec["b"]
    sqs = [Sq(s1, Q(a0), Q(a1)), Sq(s2, Q(b0), Q(b1))]
    if rec["st"] == "regime":
        if not sqs[0].f.l + sqs[1].f.l > SS + DD:
            raise AssertionError("regime claim false")
        return
    cert = rec["cert"]
    box = var_box(cls, sqs)
    if cert.get("empty_box"):
        if not any(lo > hi for lo, hi in box.values()):
            raise AssertionError("empty-box claim false")
        return
    if any(lo > hi for lo, hi in box.values()):
        return      # the class is empty on this box anyway
    zc = {k: (lo + hi) / 2 for k, (lo, hi) in box.items()}
    h = {k: (hi - lo) / 2 for k, (lo, hi) in box.items()}
    ctx = (cls, sqs, zc, h)
    leaves = []
    for j in (0, 1):
        always, disj = square_rows(cls, j)
        lv = []
        walk_single(cert["single"][j], disj, 0, set(always), [], lv, ctx, stats)
        leaves.append(lv)
    geo, nv, r = geometry(cls)
    ps = []
    if cls.startswith("const"):
        ps += [f"pokesum {sd}" for sd in ("L", "R") if geo[0][sd][0] != "wall"]
    ps += [f"pokesum {sd}" for sd in ("B", "T") if geo[0][sd][0] != "wall"]
    got = {}
    for e in cert["pairs"]:
        key = json.dumps(e["p"])
        if key in got:
            raise AssertionError("duplicate pair")
        got[key] = e
    for lab1, al1 in leaves[0]:
        for lab2, al2 in leaves[1]:
            e = got.pop(json.dumps([lab1, lab2]), None)
            if e is None:
                raise AssertionError("surviving leaf pair not certified")
            allowed = al1 | al2 | set(ps)
            if "F" in e:
                stats["min"] = min(stats["min"], check_leaf(e["F"], allowed, *ctx))
                stats["leaves"] += 1
            else:
                if len(e["sep"]) != 8:
                    raise AssertionError("separation disjunction incomplete")
                for lab, F in zip(SEP, e["sep"]):
                    stats["min"] = min(stats["min"], check_leaf(F, allowed | {f"sep {lab}"}, *ctx))
                    stats["leaves"] += 1
    if got:
        raise AssertionError("certificate for a non-existent leaf pair")


CERTDIR = "certs"


def verify(cls):
    """Two streaming passes (low memory): pass 1 reads only box keys, statuses and split children and
    checks that the records partition the tilt domain; pass 2 re-reads the file and checks every
    'inf' / 'regime' record."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CERTDIR, f"{cls}.jsonl.gz")
    light = {}
    header = None
    with gzip.open(path, "rt") as fh:
        for line in fh:
            d = json.loads(line)
            if "header" in d:
                header = d["header"]
                continue
            key = json.dumps(d["b"])
            if key in light:
                raise AssertionError("duplicate box record")
            light[key] = (d["st"], d.get("ch"))
    assert header and header["class"] == cls and Q(header["MMAX"]) == QMAX and Q(header["s"]) == SS
    N0 = header["N0"]
    grid = [QMAX * i / N0 for i in range(N0 + 1)]
    const = cls.startswith("const")
    roots = []
    if header.get("roots_from"):
        # patch mode: the roots are exactly the 'regime' boxes of the named weak run; together with
        # that run (verified separately) this covers the class without the F <= D pruning
        assert header["noregime"] is True
        with gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), header["roots_from"]), "rt") as fh:
            for line in fh:
                d = json.loads(line)
                if d.get("st") == "regime":
                    roots.append(d["b"])
        print(f"{cls}: patch mode, {len(roots)} roots = regime boxes of {header['roots_from']}")
    else:
      for s1 in (1, -1):
        for i1 in range(N0):
            for s2 in (1, -1):
                for i2 in range(N0):
                    if const and (-s1, i1) > (-s2, i2):
                        continue
                    roots.append([s1, str(grid[i1]), str(grid[i1 + 1]), s2, str(grid[i2]), str(grid[i2 + 1])])
    stats = {"leaves": 0, "min": Q(10 ** 9), "boxes": {}}
    todo = list(roots)
    reached = set()
    while todo:
        b = todo.pop()
        key = json.dumps(b)
        if key not in light:
            raise AssertionError(f"box {b} has no record")
        if key in reached:
            raise AssertionError("box reached twice")
        reached.add(key)
        st, ch = light[key]
        stats["boxes"][st] = stats["boxes"].get(st, 0) + 1
        if st == "split":
            s1, a0, a1, s2, b0, b1 = b
            am, bm = (Q(a0) + Q(a1)) / 2, (Q(b0) + Q(b1)) / 2
            want = [[s1, str(x0), str(x1), s2, str(y0), str(y1)]
                    for x0, x1 in ((Q(a0), am), (am, Q(a1))) for y0, y1 in ((Q(b0), bm), (bm, Q(b1)))]
            if sorted(map(json.dumps, ch)) != sorted(map(json.dumps, want)):
                raise AssertionError("split children are not the four quadrants")
            todo += want
        elif st not in ("inf", "regime"):
            stats.setdefault("uncovered", []).append(b)
    if len(reached) != len(light):
        raise AssertionError("records outside the box tree")
    del light
    checked = 0
    with gzip.open(path, "rt") as fh:
        for line in fh:
            d = json.loads(line)
            if "header" in d or d["st"] not in ("inf", "regime"):
                continue
            check_box(cls, d, stats)
            checked += 1
    assert checked == stats["boxes"].get("inf", 0) + stats["boxes"].get("regime", 0)
    return stats


if __name__ == "__main__":
    bad = False
    args = sys.argv[1:]
    if args and args[0].startswith("--dir="):
        CERTDIR = args[0][len("--dir="):]
        args = args[1:]
    for cls in args:
        try:
            st = verify(cls)
            unc = st.get("uncovered", [])
            print(f"{cls}: boxes {st['boxes']}, Farkas leaves verified {st['leaves']}, "
                  f"min margin {float(st['min']):.3e}, uncovered {len(unc)}",
                  "COMPLETE" if not unc else "INCOMPLETE")
            if unc:
                bad = True
        except AssertionError as e:
            print(f"{cls}: VERIFICATION FAILED: {e}")
            bad = True
    sys.exit(1 if bad else 0)
