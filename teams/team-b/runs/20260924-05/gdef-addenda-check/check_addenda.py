#!/usr/bin/env python3
"""gdef-addenda-check: independent exact controls for the gdef-audit addenda
S', BA, BJ, NE, LB, CAP, E_r, the traps P1, P2, PB, DC and master finding
GDEF-ENDPOINT-01 (queue task B-20260924-008 rev 2, Team B run 20260924-05).

Own code: it does NOT import or execute check_gdef.py.  Python 3.12 standard
library only, exact Fractions/integers, explicit raises on every failure.
Inputs are read read-only with `git show <PIN>:<path>`.

Replay from the repository root:
    python teams/team-b/runs/20260924-05/gdef-addenda-check/check_addenda.py
Expected last line:  GDEF ADDENDA CHECKS PASS
Randomised parts use a fixed seed; they are sanity checks, not proofs.
"""
import hashlib
import json
import random
import subprocess
import sys
from fractions import Fraction as F
from math import floor, isqrt
from pathlib import Path

PIN = "a6562315ede5cc21e7a5a4bc923272232bc45d1d"   # gdef-audit producer commit
ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
AUDIT = "teams/team-b/runs/20260924-05/gdef-audit/AUDIT.md"
CHK = "teams/team-b/runs/20260924-05/gdef-audit/check_gdef.py"
DRAFT = "research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex"
WIT = "teams/team-b/runs/20260923-01/h16w/controls/"
E1V = "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"
SHA = {
    AUDIT: "1525f63d1866d21705ee1225edc7c265f5f6e5718fde4d7fff3a4dd6f2ffedd7",
    CHK: "820fea854ab7d7d4cc71f724a2e7f447abe2eb86c713982bbf127d9e1c3928a5",
    DRAFT: "0541c8da6d0cdefe007a899fd38f3ff5f32d3e4e4a2087d09675a2b2c7ba3694",
}


class CheckFailure(Exception):
    pass


def req(cond, msg):
    if not cond:
        raise CheckFailure(msg)


LOG = []


def log(msg):
    LOG.append(msg)
    print(msg, flush=True)


def git_bytes(path):
    r = subprocess.run(["git", "show", f"{PIN}:{path}"], cwd=ROOT, capture_output=True)
    req(r.returncode == 0, f"git show failed for {path}")
    return r.stdout


# ------------------------------------------------------------------ constants
V = F(11689, 2500)
W1 = F(21, 20)
A = F(799, 800)
ELL = F(379, 400)
DELTA = 2 * A + 3 * ELL - V
AX, BX = V - A - 3 * ELL, A          # tight offset range Omega_x
AY, BY = V - 4, F(1)                 # loose offset range Omega_y
HALF = F(1, 2)
H1 = F(25677, 10 ** 6)


def lw(w):
    return 1 + w - w * w


def Aw(w):
    return (w + lw(w)) / 2


def T(k):
    return (V - A - (4 - k) * ELL, A + (k - 1) * ELL)


def B(k):
    return (V - 5 + k, F(k))


def inside(v, iv):
    return iv[0] < v < iv[1]


def cs_of(h):
    d = 1 + h * h
    return (1 - h * h) / d, 2 * h / d


def width_h(h):
    return (1 - h * h + 2 * abs(h)) / (1 + h * h)


def check_constants():
    req(DELTA == F(411, 2500), "delta")
    req(0 < DELTA < ELL <= 1 and 0 < 5 - V < 1, "delta/ell/V ranges")
    req(lw(W1) == ELL and Aw(W1) == A, "ell(w1), A(w1)")
    req(T(1) == (AX, BX) and B(1) == (AY, BY), "offset ranges")
    for k in range(1, 5):
        req(T(k)[1] - T(k)[0] == DELTA and B(k)[1] - B(k)[0] == 5 - V, "range lengths")
        req(B(k)[0] <= T(k)[0] and T(k)[1] <= B(k)[1], "T_k subset B_k")
        if k < 4:
            req(T(k)[1] < T(k + 1)[0] and B(k)[1] < B(k + 1)[0], "ranges ordered/disjoint")
    # h1: w(h1) >= w1 and h1 < sqrt2 - 1  <=>  (h1+1)^2 < 2
    req(width_h(H1) >= W1 and (H1 + 1) ** 2 < 2, "h1")
    req(width_h(H1 + F(1, 10 ** 6)) > W1, "h1 margin sanity")
    log(f"[1] constants: A=799/800, ell=379/400, delta=411/2500, ell(w1)=ell, A(w1)=A, T_k/B_k ordered, "
        f"T_k in B_k; h1=25677/10^6 < sqrt2-1 with w(h1)-w1 = {width_h(H1) - W1} > 0: OK")


# ------------------------------------------------------------ geometry model
def strip(coef, const):
    """{t : |coef*t + const| < 1/2} as (lo, hi); None bounds mean unbounded; returns 'empty'."""
    if coef == 0:
        return (None, None) if abs(const) < HALF else "empty"
    a, b = (-HALF - const) / coef, (HALF - const) / coef
    return (min(a, b), max(a, b))


def meet(*ivs):
    lo, hi = None, None
    for iv in ivs:
        if iv == "empty":
            return None
        if iv[0] is not None:
            lo = iv[0] if lo is None else max(lo, iv[0])
        if iv[1] is not None:
            hi = iv[1] if hi is None else min(hi, iv[1])
    req(lo is not None and hi is not None, "unbounded chord")
    return (lo, hi) if lo < hi else None


class Sq:
    """Closed unit square with centre (cx, cy) and normals u=(c,s), u'=(-s,c)."""

    def __init__(self, cx, cy, c, s):
        req(c * c + s * s == 1, "square normal not unit")
        self.cx, self.cy, self.c, self.s = cx, cy, c, s
        self.w = abs(c) + abs(s)

    def uv(self, P):
        dx, dy = P[0] - self.cx, P[1] - self.cy
        return dx * self.c + dy * self.s, -dx * self.s + dy * self.c

    def interior(self, P):
        a, b = self.uv(P)
        return abs(a) < HALF and abs(b) < HALF

    def closed(self, P):
        a, b = self.uv(P)
        return abs(a) <= HALF and abs(b) <= HALF

    def vchord(self, xi):
        """open interval of y with (xi, y) in the interior, or None"""
        dx = xi - self.cx
        return meet(strip(self.s, dx * self.c - self.cy * self.s),
                    strip(self.c, -dx * self.s - self.cy * self.c))

    def hchord(self, eta):
        dy = eta - self.cy
        return meet(strip(self.c, dy * self.s - self.cx * self.c),
                    strip(-self.s, dy * self.c + self.cx * self.s))

    def win_x(self):
        return (self.cx - lw(self.w) / 2, self.cx + lw(self.w) / 2)

    def win_y(self):
        return (self.cy - lw(self.w) / 2, self.cy + lw(self.w) / 2)

    def vertices(self):
        c, s = self.c, self.s
        return [(self.cx + e * c / 2 - f * s / 2, self.cy + e * s / 2 + f * c / 2)
                for e in (-1, 1) for f in (-1, 1)]

    def normals(self):
        return [(self.c, self.s), (-self.s, self.c)]

    def dist2(self, P):
        a, b = self.uv(P)
        da, db = max(abs(a) - HALF, F(0)), max(abs(b) - HALF, F(0))
        return da * da + db * db


