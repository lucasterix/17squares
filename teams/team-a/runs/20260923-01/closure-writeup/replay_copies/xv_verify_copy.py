"""xv_verify.py -- adversary's OWN verifier of the joint-lp-decide tiling certificates.

Written by xaudit-joint-lp-decide.  Imports NOTHING from the producer (jlp.py, tile.py,
verify_certs.py, myR.py); it only READS the producer's certificate files (data).

Mathematical content (own derivation, see the structured audit output):
  square Q = {p : |u.(p-z)| <= 1/2, |v.(p-z)| <= 1/2}, u = (c, sg*a), v = (-sg*a, c),
  c = (1-m^2)/(1+m^2), a = 2m/(1+m^2), m in [m0, m1] subset [0, 1].
  w = c + a, K = a*c = (w^2 - 1)/2, f = w - gamma*(w^2 - 1).
Enclosures (own proofs):
  c decreasing, a increasing on [0,1];
  dw/dm = -2(m^2+2m-1)/(1+m^2)^2  => w increasing for m^2+2m-1 <= 0, decreasing after;
  K = (w^2-1)/2 is increasing in w; f is decreasing in w for w > 1/(2 gamma).
  Upper bound of sqrt2: SQ2HI = 1414213563/10^9 (SQ2HI^2 > 2 checked).
Rows g <= 0 (own derivation; names follow the certificate files):
  'Qj wall S'        container:           low side  w/2 - Z <= 0,     high side Z + w/2 - V <= 0
  'Qj fat S'         fat containment:     low side  B + f/2 - Z <= 0, high side Z + f/2 - B <= 0
  'Qj nopoke S'      p <= 0:              low side  B + w/2 - Z <= 0, high side Z + w/2 - B <= 0
  'Qj poke S exists' p >= 0:              low side  Z - w/2 - B <= 0, high side B - Z - w/2 <= 0
  'Qj poke S m=M lo|hi'  n.(P - z) >= 1/2 with P = (B, M | M+gamma) (L/R) or (M | M+gamma, B) (B/T),
                     n = outward normal of the edge at the extreme vertex bounding the chord at the
                     boundary from below (L/R) resp. from the left (B/T) for 'lo', the other for 'hi'.
                     The extreme vertex and the two normals are computed HERE from sign logic
                     (not from a table).
  'pokesum S'        K2 p1 + K1 p2 - gamma K1 K2 <= 0 (p_j the poke depth at the shared boundary)
  'sep nJe'          1/2 + (|n.u_o| + |n.v_o|)/2 - e n.(z2 - z1) <= 0, n = u_J or v_J.
Bound: each row is written g(theta, zc + delta) = sum_v C_v(theta) delta_v + E(theta) with E = g(theta, zc)
evaluated jointly by interval arithmetic (zc = centre of the variable box, |delta_v| <= h_v); for a leaf
with multipliers y_i >= 0:  sum_i y_i g_i >= sum_i y_i E_i.lo - sum_v h_v max|sum_i y_i C_iv| > 0 certifies.
(An earlier uncentred variant lost the correlation between E and C through the shared normal n and
was too weak; it was replaced, see the audit output.)
Variable box (own derivation): low side  Z >= Bmin + f_lo/2 (fix/var)  or  Z >= f_lo/2 (wall, as w >= f);
                               high side Z <= Bmax - f_lo/2 (fix/var)  or  Z <= V - f_lo/2 (wall);
switch: a in [d, s].
Structure checks: split children are the four exact quadrants and every reached box is 'inf' or
(weak run only) 'regime' with f1_lo + f2_lo > s + d (own f enclosure); roots cover the tilt domain
(switch: all ordered cell pairs; const: each unordered cell pair at least once); every single-square
split node splits an as-yet-unsplit disjunction of that square into ALL its six options in the
fixed option order; every certified leaf uses only rows valid on its branch; every pair of surviving
single-square leaves is certified (directly or by all eight separation options).

Usage: python3 xv_verify.py DIR CLASS [NPROC]
  DIR in certs | certs_full | certs_patch (relative to the producer directory, read-only)
Writes xv_results/DIR_CLASS.json (small summary).
"""
import sys
import os
import gzip
import json
import time
from fractions import Fraction as Fr
from multiprocessing import Pool

PROD = "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/joint-lp-decide"  # PATCHED by closure-writeup: absolute producer path
OUT = "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closure-writeup/replay_out"  # PATCHED by closure-writeup: output only into closure-writeup/replay_out

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
G = V - 4
MMAX = Fr(41422, 100000)
SQ2HI = Fr(1414213563, 10 ** 9)
assert SQ2HI * SQ2HI > 2
assert MMAX * MMAX + 2 * MMAX - 1 > 0          # MMAX > sqrt2 - 1
assert D == Fr(3693, 5000) and G == Fr(1689, 2500)
HALF = Fr(1, 2)


# ------------------------------------------------------------------ interval helpers (tuples)
def iadd(p, q):
    return (p[0] + q[0], p[1] + q[1])


def ineg(p):
    return (-p[1], -p[0])


def imul(p, q):
    xs = (p[0] * q[0], p[0] * q[1], p[1] * q[0], p[1] * q[1])
    return (min(xs), max(xs))


def iscal(k, p):
    k = Fr(k)
    return (k * p[0], k * p[1]) if k >= 0 else (k * p[1], k * p[0])


def iabs(p):
    if p[0] >= 0:
        return p
    if p[1] <= 0:
        return (-p[1], -p[0])
    return (Fr(0), max(-p[0], p[1]))


def pt(x):
    x = Fr(x)
    return (x, x)


# ------------------------------------------------------------------ tilt enclosure
def cm(m):
    return (1 - m * m) / (1 + m * m)


def am(m):
    return 2 * m / (1 + m * m)


def fw(w):
    return w - G * (w * w - 1)


class Tilt:
    def __init__(self, sg, m0, m1):
        m0, m1 = Fr(m0), Fr(m1)
        assert sg in (1, -1) and 0 <= m0 <= m1 <= MMAX <= 1
        self.sg = sg
        self.c = (cm(m1), cm(m0))
        self.a = (am(m0), am(m1))
        w0, w1 = cm(m0) + am(m0), cm(m1) + am(m1)
        if m1 * m1 + 2 * m1 - 1 <= 0:          # whole box left of the maximum: increasing
            wl, wh = w0, w1
        elif m0 * m0 + 2 * m0 - 1 >= 0:        # whole box right of the maximum: decreasing
            wl, wh = w1, w0
        else:
            wl, wh = min(w0, w1), SQ2HI
        assert 1 <= wl <= wh and 2 * G * wl > 1
        self.w = (wl, wh)
        self.K = ((wl * wl - 1) / 2, (wh * wh - 1) / 2)
        self.f = (fw(wh), fw(wl))
        sn = self.a if sg > 0 else ineg(self.a)
        self.u = (self.c, sn)
        self.v = (ineg(sn), self.c)

    def poke_normals(self, side):
        """(n_first, n_second): L/R -> (lower, upper) edge of the chord; B/T -> (left, right).
        Extreme vertex z + (e1 u + e2 v)/2; its edges have outward normals e1*u and e2*v.
        Offsets: x = (e1 c - e2 sg a)/2, y = (e1 sg a + e2 c)/2 (a > 0 whenever a poke exists)."""
        sg = self.sg
        e1, e2 = {"L": (-1, sg), "R": (1, -sg), "B": (-sg, -1), "T": (sg, 1)}[side]
        nu = (iscal(e1, self.u[0]), iscal(e1, self.u[1]))
        nv = (iscal(e2, self.v[0]), iscal(e2, self.v[1]))
        if side in "LR":
            s_u, s_v = e1 * sg, e2          # sign of the y-components (a, c > 0)
        else:
            s_u, s_v = e1, -e2 * sg         # sign of the x-components
        assert s_u == -s_v
        return (nu, nv) if s_u < 0 else (nv, nu)


# ------------------------------------------------------------------ class geometry
def geometry(cls):
    """per square: side -> ('wall', value) | ('fix', value) | ('var', offset)  (value = offset + a)"""
    r = int(cls[-1])
    if cls.startswith("const"):
        k = int(cls[5])
        xs = {"L": ("wall", Fr(0)) if k == 0 else ("fix", k * S),
              "R": ("wall", V) if k == 3 else ("fix", (k + 1) * S + D)}
        g = [dict(xs), dict(xs)]
    else:
        g = [{"L": ("fix", S), "R": ("var", S)}, {"L": ("var", 2 * S), "R": ("fix", 3 * S + D)}]
    ys = {"B": ("wall", Fr(0)) if r == 0 else ("fix", r * S),
          "T": ("wall", V) if r == 3 else ("fix", (r + 1) * S + D)}
    for x in g:
        x.update(ys)
    return g