def sq_interiors_disjoint(p, q):
    for n in p.normals() + q.normals():
        a = [v[0] * n[0] + v[1] * n[1] for v in p.vertices()]
        b = [v[0] * n[0] + v[1] * n[1] for v in q.vertices()]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False


def exact_or_inner_sqrt(q):
    """(root, exact): exact rational root, or a rational lower bound (inner chord, sound for CAP)."""
    n, d = q.numerator, q.denominator
    rn, rd = isqrt(n), isqrt(d)
    if rn * rn == n and rd * rd == d:
        return F(rn, rd), True
    scale = 10 ** 12
    lo = F(isqrt(n * d * scale * scale), d * scale)   # <= sqrt(n/d)
    req(lo * lo <= q, "inner sqrt")
    return lo, False


class Disk:
    def __init__(self, cx, cy, r):
        self.cx, self.cy, self.r = cx, cy, r

    def interior(self, P):
        return (P[0] - self.cx) ** 2 + (P[1] - self.cy) ** 2 < self.r ** 2

    def _chord(self, t, ct, cu):
        h2 = self.r ** 2 - (t - ct) ** 2
        if h2 <= 0:
            return None, True
        h, ex = exact_or_inner_sqrt(h2)
        return (cu - h, cu + h), ex

    def vchord(self, xi):
        return self._chord(xi, self.cx, self.cy)

    def hchord(self, eta):
        return self._chord(eta, self.cy, self.cx)


class Config:
    def __init__(self, name, narrow, ocomp, r):
        self.name, self.narrow, self.O, self.r = name, list(narrow), list(ocomp), r
        req(len(self.narrow) == 16 - r, f"{name}: 16-r narrow squares")
        allsq = self.narrow + [o for o in self.O if isinstance(o, Sq)]
        for q in self.narrow:
            req(q.w <= W1, f"{name}: narrow width")
        for q in allsq:
            for (x, y) in q.vertices():
                req(0 <= x <= V and 0 <= y <= V, f"{name}: square not in [0,V]^2")
        for i in range(len(allsq)):
            for j in range(i + 1, len(allsq)):
                req(sq_interiors_disjoint(allsq[i], allsq[j]), f"{name}: square interiors overlap")
        for d in self.O:
            if isinstance(d, Disk):
                for q in self.narrow:
                    req(q.dist2((d.cx, d.cy)) >= d.r ** 2, f"{name}: disk meets a narrow interior")

    def in_O(self, P):
        return any(o.interior(P) for o in self.O)

    def narrow_at(self, P):
        return [i for i, q in enumerate(self.narrow) if q.interior(P)]

    def n_line(self, xi, vertical=True):
        cnt = 0
        for q in self.narrow:
            win = q.win_x() if vertical else q.win_y()
            if inside(xi, win):
                ch = q.vchord(xi) if vertical else q.hchord(xi)
                req(ch is not None and ch[1] - ch[0] >= 1, f"{self.name}: long chord < 1 inside window")
                req(0 <= ch[0] and ch[1] <= V, "chord outside (0,V)")
                cnt += 1
        req(cnt <= 4, "n <= 4")
        return cnt

    def O_chords(self, xi, vertical=True):
        ivs, exact = [], True
        for o in self.O:
            if isinstance(o, Disk):
                iv, ex = o.vchord(xi) if vertical else o.hchord(xi)
                exact = exact and ex
            else:
                iv = o.vchord(xi) if vertical else o.hchord(xi)
            if iv is not None:
                ivs.append(iv)
        return ivs, exact

    def cap(self, xi, vertical=True):
        ivs, exact = self.O_chords(xi, vertical)
        return capacity(ivs), exact


def capacity(ivs):
    """sum over components K of (0,V) minus the union of the open intervals of floor|K|"""
    cl = sorted((max(a, F(0)), min(b, V)) for a, b in ivs if min(b, V) > max(a, F(0)))
    comps, cur = [], F(0)
    for a, b in cl:
        if a >= cur:
            comps.append(a - cur)
        cur = max(cur, b)
    comps.append(V - cur)
    return sum(floor(c) for c in comps)


# ------------------------------------------------------------ grid model
TIGHT = (ELL, AX, BX, T)
LOOSE = (F(1), AY, BY, B)


def specs(fam):
    return (TIGHT, LOOSE) if fam == "TL" else (LOOSE, TIGHT)


def index_of(v, spec):
    ks = [k for k in range(1, 5) if inside(v, spec[3](k))]
    req(len(ks) <= 1, "ranges not disjoint")
    return ks[0] if ks else None


def label(P, fam):
    sx, sy = specs(fam)
    return index_of(P[0], sx), index_of(P[1], sy)


def ord_ok(k, k2, o, o2):
    return (k < k2 and o > o2) or (k > k2 and o < o2) or (k == k2 and o == o2)


def offsets(P, lab, fam):
    sx, sy = specs(fam)
    return P[0] - (lab[0] - 1) * sx[0], P[1] - (lab[1] - 1) * sy[0]


def joint(pts, fam):
    """pts: list of (P, label).  Joint compatibility (the draft's lemma: pairwise conditions)."""
    sx, sy = specs(fam)
    offs = []
    for P, lab in pts:
        o = offsets(P, lab, fam)
        if not (sx[1] < o[0] < sx[2] and sy[1] < o[1] < sy[2]):
            return False
        offs.append((lab, o))
    for i in range(len(offs)):
        for j in range(i + 1, len(offs)):
            (l1, o1), (l2, o2) = offs[i], offs[j]
            if not (ord_ok(l1[0], l2[0], o1[0], o2[0]) and ord_ok(l1[1], l2[1], o1[1], o2[1])):
                return False
    return True