def var_box(cls, T):
    geo = geometry(cls)
    box = {}
    for j in (0, 1):
        fl, wl = T[j].f[0], T[j].w[0]
        for ax, lo_s, hi_s in (("x", "L", "R"), ("y", "B", "T")):
            kl, vl = geo[j][lo_s]
            kh, vh = geo[j][hi_s]
            lo = fl / 2 if kl == "wall" else (vl + fl / 2 if kl == "fix" else vl + D + fl / 2)
            hi = V - fl / 2 if kh == "wall" else (vh - fl / 2 if kh == "fix" else vh + S - fl / 2)
            box[f"{ax}{j + 1}"] = (lo, hi)
    if cls.startswith("switch"):
        box["a"] = (D, S)
    return box


# ------------------------------------------------------------------ rows as centred affine forms
class Aff:
    """g(theta, zc + delta) = sum_v C_v(theta) delta_v + E(theta), with interval enclosures of
    the coefficients C_v and of E = g(theta, zc) over the tilt box (E evaluated jointly at zc)."""
    __slots__ = ("C", "E")

    def __init__(self):
        self.C = {}
        self.E = (Fr(0), Fr(0))

    def add(self, v, c):
        c = c if isinstance(c, tuple) else pt(c)
        self.C[v] = iadd(self.C[v], c) if v in self.C else c
        return self

    def const(self, e):
        e = e if isinstance(e, tuple) else pt(e)
        self.E = iadd(self.E, e)
        return self


def make_row(name, cls, T, zc):
    geo = geometry(cls)
    p = name.split()
    if p[0] == "sep":
        tag = p[1]
        j = int(tag[1]) - 1
        n = T[j].u if tag[0] == "u" else T[j].v
        e = {"+": 1, "-": -1}[tag[2]]
        o = T[1 - j]
        dot_u = iadd(imul(n[0], o.u[0]), imul(n[1], o.u[1]))
        dot_v = iadd(imul(n[0], o.v[0]), imul(n[1], o.v[1]))
        H = iscal(HALF, iadd(iabs(dot_u), iabs(dot_v)))
        dx, dy = zc["x2"] - zc["x1"], zc["y2"] - zc["y1"]
        # g = 1/2 + H - e n.(z2 - z1)
        A = Aff().const(iadd(pt(HALF), H))
        A.const(ineg(iscal(e, iadd(iscal(dx, n[0]), iscal(dy, n[1])))))
        A.add("x2", iscal(-e, n[0])).add("y2", iscal(-e, n[1]))
        A.add("x1", iscal(e, n[0])).add("y1", iscal(e, n[1]))
        return A
    if p[0] == "pokesum":
        side = p[1]
        assert geo[0][side] == geo[1][side] and geo[0][side][0] == "fix"
        B = geo[0][side][1]
        ax = "x" if side in "LR" else "y"
        low = side in "LB"
        K1, K2 = T[0].K, T[1].K
        A = Aff().const(ineg(iscal(G, imul(K1, K2))))
        for j, Ko in ((0, K2), (1, K1)):
            hw = iscal(HALF, T[j].w)
            zv = zc[f"{ax}{j + 1}"]
            if low:        # p_j = B + w_j/2 - Z_j
                A.add(f"{ax}{j + 1}", ineg(Ko))
                A.const(imul(Ko, iadd(pt(B - zv), hw)))
            else:          # p_j = Z_j + w_j/2 - B
                A.add(f"{ax}{j + 1}", Ko)
                A.const(imul(Ko, iadd(hw, pt(zv - B))))
        return A
    j = int(p[0][1]) - 1
    t = T[j]
    what, side = p[1], p[2]
    ax = "x" if side in "LR" else "y"
    oax = "y" if ax == "x" else "x"
    Z, O = f"{ax}{j + 1}", f"{oax}{j + 1}"
    low = side in "LB"
    kind, bval = geo[j][side]
    hw, hf = iscal(HALF, t.w), iscal(HALF, t.f)
    A = Aff()
    if what == "wall":
        assert kind == "wall"
        if low:
            return A.add(Z, -1).const(iadd(hw, pt(-zc[Z])))
        return A.add(Z, 1).const(iadd(hw, pt(zc[Z] - V)))
    assert kind in ("fix", "var")
    Bc = bval + (zc["a"] if kind == "var" else 0)       # boundary at the box centre

    def depth_form(extra, sign):
        """sign=+1: B + extra - Z (low) / Z + extra - B (high); sign=-1: the negation."""
        X = Aff()
        if low:
            X.add(Z, -1).const(iadd(pt(Bc - zc[Z]), extra))
            if kind == "var":
                X.add("a", 1)
        else:
            X.add(Z, 1).const(iadd(extra, pt(zc[Z] - Bc)))
            if kind == "var":
                X.add("a", -1)
        if sign < 0:
            Y = Aff()
            for v, c in X.C.items():
                Y.add(v, ineg(c))
            Y.const(ineg(X.E))
            return Y
        return X

    if what == "fat":
        return depth_form(hf, 1)
    if what == "nopoke":
        return depth_form(hw, 1)
    assert what == "poke"
    if p[3] == "exists":
        return depth_form(hw, -1)
    assert p[3].startswith("m=") and p[4] in ("lo", "hi")
    M = int(p[3][2:])
    assert 0 <= M <= 4
    n1, n2 = t.poke_normals(side)
    n = n1 if p[4] == "lo" else n2
    other = Fr(M) if p[4] == "lo" else M + G
    # g = 1/2 - n.(P - z),  P = (B, other) for L/R, (other, B) for B/T
    nb, no = (n[0], n[1]) if ax == "x" else (n[1], n[0])
    A.add(Z, nb).add(O, no)
    if kind == "var":
        A.add("a", ineg(nb))
    A.const(iadd(pt(HALF), ineg(iadd(iscal(Bc - zc[Z], nb), iscal(other - zc[O], no)))))
    return A