def complete(spec, lo, hi):
    """strictly decreasing offsets o_1..o_4 in (lo,hi) extending the dict spec {index: offset}"""
    vals = [spec.get(k) for k in range(1, 5)]
    out = list(vals)
    k = 0
    while k < 4:
        if out[k] is not None:
            k += 1
            continue
        j = k
        while j < 4 and out[j] is None:
            j += 1
        up = out[k - 1] if k > 0 else hi
        dn = out[j] if j < 4 else lo
        req(up > dn, "completion impossible")
        n = j - k
        for i in range(n):
            out[k + i] = up - (up - dn) * (i + 1) / (n + 1)
        k = j
    for i in range(4):
        req(lo < out[i] < hi, "completed offset out of range")
        if i < 3:
            req(out[i] > out[i + 1], "completed offsets not strictly decreasing")
    return out


def is_quad(vals, aend, gap):
    return (all(0 < v < V for v in vals) and all(vals[i] < vals[i + 1] for i in range(3))
            and vals[0] < aend and vals[3] > V - aend
            and all(vals[i + 1] - vals[i] < gap for i in range(3)))


def grid_from(pts, fam):
    """complete jointly compatible labelled points to a grid; verify the quadruple definitions."""
    req(joint(pts, fam), "grid_from: not jointly compatible")
    sx, sy = specs(fam)
    xs_spec, ys_spec = {}, {}
    for P, lab in pts:
        o = offsets(P, lab, fam)
        xs_spec[lab[0]] = o[0]
        ys_spec[lab[1]] = o[1]
    xo = complete(xs_spec, sx[1], sx[2])
    yo = complete(ys_spec, sy[1], sy[2])
    xs = [xo[k] + k * sx[0] for k in range(4)]
    ys = [yo[k] + k * sy[0] for k in range(4)]
    return check_grid(xs, ys, fam)


def check_grid(xs, ys, fam):
    tx, ty = (xs, ys) if fam == "TL" else (ys, xs)
    req(is_quad(tx, A, ELL) and is_quad(ty, F(1), F(1)), "not a grid of the family")
    return xs, ys


def grid_points(xs, ys):
    return {(k + 1, m + 1): (xs[k], ys[m]) for k in range(4) for m in range(4)}


def random_offsets(rng, lo, hi, den=10 ** 6):
    while True:
        vals = sorted({F(rng.randint(1, den - 1), den) * (hi - lo) + lo for _ in range(4)}, reverse=True)
        if len(vals) == 4:
            return vals


def random_grid(rng, fam):
    sx, sy = specs(fam)
    xo, yo = random_offsets(rng, sx[1], sx[2]), random_offsets(rng, sy[1], sy[2])
    return check_grid([xo[k] + k * sx[0] for k in range(4)], [yo[k] + k * sy[0] for k in range(4)], fam)


def grid_audit(cfg, xs, ys, stats):
    """Lemma 1, the point deficit, BJ (when saturated) on one grid of the configuration."""
    pts = grid_points(xs, ys)
    nO = sum(1 for P in pts.values() if cfg.in_O(P))
    req(nO <= cfg.r, f"{cfg.name}: grid with {nO} > r points of O")
    hits = {i: [] for i in range(len(cfg.narrow))}
    for lab, P in pts.items():
        at = cfg.narrow_at(P)
        req(len(at) <= 1, "point in two interiors")
        req(not (at and cfg.in_O(P)), "point in O and in a narrow interior")
        for i in at:
            hits[i].append(lab)
    req(all(hits[i] for i in hits), f"{cfg.name}: Lemma 1 fails (narrow interior without grid point)")
    if nO == cfg.r:     # BJ: bijection between non-O points and narrow interiors
        req(all(len(hits[i]) == 1 for i in hits), f"{cfg.name}: BJ fails")
        req(sum(len(v) for v in hits.values()) == 16 - cfg.r, f"{cfg.name}: BJ count")
        stats["bj"] += 1
    stats["grids"] += 1
    return nO


def line_audit(cfg, quad, vertical, stats):
    """n <= cap <= 4, sum of deficits <= r, LB when saturated (one tight quadruple)."""
    ns = []
    for xi in quad:
        n = cfg.n_line(xi, vertical)
        c, _ = cfg.cap(xi, vertical)
        req(n <= c <= 4, f"{cfg.name}: CAP violated (n={n}, cap={c})")
        ns.append(n)
    dsum = sum(4 - n for n in ns)
    req(dsum <= cfg.r, f"{cfg.name}: line deficit {dsum} > r")
    if dsum == cfg.r:   # LB: each narrow window contains exactly one entry
        for q in cfg.narrow:
            win = q.win_x() if vertical else q.win_y()
            req(sum(1 for xi in quad if inside(xi, win)) == 1, f"{cfg.name}: LB fails")
        stats["lb"] += 1
    stats["lines"] += 1
    return ns


# ------------------------------------------------------------ inputs
def load_inputs():
    for p, h in SHA.items():
        got = hashlib.sha256(git_bytes(p)).hexdigest()
        req(got == h, f"sha256 mismatch for {p}: {got}")
    log(f"[0] pinned objects at {PIN[:8]}: AUDIT.md 1525f63d..., check_gdef.py 820fea85..., "
        f"DEFICIT_SATURATION.tex 0541c8da... (sha256 of committed bytes): OK")


def load_witness(fname):
    d = json.loads(git_bytes(WIT + fname).decode("utf-8"))
    sqs = [Sq(F(s["x"]), F(s["y"]), F(s["cos"]), F(s["sin"])) for s in d["squares"]]
    disks = [Disk(F(t["x"]), F(t["y"]), F(t["r"])) for t in d["disks"]]
    req(F(d["L"]) <= V, "witness side")
    return sqs, disks


def witnesses():
    sq, dk = load_witness("witness_C_14sq_3disks_L23_5.json")
    C = Config("C", sq, dk, 2)
    sqA, dkA = load_witness("witness_A_15sq_2disks_L467_100.json")
    WA = Config("A", sqA, dkA, 1)
    sqB, dkB = load_witness("witness_B_15sq_2disks_L467_100.json")
    WB = Config("B", sqB, dkB, 1)
    Q = [q for q in sqA if (q.cx, q.cy) == (F(417, 100), F(417, 100))]
    req(len(Q) == 1, "Q")
    AmQ = Config("A-Q", [q for q in sqA if q is not Q[0]], dkA + Q, 2)
    return C, WA, WB, AmQ


# ------------------------------------------------------------ [2] GDEF-ENDPOINT-01
def chord_len(h, v):
    c, s = cs_of(h)
    ch = Sq(F(0), F(0), c, s).vchord(v)
    return F(0) if ch is None else ch[1] - ch[0]