class Box:
    def __init__(self, cls, T):
        self.cls, self.T = cls, T
        self.vb = var_box(cls, T)
        self.zc = {k: (lo + hi) / 2 for k, (lo, hi) in self.vb.items()}
        self.h = {k: (hi - lo) / 2 for k, (lo, hi) in self.vb.items()}
        self.memo = {}

    def row(self, name):
        r = self.memo.get(name)
        if r is None:
            r = make_row(name, self.cls, self.T, self.zc)
            self.memo[name] = r
        return r

    def bound(self, F, allowed):
        E = Fr(0)
        C = {}
        for nm, y in F.items():
            y = Fr(y)
            if y < 0:
                raise AssertionError("negative multiplier")
            if nm not in allowed:
                raise AssertionError(f"row '{nm}' not valid on this branch")
            if y == 0:
                continue
            A = self.row(nm)
            E += y * A.E[0]
            for v, c in A.C.items():
                if v in C:
                    q = C[v]
                    C[v] = (q[0] + y * c[0], q[1] + y * c[1])
                else:
                    C[v] = (y * c[0], y * c[1])
        return E - sum(self.h[v] * max(-c[0], c[1], c[0], -c[1]) for v, c in C.items())


# ------------------------------------------------------------------ branch structure
OPTS = ["nopoke"] + [f"m={M}" for M in range(5)]


def square_rows(cls, j):
    geo = geometry(cls)
    q = f"Q{j + 1}"
    always, disj = set(), {}
    for side in "LRBT":
        if geo[j][side][0] == "wall":
            always.add(f"{q} wall {side}")
        else:
            always.add(f"{q} fat {side}")
            opts = [{f"{q} nopoke {side}"}]
            for M in range(5):
                opts.append({f"{q} poke {side} exists", f"{q} poke {side} m={M} lo",
                             f"{q} poke {side} m={M} hi"})
            disj[f"{q} {side}"] = opts
    return always, disj


def walk(node, disj, done, allowed, labels, out, bx, st):
    if node == "leaf":
        out.append((tuple(labels), allowed, len(done) == len(disj)))
        return
    if "F" in node:
        b = bx.bound(node["F"], allowed)
        if not b > 0:
            raise AssertionError(f"single leaf not certified: {float(b)}")
        st["leaves"] += 1
        st["min"] = min(st["min"], b)
        return
    dn = node["split"]
    if dn not in disj or dn in done:
        raise AssertionError(f"bad split {dn}")
    if len(node["ch"]) != 6:
        raise AssertionError("split with a missing option")
    for lab, rows, ch in zip(OPTS, disj[dn], node["ch"]):
        walk(ch, disj, done | {dn}, allowed | rows, labels + [(dn, lab)], out, bx, st)


SEPS = [f"sep {n}{e}" for n in ("u1", "v1", "u2", "v2") for e in "+-"]