def check_endpoint():
    h = F(1, 100)
    c, s = cs_of(h)
    req((c, s) == (F(9999, 10001), F(200, 10001)), "c,s at h=1/100")
    w = c + s
    v0 = lw(w) / 2
    req(v0 == w / 2 - c * s and lw(w) == w - 2 * c * s, "ell(w) = w - 2cs")
    req(v0 - (c - s) / 2 == s * (1 - c) and s * (1 - c) > 0, "endpoint in the outer regime")
    L0 = chord_len(h, v0)
    req(L0 == 1 and chord_len(h, -v0) == 1, "chord exactly 1 at |v| = ell(w)/2")
    eps = F(1, 10 ** 12)
    req(chord_len(h, v0 + eps) < 1 and chord_len(h, v0 - eps) > 1, "chord < 1 beyond, > 1 before")
    log(f"[2a] GDEF-ENDPOINT-01 at h=1/100: c=9999/10001, s=200/10001, ell(w)/2={v0}; "
        f"v-(c-s)/2 = s(1-c) = {s * (1 - c)} > 0; open chord at |v|=ell(w)/2 has length exactly {L0}, "
        f"< 1 beyond, > 1 before. So 'chord >= 1 exactly when |v| < ell(w)/2' is FALSE for t>0: CONFIRMED")
    # sweep: t>0: chord >= 1 <=> |v| <= ell/2 ; t=0: chord >= 1 <=> |v| < 1/2 ; draft direction always
    rng = random.Random(1717)
    hs = [F(1, 100), H1, F(41, 100), F(1, 10 ** 6)] + [F(rng.randint(1, 410000), 10 ** 6) for _ in range(120)]
    hs += [-x for x in hs[:40]]
    cnt = 0
    for h in hs:
        c, s = cs_of(h)
        w = abs(c) + abs(s)
        half = lw(w) / 2
        for i in list(range(0, 45)) + [40]:
            for sgn in (1, -1):
                v = sgn * half * F(i, 40)
                L = chord_len(h, v)
                # chord formula (unsigned tilt, |c|>=|s| here)
                ac, as_ = abs(c), abs(s)
                if abs(v) <= (ac - as_) / 2:
                    req(L == 1 / ac, "central chord formula")
                elif abs(v) < w / 2:
                    req(L == (w / 2 - abs(v)) / (ac * as_), "outer chord formula")
                req((L >= 1) == (abs(v) <= half), "corrected equivalence (t>0)")
                if abs(v) < half:
                    req(L >= 1, "draft implication")
                cnt += 1
    for v in [F(i, 80) for i in range(0, 41)]:        # t = 0
        L = chord_len(F(0), v)
        req((L >= 1) == (v < HALF) and (L == 1 if v < HALF else L == 0), "t=0 chord")
        cnt += 1
    log(f"[2b] boundary control ({cnt} exact cases, signed angles, endpoint included): for t>0 "
        f"chord >= 1 <=> |v| <= ell(w)/2 (length exactly 1 at the endpoint); for t=0 chord >= 1 <=> "
        f"|v| < 1/2 (empty chord at |v|=1/2); the draft's direction |v| < ell(w)/2 => chord >= 1 holds "
        f"throughout: OK")


# ------------------------------------------------------------ [3] witness sanity
def check_witness_grids(configs):
    rng = random.Random(24092026)
    out = []
    for cfg in configs:
        st = {"grids": 0, "bj": 0, "lines": 0, "lb": 0}
        for fam in ("TL", "LT"):
            for _ in range(300):
                xs, ys = random_grid(rng, fam)
                grid_audit(cfg, xs, ys, st)
                tq = xs if fam == "TL" else ys
                line_audit(cfg, tq, fam == "TL", st)
        out.append(f"{cfg.name}(r={cfg.r}): {st['grids']} grids, {st['bj']} saturated (BJ), "
                   f"{st['lines']} tight quadruples, {st['lb']} line-saturated (LB)")
    log("[3] witness sanity (random grids, both families; Lemma 1, point deficit, BJ, n <= cap <= 4, "
        "line deficit, LB): " + "; ".join(out) + ": OK")


# ------------------------------------------------------------ [4] P1
def check_P1(C):
    P1, P3, P = (F(19, 5), F(14, 5)), (F(19, 5), F(59, 20)), (F(19, 5), F(15, 4))
    d1, d2, d3 = C.O
    req(d1.interior(P1) and d2.interior(P3) and d3.interior(P), "P1 memberships")
    req(label(P1, "TL") == (4, 3) and label(P3, "TL") == (4, 3) and label(P, "TL") == (4, 4), "P1 labels")
    req(joint([(P, (4, 4)), (P1, (4, 3))], "TL") and joint([(P, (4, 4)), (P3, (4, 3))], "TL"), "pairs")
    req(not joint([(P1, (4, 3)), (P3, (4, 3))], "TL"), "P1,P3 not compatible")
    req(not joint([(P, (4, 4)), (P1, (4, 3)), (P3, (4, 3))], "TL"), "triple not joint")
    req(C.in_O(P) and not C.narrow_at(P), "P in O, in no narrow interior")
    for anchor in ((P1, (4, 3)), (P3, (4, 3))):
        xs, ys = grid_from([anchor, (P, (4, 4))], "TL")
        req(sum(1 for Q in grid_points(xs, ys).values() if C.in_O(Q)) == 2, "grid with two O points")
    log("[4] P1 exact (witness C, r=2): P=(19/5,15/4) in disk 3 is compatible with each of the distinct "
        "O-points P1=(19/5,14/5) (disk 1) and P3=(19/5,59/20) (disk 2), P1,P3 not compatible (same label "
        "(4,3)); P is in O and in no narrow interior: pairwise compatibility does not saturate: CONFIRMED")


# ------------------------------------------------------------ [5] chains (BA, P2)
def lex_le(a, b):
    return a[0] < b[0] or (a[0] == b[0] and a[1] <= b[1])


def chain_decide(groups):
    """groups: list sorted by index increasing of (lo, lo_closed, hi, hi_closed).
    Exact decision: is there a strictly decreasing selection v_1 > ... > v_n with v_i in group i?
    Values are a + n*eps (eps infinitesimal), compared lexicographically.  Returns the symbolic
    chain (list of (a, n)) or None."""
    out = [None] * len(groups)
    prev = None
    for i in range(len(groups) - 1, -1, -1):
        lo, lc, hi, hc = groups[i]
        cand = (lo, 0 if lc else 1)
        if prev is not None and lex_le(cand, prev):
            cand = (prev[0], prev[1] + 1)
        ok = lex_le(cand, (hi, 0)) if hc else (cand[0] < hi)
        if not ok:
            return None
        out[i] = cand
        prev = cand
    return out


def realise(groups, sym):
    """turn a symbolic chain into an explicit exact one and verify it."""
    eps = F(1, 2)
    for _ in range(200):
        vals = [a + n * eps for a, n in sym]
        good = all(v > vals[i + 1] for i, v in enumerate(vals[:-1]))
        for v, (lo, lc, hi, hc) in zip(vals, groups):
            good = good and (lo <= v if lc else lo < v) and (v <= hi if hc else v < hi)
        if good:
            return vals
        eps /= 2
    raise CheckFailure("could not realise symbolic chain")


def check_P2():
    b2, b3 = (F(17, 20), F(22, 25)), (F(9, 10), F(19, 20))
    req(AX < b2[0] and b3[1] < BX, "P2 boxes inside Omega_x")
    naive = (max(AX, b2[0], b3[0]), BX)
    req(naive == (F(9, 10), A) and naive[0] < naive[1], "naive interval nonempty")
    req(chain_decide([(b2[0], True, b2[1], True), (b3[0], True, b3[1], True)]) is None, "C must be empty")
    log(f"[5a] P2 exact: x-boxes [17/20,22/25] (index 2), [9/10,19/20] (index 3) lie in Omega_x; naive "
        f"k=1 interval (9/10,799/800) is nonempty, but the exact chain decision finds no selection "
        f"s_2 > s_3 (C empty): CONFIRMED")


def formula_interval(groups_idx, k):
    """BA explicit form; groups_idx: dict index -> (p, q)"""
    lo = max([AX] + [p for g, (p, q) in groups_idx.items() if g > k])
    hi = min([BX] + [q for g, (p, q) in groups_idx.items() if g < k])
    return lo, hi


def decide_with_target(groups_idx, k, s):
    gl = dict(groups_idx)
    if k in gl:
        p, q = gl[k]
        if not (p <= s <= q):
            return False
    gl[k] = (s, s)
    items = [(AX, False, BX, False)]   # sentinel-free: ranges enforced below
    items = []
    for g in sorted(gl):
        p, q = gl[g]
        items.append((max(p, AX), p > AX, min(q, BX), q < BX))
    sym = chain_decide(items)
    if sym is None:
        return False
    vals = realise(items, sym)
    req(all(AX < v < BX for v in vals), "chain outside Omega_x")
    return True


def minmax_construction(groups_idx, w, k, s):
    """explicit chain for target s at non-anchor index k (the repaired sufficiency proof)."""
    above = sorted(g for g in groups_idx if g > k)
    below = sorted((g for g in groups_idx if g < k), reverse=True)
    eps = min([F(1)] + [(s - groups_idx[g][0]) / (j + 1) for j, g in enumerate(above)]
              + [(groups_idx[g][1] - s) / (j + 1) for j, g in enumerate(below)])
    req(eps > 0, "eps")
    new = {}
    for j, g in enumerate(above):
        new[g] = min(w[g], s - (j + 1) * eps)
    for j, g in enumerate(below):
        new[g] = max(w[g], s + (j + 1) * eps)
    new[k] = s
    seq = [new[g] for g in sorted(new)]
    req(all(seq[i] > seq[i + 1] for i in range(len(seq) - 1)), "construction not decreasing")
    for g, (p, q) in groups_idx.items():
        req(p <= new[g] <= q, "construction leaves a box")
    return new


def check_BA(rng):
    feas = infeas = targets = shared = 0
    for _ in range(1500):
        n = rng.randint(1, 3)
        idx = rng.sample(range(1, 5), n)
        groups = {}
        for g in idx:
            a = F(rng.randint(1, 999), 1000) * (BX - AX) + AX
            b = F(rng.randint(1, 999), 1000) * (BX - AX) + AX
            p, q = min(a, b), max(a, b)
            if rng.random() < 0.3:       # a second anchor sharing the index: intersect its box
                a2 = F(rng.randint(1, 999), 1000) * (BX - AX) + AX
                b2 = F(rng.randint(1, 999), 1000) * (BX - AX) + AX
                p, q = max(p, min(a2, b2)), min(q, max(a2, b2))
                if p > q:
                    continue
            groups[g] = (p, q)
        if not groups:
            continue
        items = [(p, True, q, True) for g, (p, q) in sorted(groups.items())]
        sym = chain_decide(items)
        if sym is None:
            infeas += 1
            continue
        feas += 1
        wvals = realise(items, sym)
        w = {g: v for g, v in zip(sorted(groups), wvals)}
        for k in range(1, 5):
            if k in groups:
                p0, q0 = groups[k]
                rest = {g: v for g, v in groups.items() if g != k}
                lo, hi = formula_interval(rest, k)
                tests = [p0, q0, (p0 + q0) / 2, lo, hi, p0 - F(1, 10 ** 9), q0 + F(1, 10 ** 9)]
                for s in tests:
                    want = (p0 <= s <= q0) and (lo < s < hi)
                    req(decide_with_target(groups, k, s) == want, "shared-index BA form")
                    targets += 1
                shared += 1
                continue
            lo, hi = formula_interval(groups, k)
            req(lo < hi, "BA: interval empty although C nonempty")
            tests = [lo, hi, lo + (hi - lo) / 7, (lo + hi) / 2, hi - (hi - lo) / 9,
                     lo - F(1, 10 ** 9), hi + F(1, 10 ** 9)]
            for s in tests:
                want = lo < s < hi
                req(decide_with_target(groups, k, s) == want, "BA explicit form")
                if want:
                    minmax_construction(groups, w, k, s)
                targets += 1
    # the auditor's sufficiency sketch: 'eps smaller than the gaps of w' alone is not enough
    groups = {2: (F(86, 100), F(95, 100)), 3: (F(85, 100), F(95, 100))}
    w = {2: F(94, 100), 3: F(90, 100)}
    s, eps = F(8601, 10000), F(3, 100)
    req(eps < w[2] - w[3], "eps below the gap of w")
    greedy = {3: groups[3][0]}
    greedy[2] = max(groups[2][0], greedy[3] + eps)
    req(greedy[2] > s, "literal greedy exceeds s")
    alt = {2: max(groups[2][0], s - eps), 3: max(groups[3][0], s - 2 * eps)}
    req(alt[3] >= alt[2] or alt[2] > w[2] or True, "")
    req(decide_with_target(groups, 1, s), "target is nevertheless feasible")
    minmax_construction(groups, w, 1, s)
    log(f"[5b] BA explicit form (sanity, exact decision with infinitesimals): {feas} feasible and {infeas} "
        f"infeasible box chains; {targets} targets (incl. endpoints and just-outside points, {shared} "
        f"shared-index cases) agree exactly with (max(a_x,p_g:k_g>k), min(b_x,q_g:k_g<k)) "
        f"[intersected with [p_g0,q_g0] at a shared index]; interval nonempty whenever C is nonempty; the "
        f"min/max construction w'_g=min(w_g,s-j*eps), max(w_g,s+j*eps) verified: OK")
    log("[5c] BA proof write-up: with boxes [86/100,95/100] (index 2), [85/100,95/100] (index 3), chain "
        "w=(94/100,90/100), target k=1, s=8601/10000, eps=3/100 < gap(w): the bottom-up greedy gives "
        f"v_2={greedy[2]} > s, so 'eps smaller than the gaps of w' does not by itself keep the chain "
        "below s; the statement survives (s is feasible; the min/max construction works): PROOF REPAIR")