def check_record(cls, rec, weak, st):
    s1, a0, a1, s2, b0, b1 = rec["b"]
    T = (Tilt(s1, a0, a1), Tilt(s2, b0, b1))
    if rec["st"] == "regime":
        if not weak:
            raise AssertionError("regime record in a no-pruning run")
        if not T[0].f[0] + T[1].f[0] > S + D:
            raise AssertionError("regime claim false")
        st["regime_ok"] += 1
        return
    assert rec["st"] == "inf"
    bx = Box(cls, T)
    if any(lo > hi for lo, hi in bx.vb.values()):
        st["empty_varbox"] += 1          # class empty on this tilt box (own var box)
        return
    cert = rec["cert"]
    if cert.get("empty_box"):
        raise AssertionError("producer claims empty var box but own var box is nonempty")
    geo = geometry(cls)
    leaves = []
    for j in (0, 1):
        always, disj = square_rows(cls, j)
        lv = []
        walk(cert["single"][j], disj, frozenset(), frozenset(always), [], lv, bx, st)
        leaves.append(lv)
        st["partial_depth_leaves"] += sum(1 for x in lv if not x[2])
    ps = set()
    for sd in "LRBT":
        if geo[0][sd] == geo[1][sd] and geo[0][sd][0] == "fix":
            ps.add(f"pokesum {sd}")
    pairs = {}
    for e in cert["pairs"]:
        key = (tuple(tuple(x) for x in e["p"][0]), tuple(tuple(x) for x in e["p"][1]))
        if key in pairs:
            raise AssertionError("duplicate pair entry")
        pairs[key] = e
    for l1, al1, _ in leaves[0]:
        for l2, al2, _ in leaves[1]:
            e = pairs.pop((l1, l2), None)
            if e is None:
                raise AssertionError("surviving pair without certificate")
            allowed = al1 | al2 | ps
            if "F" in e:
                b = bx.bound(e["F"], allowed)
                if not b > 0:
                    raise AssertionError(f"pair leaf not certified: {float(b)}")
                st["leaves"] += 1
                st["min"] = min(st["min"], b)
            else:
                if len(e["sep"]) != 8:
                    raise AssertionError("separation disjunction incomplete")
                for sp, F in zip(SEPS, e["sep"]):
                    b = bx.bound(F, allowed | {sp})
                    if not b > 0:
                        raise AssertionError(f"sep leaf not certified: {float(b)}")
                    st["leaves"] += 1
                    st["min"] = min(st["min"], b)
    st["extra_pairs"] += len(pairs)
    st["boxes_checked"] += 1


def path_of(d, cls):
    return os.path.join(PROD, d, f"{cls}.jsonl.gz")


def worker(args):
    d, cls, weak, P, i = args
    st = {"leaves": 0, "min": Fr(10 ** 9), "regime_ok": 0, "empty_varbox": 0, "boxes_checked": 0,
          "partial_depth_leaves": 0, "extra_pairs": 0, "fail": None}
    idx = -1
    with gzip.open(path_of(d, cls), "rt") as fh:
        for line in fh:
            if line.startswith('{"header"'):
                continue
            if '"st": "inf"' not in line and '"st": "regime"' not in line:
                continue
            idx += 1
            if idx % P != i:
                continue
            rec = json.loads(line)
            try:
                check_record(cls, rec, weak, st)
            except AssertionError as ex:
                st["fail"] = f"{rec['b']}: {ex}"
                break
    st["min"] = str(st["min"])
    return st