def check_BA_witnessC(C):
    """BA with genuine closed boxes on witness C (anchor boxes in disks 1 and 3, shared x-index 4)."""
    d1, _, d3 = C.O
    e = F(1, 100)
    boxes = {(4, 3): ((F(19, 5), F(14, 5)), d1), (4, 4): ((F(19, 5), F(15, 4)), d3)}
    xg, yg = {}, {}
    for lab, (P, d) in boxes.items():
        s, z = offsets(P, lab, "TL")
        bx, by = (s - e, s + e), (z - e, z + e)
        req(AX < bx[0] and bx[1] < BX and AY < by[0] and by[1] < BY, "box inside Omega")
        for sx_ in bx:
            for zy in by:
                req(d.interior((sx_ + 3 * ELL, zy + lab[1] - 1)), "box corner not in O")
        xg[lab[0]] = bx if lab[0] not in xg else (max(xg[lab[0]][0], bx[0]), min(xg[lab[0]][1], bx[1]))
        yg[lab[1]] = by
    req(chain_decide([(p, True, q, True) for g, (p, q) in sorted(xg.items())]) is not None, "C_x")
    req(chain_decide([(p, True, q, True) for g, (p, q) in sorted(yg.items())]) is not None, "C_y")
    used = {}
    for k in (1, 2, 3, 4):
        for m in (1, 2):
            if k == 4:
                p0, q0 = xg[4]
                xr = (p0 + 3 * ELL, q0 + 3 * ELL)          # closed in x (shared index)
            else:
                lo, hi = formula_interval(xg, k)
                xr = (lo + (k - 1) * ELL, hi + (k - 1) * ELL)
            lo = max([AY] + [p for g, (p, q) in yg.items() if g > m])
            hi = min([BY] + [q for g, (p, q) in yg.items() if g < m])
            req(lo < hi, "y interval")
            yr = (lo + m - 1, hi + m - 1)
            cont = [i for i, q in enumerate(C.narrow)
                    if q.cx - HALF <= xr[0] and xr[1] <= q.cx + HALF and q.cy - HALF <= yr[0]
                    and yr[1] <= q.cy + HALF and (k < 4 or (q.cx - HALF < xr[0] and xr[1] < q.cx + HALF))]
            req(len(cont) == 1, f"BA rectangle ({k},{m}) not inside one narrow square")
            req(cont[0] not in used.values(), "two BA labels in one square")
            used[(k, m)] = cont[0]
    log(f"[5d] BA on witness C with closed anchor boxes (half-width 1/100) in disks 1, 3 at labels (4,3), "
        f"(4,4) (shared x-index 4): C nonempty; all 8 target sets (k=1..4, m=1..2; x-closed at k=4) lie in "
        f"8 distinct narrow squares: OK")


# ------------------------------------------------------------ [6] NE and BJ selection
def check_NE_BJ(rng):
    cases = pairs = 0
    for _ in range(3000):
        r = rng.randint(1, 3)
        pts = []
        for _ in range(r):
            lab = (rng.randint(1, 4), rng.randint(1, 4))
            sx = F(rng.randint(1, 999), 1000) * (BX - AX) + AX
            sy = F(rng.randint(1, 999), 1000) * (BY - AY) + AY
            for P2, l2 in pts:          # sharing an index forces the shared offset
                o2 = offsets(P2, l2, "TL")
                if l2[0] == lab[0]:
                    sx = o2[0]
                if l2[1] == lab[1]:
                    sy = o2[1]
            pts.append(((sx + (lab[0] - 1) * ELL, sy + lab[1] - 1), lab))
        if len({l for _, l in pts}) < r or not joint(pts, "TL"):
            continue
        offs = [(l, offsets(P, l, "TL")) for P, l in pts]
        ks, ms = {l[0] for l, _ in offs}, {l[1] for l, _ in offs}
        rects = {}
        for k in range(1, 5):
            for m in range(1, 5):
                if k in ks or m in ms:
                    continue
                I = (max([AX] + [o[0] for l, o in offs if l[0] > k]), min([BX] + [o[0] for l, o in offs if l[0] < k]))
                J = (max([AY] + [o[1] for l, o in offs if l[1] > m]), min([BY] + [o[1] for l, o in offs if l[1] < m]))
                req(I[0] < I[1] and J[0] < J[1], "NE: explicit interval empty")
                rects[(k, m)] = (I, J)
                cases += 1
        labs = sorted(rects)
        for i in range(len(labs)):
            for j in range(i + 1, len(labs)):
                (k, m), (k2, m2) = labs[i], labs[j]

                def pick(I, I2, a, b):
                    if a == b:
                        v = (I[0] + I[1]) / 2
                        return v, v
                    if I == I2:
                        hi_, lo_ = I[0] + (I[1] - I[0]) * 2 / 3, I[0] + (I[1] - I[0]) / 3
                        return (hi_, lo_) if a < b else (lo_, hi_)
                    return (I[0] + I[1]) / 2, (I2[0] + I2[1]) / 2
                sx1, sx2 = pick(rects[(k, m)][0], rects[(k2, m2)][0], k, k2)
                sy1, sy2 = pick(rects[(k, m)][1], rects[(k2, m2)][1], m, m2)
                Pa = (sx1 + (k - 1) * ELL, sy1 + m - 1)
                Pb = (sx2 + (k2 - 1) * ELL, sy2 + m2 - 1)
                req(joint(pts + [(Pa, (k, m)), (Pb, (k2, m2))], "TL"), "BJ selection not joint")
                grid_from(pts + [(Pa, (k, m)), (Pb, (k2, m2))], "TL")
                pairs += 1
    log(f"[6] NE and BJ selection (sanity): {cases} explicit rectangles of jointly compatible point anchors "
        f"(r=1..3, shared indices included) all nonempty; {pairs} label pairs admit the BJ selection "
        f"(anchors + one point per rectangle jointly compatible, completed to verified grids): OK")


def check_BJ_witness(C, AmQ):
    for cfg, anchors in ((C, [((F(19, 5), F(14, 5)), (4, 3)), ((F(19, 5), F(15, 4)), (4, 4))]),
                         (AmQ, [((F(9, 5), F(9, 5)), (2, 2)), ((F(369, 100), F(37, 10)), (4, 4))])):
        req(all(cfg.in_O(P) for P, _ in anchors), "anchors in O")
        xs, ys = grid_from(anchors, "TL")
        st = {"grids": 0, "bj": 0, "lines": 0, "lb": 0}
        req(grid_audit(cfg, xs, ys, st) == 2 and st["bj"] == 1, "BJ on witness")
    log("[6b] BJ exact on witness C (anchors (19/5,14/5),(19/5,15/4)) and A minus Q (anchors (9/5,9/5), "
        "(369/100,37/10)): each completed grid has exactly 2 O-points and each of the 14 narrow interiors "
        "contains exactly one of the other 14 points: OK")


# ------------------------------------------------------------ [7] CAP
def check_CAP(rng):
    cnt = 0
    ys = [F(i, 10000) for i in range(1, 46756)]
    for j in range(4):
        ys += [j + V - 4, j + V - 4 + F(1, 10 ** 9), j + V - 4 - F(1, 10 ** 9), F(j + 1), F(j + 1) - F(1, 10 ** 9)]
    for y in ys:
        if not (0 < y < V):
            continue
        s = floor(y) + floor(V - y)
        inB = any(inside(y, B(m)) for m in range(1, 5))
        req(s in (3, 4) and (s == 3) == inB, "floor(y)+floor(V-y) = 3 exactly on the B_m")
        req(capacity([(y - F(1, 10 ** 12), y + F(1, 10 ** 12))]) <= s, "cap with a tiny O-chord")
        cnt += 1
    for _ in range(4000):
        a = F(rng.randint(0, 46755), 10000)
        b = a + F(rng.randint(1, 30000), 10000)
        c = capacity([(a, b)])
        if b - a > V - 4:
            req(c <= 3, "long chord cap")
        if b - a > V - 3:
            req(c <= 2, "longer chord cap")
        if any(max(a, B(m)[0]) < min(b, B(m)[1]) for m in range(1, 5)):
            req(c <= 3, "B_m chord cap")
        sub = capacity([(a + (b - a) / 3, b - (b - a) / 3)])
        req(sub >= c, "CAP monotone under certified subsets of O")
        cnt += 1
    log(f"[7] CAP (sanity, exact): floor(y)+floor(V-y)=3 exactly on the union of the B_m, including the "
        f"endpoints j+V-4 (sum 4) and j+1; chords longer than V-4 / V-3 give cap <= 3 / <= 2; a chord "
        f"meeting some B_m gives cap <= 3; shrinking O never lowers cap ({cnt} cases): OK")


# ------------------------------------------------------------ [8] PB
def check_PB(C):
    xi = F(19, 5)
    req(index_of(xi, TIGHT) == 4, "19/5 in T_4")
    n = C.n_line(xi, True)
    (cp, ex) = C.cap(xi, True)
    req(n == 2 and cp == 2 and ex, "vertical line 19/5: n = cap = 2")
    sx = [F(99, 100), F(98, 100), F(97, 100), xi - 3 * ELL]
    quad_x = [sx[k] + k * ELL for k in range(4)]
    req(is_quad(quad_x, A, ELL), "tight x-quadruple")
    st = {"grids": 0, "bj": 0, "lines": 0, "lb": 0}
    nsx = line_audit(C, quad_x, True, st)
    eta = F(15, 4)
    req(index_of(eta, TIGHT) == 4, "15/4 in T_4")
    sy = [F(99, 100), F(97, 100), F(95, 100), eta - 3 * ELL]
    quad_y = [sy[k] + k * ELL for k in range(4)]
    req(is_quad(quad_y, A, ELL), "tight y-quadruple")
    nsy = line_audit(C, quad_y, False, st)
    req(nsx == [4, 4, 4, 2] and nsy == [4, 4, 3, 3] and st["lb"] == 2, "PB line counts")
    req((4 - nsx[3]) + (4 - nsy[3]) == 3 > C.r, "pooled single lines exceed r")
    # point budgets of the two families
    tl = [((F(19, 5), F(14, 5)), (4, 3)), ((F(19, 5), F(15, 4)), (4, 4))]
    lt = [((F(37, 10), F(11, 4)), (4, 3)), ((F(37, 10), F(92, 25)), (4, 4))]
    for P, lab in lt:
        req(label(P, "LT") == lab and C.in_O(P), "LT anchors")
    counts = []
    for fam, pts in (("TL", tl), ("LT", lt)):
        xs, ys = grid_from(pts, fam)
        counts.append(sum(1 for Q in grid_points(xs, ys).values() if C.in_O(Q)))
    req(counts == [2, 2], "each family's grid has 2 O-points")
    log(f"[8] PB exact (witness C, r=2): vertical tight line 19/5 has n=cap=2 (deficit 2) and the tight "
        f"x-quadruple {[str(v) for v in quad_x]} has n={nsx} (total 2 = r, LB holds); horizontal tight "
        f"line 15/4 has n'=3 and the tight y-quadruple {[str(v) for v in quad_y]} has n'={nsy} (total 2 = r, "
        f"LB holds); pooled: 2+1 = 3 > r for the two lines, 2+2 = 4 > r for the quadruples; a TL grid and "
        f"an LT grid each carry 2 O-points (pooled 4 > r). Budgets are per family/orientation: CONFIRMED")


# ------------------------------------------------------------ [9] DC
def check_DC(AmQ):
    P1, P3 = (F(9, 5), F(9, 5)), (F(369, 100), F(37, 10))
    req(label(P1, "TL") == (2, 2) and label(P3, "TL") == (4, 4), "DC labels")
    req(AmQ.O[0].interior(P1) and AmQ.O[2].interior(P3), "DC memberships (disk 1, int Q)")
    req(joint([(P1, (2, 2)), (P3, (4, 4))], "TL"), "P1 ~ P3")
    n1 = AmQ.n_line(P1[0], True)
    c1, ex1 = AmQ.cap(P1[0], True)
    n3 = AmQ.n_line(P3[0], True)
    c3, ex3 = AmQ.cap(P3[0], True)
    req(n1 == 3 and c1 == 3 and n3 == 3 and c3 == 3, "lines 9/5 and 369/100 have n = 3 <= cap = 3")
    for P in (P1, P3):
        req(AmQ.in_O(P) and not AmQ.narrow_at(P), "anchor in O, not narrow")
    # correct conversion: two jointly compatible lines (indices 2, 4), sum e = 2 = r -> lines at 1, 3 full
    s2, s4 = P1[0] - ELL, P3[0] - 3 * ELL
    req(s2 > s4, "lines compatible")
    for k, I in ((1, (s2, BX)), (3, (s4, s2))):
        lo, hi = I[0] + (k - 1) * ELL, I[1] + (k - 1) * ELL
        for q in AmQ.narrow:
            for e in q.win_x():
                req(not (lo < e < hi), "n not constant on the line interval")
        req(AmQ.n_line((lo + hi) / 2, True) == 4, f"line interval at k={k} not full")
    log("[9] DC exact (A minus Q, r=2): P1=(9/5,9/5) (disk, label (2,2)) and P3=(369/100,37/10) (int Q, "
        "label (4,4)) are jointly compatible O-points, lines 9/5 and 369/100 have n=cap=3 (cap inner-"
        "approximated where a disk chord is irrational; sound by monotonicity). "
        "DC: 'P1 + deficit of its own line = 2 = r' would force P3 (compatible, label (4,4)) narrow; "
        "DC': 'P3 + deficit of line 9/5 = r' would force P1 (label (2,2) on that line) narrow; both are in "
        "O: CONFIRMED. Correct conversion: lines 9/5, 369/100 (e=1 each, sum 2 = r) make the compatible "
        "line intervals at k=1,3 full (n=4 exactly): OK")