def structure(d, cls):
    """partition check (single process)"""
    light, header = {}, None
    with gzip.open(path_of(d, cls), "rt") as fh:
        for line in fh:
            rec = json.loads(line) if ('"st": "split"' in line or line.startswith('{"header"')) else None
            if rec is None:
                # cheap parse of box and status only
                b = json.loads(line[:line.index(', "st"')] + "}")["b"]
                stt = line.split('"st": "', 1)[1].split('"', 1)[0]
                ch = None
            elif "header" in rec:
                header = rec["header"]
                continue
            else:
                b, stt, ch = rec["b"], rec["st"], rec["ch"]
            key = tuple(b)
            if key in light:
                raise AssertionError("duplicate record")
            light[key] = (stt, ch)
    assert header["class"] == cls and Fr(header["MMAX"]) == MMAX and Fr(header["s"]) == S
    assert Fr(header["V"]) == V
    N0 = header["N0"]
    grid = [MMAX * i / N0 for i in range(N0 + 1)]
    cells = [(sg, i) for sg in (1, -1) for i in range(N0)]
    patch = bool(header.get("roots_from"))
    if patch:
        roots = []
        with gzip.open(os.path.join(PROD, header["roots_from"]), "rt") as fh:
            for line in fh:
                if '"st": "regime"' in line:
                    roots.append(tuple(json.loads(line)["b"]))
    else:
        rootset = set()
        for c1 in cells:
            for c2 in cells:
                bb = (c1[0], str(grid[c1[1]]), str(grid[c1[1] + 1]), c2[0], str(grid[c2[1]]), str(grid[c2[1] + 1]))
                if bb in light:
                    rootset.add(bb)
                else:
                    sw = (c2[0], str(grid[c2[1]]), str(grid[c2[1] + 1]), c1[0], str(grid[c1[1]]), str(grid[c1[1] + 1]))
                    if cls.startswith("switch") or sw not in light:
                        raise AssertionError(f"cell pair {c1},{c2} not covered")
        roots = sorted(rootset)
    counts, uncovered = {}, []
    seen = set()
    todo = list(roots)
    while todo:
        b = todo.pop()
        if b in seen:
            continue           # a box reached twice is harmless for coverage (counted once)
        seen.add(b)
        if b not in light:
            raise AssertionError(f"no record for {b}")
        stt, ch = light[b]
        counts[stt] = counts.get(stt, 0) + 1
        if stt == "split":
            s1, a0, a1, s2, b0, b1 = b
            am_, bm_ = (Fr(a0) + Fr(a1)) / 2, (Fr(b0) + Fr(b1)) / 2
            want = {(s1, str(x0), str(x1), s2, str(y0), str(y1))
                    for x0, x1 in ((Fr(a0), am_), (am_, Fr(a1))) for y0, y1 in ((Fr(b0), bm_), (bm_, Fr(b1)))}
            if {tuple(c) for c in ch} != want:
                raise AssertionError("split children are not the four quadrants")
            todo += sorted(want)
        elif stt not in ("inf", "regime"):
            uncovered.append(b)
    return header, counts, uncovered, len(roots), len(light) - len(seen)


def main():
    d, cls = sys.argv[1], sys.argv[2]
    P = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    t0 = time.time()
    header, counts, unc, nroots, unreached = structure(d, cls)
    weak = not header.get("noregime")
    print(f"{d}/{cls}: roots {nroots}, reached {counts}, uncovered {len(unc)}, unreached records {unreached}"
          f", weak={weak}, structure {time.time() - t0:.0f}s", flush=True)
    with Pool(P) as pool:
        res = pool.map(worker, [(d, cls, weak, P, i) for i in range(P)])
    tot = {"leaves": sum(r["leaves"] for r in res), "min": str(min(Fr(r["min"]) for r in res)),
           "regime_ok": sum(r["regime_ok"] for r in res), "empty_varbox": sum(r["empty_varbox"] for r in res),
           "boxes_checked": sum(r["boxes_checked"] for r in res),
           "partial_depth_leaves": sum(r["partial_depth_leaves"] for r in res),
           "extra_pairs": sum(r["extra_pairs"] for r in res),
           "fail": [r["fail"] for r in res if r["fail"]]}
    n_expected = counts.get("inf", 0) + counts.get("regime", 0)
    n_done = tot["regime_ok"] + tot["empty_varbox"] + tot["boxes_checked"]
    ok = (not tot["fail"]) and n_done == n_expected and not unc
    verdict = "COMPLETE" if ok else ("INCOMPLETE (uncovered boxes)" if (not tot["fail"] and n_done == n_expected) else "FAILED")
    summary = {"dir": d, "class": cls, "roots": nroots, "reached": counts, "uncovered": len(unc),
               "unreached_records": unreached, "records_checked": n_done, "records_expected": n_expected,
               "farkas_leaves": tot["leaves"], "min_bound": float(Fr(tot["min"])),
               "regime_ok": tot["regime_ok"], "empty_varbox": tot["empty_varbox"],
               "partial_depth_leaves": tot["partial_depth_leaves"], "extra_pairs": tot["extra_pairs"],
               "failures": tot["fail"][:5], "verdict": verdict, "secs": round(time.time() - t0)}
    os.makedirs(OUT, exist_ok=True)
    json.dump(summary, open(os.path.join(OUT, f"{d}_{cls}.json"), "w"), indent=1)
    print(json.dumps(summary), flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