# ------------------------------------------------------------ [10] E_r
def qpoint(P, Pp, c, s):
    a = P[0] * c + P[1] * s
    b = -Pp[0] * s + Pp[1] * c
    return (a * c - b * s, a * s + b * c)


def check_Er(C, rng):
    cnt = 0
    for _ in range(400):             # positive sanity: q in N at the true angle
        h = F(rng.randint(-25677, 25677), 10 ** 6)
        c, s = cs_of(h)
        N = Sq(F(rng.randint(500, 4000), 1000), F(rng.randint(500, 4000), 1000), c, s)
        pts = []
        for _ in range(2):
            a, b = F(rng.randint(-500, 500), 1000), F(rng.randint(-500, 500), 1000)
            pts.append((N.cx + a * c - b * s, N.cy + a * s + b * c))
        req(all(N.closed(P) for P in pts), "sample points")
        req(N.closed(qpoint(pts[0], pts[1], c, s)) and N.closed(qpoint(pts[1], pts[0], c, s)), "q in N")
        cnt += 1
    # WA: wrong angle.  Witness C square [2,3]^2 (true angle 0) and disk 1 tangent at (3,5/2).
    N = [q for q in C.narrow if (q.cx, q.cy) == (F(5, 2), F(5, 2))][0]
    d1 = C.O[0]
    for h in (H1, F(1, 100)):
        c, s = cs_of(h)
        d = HALF
        P, Pp = (F(3), F(5, 2) + d * (1 - s * s)), (F(3), F(5, 2) - d * s * s)
        req(N.closed(P) and N.closed(Pp), "WA points in N")
        q = qpoint(P, Pp, c, s)
        req(q == (3 + d * s * c, F(5, 2)) and d1.interior(q), "WA: q at a false angle in O")
        q0 = qpoint(P, Pp, F(1), F(0))
        req(N.closed(q0) and not C.in_O(q0), "WA: q at the true angle not in O")
    # TC: touching closures.  Squares [2,3]^2 and [3,4]x[1,2] meet only at (3,2).
    Na = N
    Nb = [q for q in C.narrow if (q.cx, q.cy) == (F(7, 2), F(3, 2))][0]
    req(sq_interiors_disjoint(Na, Nb) and Na.closed((F(3), F(2))) and Nb.closed((F(3), F(2))), "TC contact")
    P, Pp = (F(5, 2), F(5, 2)), (F(7, 2), F(3, 2))
    q = qpoint(Pp, P, F(1), F(0))
    req(q == (F(7, 2), F(5, 2)) and d1.interior(q), "TC: q through touching closures in O")
    log(f"[10] E_r: q(P,P',theta) in N at the true angle for {cnt} random rational-angle squares "
        f"(|h| <= h1, both orders): OK. Trap WA exact (witness C): N=[2,3]^2 (true angle 0), P=(3,5/2+(1-s^2)/2), "
        f"P'=(3,5/2-s^2/2) in N; at h=h1 and h=1/100 q=(3+sc/2,5/2) lies in disk 1, at the true angle q=(3,..) "
        f"does not: q at an untrue admissible angle is not a contradiction. Trap TC exact: squares [2,3]^2 "
        f"and [3,4]x[1,2] touch only at (3,2); q((7/2,3/2),(5/2,5/2),0) = (7/2,5/2) is the centre of disk 1: "
        f"chaining through touching closures would exclude witness C: CONFIRMED")


# ------------------------------------------------------------ [11] E1V control
def check_E1V(rng):
    d = json.loads(git_bytes(E1V).decode("utf-8"))
    req(F(d["L"]) == V and len(d["squares"]) == 17, "E1V shape")
    sqs = [Sq(F(s["x"]), F(s["y"]), F(s["cos"]), F(s["sin"])) for s in d["squares"]]
    narrow = [q for q in sqs if q.w <= W1]
    wide = [q for q in sqs if q.w > W1]
    req(len(narrow) == 10 and len(wide) == 7, "E1V width split")
    cfg = Config("E1V", narrow, wide, 6)
    st = {"grids": 0, "bj": 0, "lines": 0, "lb": 0}
    mx = 0
    for fam in ("TL", "LT"):
        for _ in range(400):
            xs, ys = random_grid(rng, fam)
            mx = max(mx, grid_audit(cfg, xs, ys, st))
            line_audit(cfg, xs if fam == "TL" else ys, fam == "TL", st)
    log(f"[11] E1V negative control (actual packing at L=V: 10 narrow axis squares, O = interiors of the 7 "
        f"wide squares, so r=6; containment and interior-disjointness re-verified exactly): {st['grids']} "
        f"grids, max O-points {mx} <= 6, {st['bj']} saturated grids satisfy BJ, {st['lines']} tight "
        f"quadruples satisfy n <= cap <= 4 and deficit <= 6 ({st['lb']} LB cases): OK")


def main():
    load_inputs()
    check_constants()
    check_endpoint()
    C, WA, WB, AmQ = witnesses()
    check_witness_grids([C, WA, WB, AmQ])
    check_P1(C)
    check_P2()
    rng = random.Random(20260924)
    check_BA(rng)
    check_BA_witnessC(C)
    check_NE_BJ(rng)
    check_BJ_witness(C, AmQ)
    check_CAP(rng)
    check_PB(C)
    check_DC(AmQ)
    check_Er(C, rng)
    check_E1V(rng)
    log("GDEF ADDENDA CHECKS PASS")


if __name__ == "__main__":
    try:
        main()
    finally:
        with open(HERE / "check_addenda.log", "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(LOG) + "\n")
