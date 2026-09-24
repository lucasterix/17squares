#!/usr/bin/env python3
"""gdef-audit: exact controls for the non-author audit of DEFICIT_SATURATION.tex.

Team B worker gdef-audit, run 20260924-05, queue task B-20260924-008 rev 1.
Object: research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex
(last changed in e0e12a38, identical at e62f6ff4 and 206358c3; sha256 of committed bytes
0541c8da6d0cdefe007a899fd38f3ff5f32d3e4e4a2087d09675a2b2c7ba3694).

Everything is exact (fractions.Fraction); every check raises CheckFailure
explicitly (no assert statements, so -O would not silence anything, but do
not use -O anyway).  Randomised parts are SANITY checks with a fixed seed;
they are not proofs.  The proofs are analytic and are in the audit text.

Inputs are read read-only with `git show <PIN>:<path>`.

Replay from the repository root:
    python teams/team-b/runs/20260924-05/gdef-audit/check_gdef.py
Expected final line: GDEF AUDIT CHECKS PASS
"""
import json
import random
import subprocess
import sys
from fractions import Fraction as F
from math import floor
from pathlib import Path

PIN = "206358c3685c11945a9192eeea5ca3a346c821f4"  # Team B commit that launched this audit (inputs identical to their last producer commits)
ROOT = Path(__file__).resolve().parents[5]
WIT = "teams/team-b/runs/20260923-01/h16w/controls/"
E1V = "teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"


class CheckFailure(Exception):
    pass


def req(cond, msg):
    if not cond:
        raise CheckFailure(msg)


def log(msg):
    print(msg, flush=True)


# ---------------------------------------------------------------- constants
V = F(11689, 2500)
W1 = F(21, 20)
A = W1 - (W1 * W1 - 1) / 2
ELL = 1 + W1 - W1 * W1
DELTA = 2 * A + 3 * ELL - V


def T(k):
    return (V - A - (4 - k) * ELL, A + (k - 1) * ELL)


def B(k):
    return (V - 5 + k, F(k))


AX, BX = T(1)
AY, BY = V - 4, F(1)


def check_constants():
    req(A == F(799, 800), "A != 799/800")
    req(ELL == F(379, 400), "ell != 379/400")
    req(DELTA == F(411, 2500), "delta != 411/2500")
    req(4 < V < 5 and 0 < DELTA < ELL <= 1 and A <= 1, "standing hypotheses")
    req(0 < 5 - V < 1, "loose offset range length")
    req(BX == A and AX + 3 * ELL == V - A, "endpoint identities of Omega_x")
    for k in range(1, 5):
        a, b = T(k)
        req(b - a == DELTA, "T_k length")
        req(0 < a and b < V, "T_k inside (0,V)")
        c, d = B(k)
        req(0 < c < d <= V, "B_k inside (0,V)")
        # every tight entry is also a loose entry (T_k inside B_k)
        req(c <= a and b <= d, "T_k subset B_k")
        if k < 4:
            req(b < T(k + 1)[0], "T_k ordered and disjoint")
            req(d < B(k + 1)[0], "B_k ordered and disjoint")
    # window monotonicity: A(w), ell(w) nonincreasing on [1, w1] (derivatives 1-w, 1-2w)
    for i in range(0, 51):
        w = 1 + (W1 - 1) * F(i, 50)
        req(1 - w <= 0 and 1 - 2 * w < 0, "derivative signs")
    # h1 of H16W: w(h1) >= w1 and h1 < sqrt(2)-1
    h1 = F(25677, 1000000)
    req((1 - h1 * h1 + 2 * h1) / (1 + h1 * h1) >= W1, "w(h1) >= w1")
    req(h1 * h1 + 2 * h1 - 1 < 0, "h1 < sqrt2 - 1")
    log("[1] constants: A=799/800 ell=379/400 delta=411/2500, T_k disjoint, T_k subset B_k: OK")


# ---------------------------------------------------------------- grids
def inside(v, iv):
    return iv[0] < v < iv[1]


def label(P, fam):
    """Unique label of P in family fam ('TL': x tight, y loose; 'LT': x loose, y tight)."""
    fx, fy = (T, B) if fam == "TL" else (B, T)
    ks = [k for k in range(1, 5) if inside(P[0], fx(k))]
    ms = [m for m in range(1, 5) if inside(P[1], fy(m))]
    req(len(ks) <= 1 and len(ms) <= 1, "labels not unique")
    if ks and ms:
        return (ks[0], ms[0])
    return None


def steps(fam):
    return (ELL, F(1)) if fam == "TL" else (F(1), ELL)


def ranges(fam):
    return ((AX, BX), (AY, BY)) if fam == "TL" else ((AY, BY), (AX, BX))


def offsets(P, lab, fam):
    sx, sy = steps(fam)
    return (P[0] - (lab[0] - 1) * sx, P[1] - (lab[1] - 1) * sy)


def ord_ok(i, j, o, oo):
    if i < j:
        return o > oo
    if i > j:
        return o < oo
    return o == oo


def joint(pts, fam):
    """Draft's joint-compatibility criterion for labelled points [(P, lab)]."""
    rx, ry = ranges(fam)
    data = []
    for P, lab in pts:
        s, z = offsets(P, lab, fam)
        if not (inside(s, rx) and inside(z, ry)):
            return False
        data.append((lab, s, z))
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            (k, m), s, z = data[i]
            (kk, mm), ss, zz = data[j]
            if not (ord_ok(k, kk, s, ss) and ord_ok(m, mm, z, zz)):
                return False
    return True


def complete_offsets(spec, lo, hi):
    """Fill a partial strictly decreasing offset assignment {index: offset} to all 4 indices."""
    offs = {}
    for k in range(1, 5):
        if k in spec:
            offs[k] = spec[k]
            continue
        upper = offs[k - 1] if k > 1 else hi
        lows = [spec[j] for j in spec if j > k]
        lower = max(lows) if lows else lo
        req(lower < upper, "completion interval empty")
        offs[k] = (lower + upper) / 2
    return offs


def is_quad(x, aend, gap):
    if not all(0 < t < V for t in x):
        return False
    if not all(x[i] < x[i + 1] for i in range(3)):
        return False
    if not (x[0] < aend and x[3] > V - aend):
        return False
    return all(x[i + 1] - x[i] < gap for i in range(3))


def is_tight(x):
    return is_quad(x, A, ELL)


def is_loose(y):
    return is_quad(y, F(1), F(1))


def complete_grid(pts, fam):
    """Complete jointly compatible labelled points to a grid; returns (xs, ys) or raises."""
    rx, ry = ranges(fam)
    sx, sy = steps(fam)
    specx, specy = {}, {}
    for P, lab in pts:
        s, z = offsets(P, lab, fam)
        if lab[0] in specx:
            req(specx[lab[0]] == s, "equal index, unequal offset")
        specx[lab[0]] = s
        if lab[1] in specy:
            req(specy[lab[1]] == z, "equal index, unequal offset")
        specy[lab[1]] = z
    ox = complete_offsets(specx, rx[0], rx[1])
    oy = complete_offsets(specy, ry[0], ry[1])
    xs = [ox[k] + (k - 1) * sx for k in range(1, 5)]
    ys = [oy[m] + (m - 1) * sy for m in range(1, 5)]
    return xs, ys


def grid_ok(xs, ys, fam):
    if fam == "TL":
        return is_tight(xs) and is_loose(ys)
    return is_loose(xs) and is_tight(ys)


def check_joint_lemma(rng):
    """Sanity: sufficiency by explicit completion; necessity on sampled quadruples."""
    pool_x = [AX + DELTA * F(i, 13) for i in range(1, 13)]
    pool_y = [AY + (BY - AY) * F(i, 13) for i in range(1, 13)]
    n_true = n_false = 0
    for _ in range(4000):
        fam = rng.choice(["TL", "LT"])
        px, py = (pool_x, pool_y) if fam == "TL" else (pool_y, pool_x)
        sx, sy = steps(fam)
        pts = []
        for _ in range(rng.randint(1, 5)):
            k, m = rng.randint(1, 4), rng.randint(1, 4)
            s, z = rng.choice(px), rng.choice(py)
            pts.append(((s + (k - 1) * sx, z + (m - 1) * sy), (k, m)))
        # drop exact duplicates (the lemma is about a set)
        uniq = []
        for p in pts:
            if p not in uniq:
                uniq.append(p)
        if joint(uniq, fam):
            n_true += 1
            xs, ys = complete_grid(uniq, fam)
            req(grid_ok(xs, ys, fam), "completion is not a grid")
            for P, lab in uniq:
                req(xs[lab[0] - 1] == P[0] and ys[lab[1] - 1] == P[1], "completion misplaces a point")
                req(label(P, fam) == lab, "label mismatch")
        else:
            n_false += 1
    # necessity: sampled tight / loose quadruples have offsets in range, strictly decreasing
    n_q = 0
    for _ in range(3000):
        for aend, gap, lo, hi in ((A, ELL, AX, BX), (F(1), F(1), AY, BY)):
            x1 = aend * F(rng.randint(800, 999), 1000)   # biased towards admissible quadruples
            x = [x1]
            for _ in range(3):
                x.append(x[-1] + gap * F(rng.randint(800, 999), 1000))
            if not is_quad(x, aend, gap):
                continue
            n_q += 1
            o = [x[k] - k * gap for k in range(4)]
            req(all(lo < t < hi for t in o), "offset outside range")
            req(all(o[k] > o[k + 1] for k in range(3)), "offsets not strictly decreasing")
    req(n_true > 200 and n_false > 200 and n_q > 200, "too few sanity cases")
    log(f"[2] joint compatibility (sanity): {n_true} compatible sets completed and verified, "
        f"{n_false} rejected, {n_q} sampled quadruples obey the offset description: OK")


def explicit_rect(anchors, k, m, fam):
    """Draft's explicit rectangle for point anchors [(P, lab)], target label (k,m)."""
    rx, ry = ranges(fam)
    sx, sy = steps(fam)
    offs = [(lab, offsets(P, lab, fam)) for P, lab in anchors]
    req(all(lab[0] != k for lab, _ in offs) and all(lab[1] != m for lab, _ in offs),
        "target index equals an anchor index")
    lo_x = max([rx[0]] + [o[0] for lab, o in offs if lab[0] > k])
    hi_x = min([rx[1]] + [o[0] for lab, o in offs if lab[0] < k])
    lo_y = max([ry[0]] + [o[1] for lab, o in offs if lab[1] > m])
    hi_y = min([ry[1]] + [o[1] for lab, o in offs if lab[1] < m])
    if not (lo_x < hi_x and lo_y < hi_y):
        return None
    return ((lo_x + (k - 1) * sx, hi_x + (k - 1) * sx), (lo_y + (m - 1) * sy, hi_y + (m - 1) * sy))


# ---------------------------------------------------------------- witnesses
def git_json(path):
    out = subprocess.run(["git", "show", f"{PIN}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout
    return json.loads(out.decode("utf-8"))


class Config:
    def __init__(self, name, L, squares, disks, osquares=()):
        self.name, self.L = name, L
        self.squares = list(squares)   # narrow axis squares: centres
        self.disks = list(disks)       # O components: (cx, cy, r) open disks
        self.osq = list(osquares)      # O components: open interiors of axis squares (centres)
        req(L <= V, "side exceeds V")
        allsq = self.squares + self.osq
        for (cx, cy) in allsq:
            req(cx - F(1, 2) >= 0 and cx + F(1, 2) <= L and cy - F(1, 2) >= 0 and cy + F(1, 2) <= L,
                "square not contained")
        for i in range(len(allsq)):
            for j in range(i + 1, len(allsq)):
                (a, b), (c, d) = allsq[i], allsq[j]
                req(abs(a - c) >= 1 or abs(b - d) >= 1, "square interiors overlap")
        for (cx, cy, r) in self.disks:
            req(cx - r >= 0 and cx + r <= L and cy - r >= 0 and cy + r <= L, "disk not contained")
            for (a, b) in allsq:   # the whole O must avoid the narrow interiors; disks also avoid osq
                dx = max(a - F(1, 2) - cx, F(0), cx - a - F(1, 2))
                dy = max(b - F(1, 2) - cy, F(0), cy - b - F(1, 2))
                req(dx * dx + dy * dy >= r * r, "disk meets a square interior")

    def in_O(self, P):
        for (cx, cy, r) in self.disks:
            if (P[0] - cx) ** 2 + (P[1] - cy) ** 2 < r * r:
                return True
        for (cx, cy) in self.osq:
            if abs(P[0] - cx) < F(1, 2) and abs(P[1] - cy) < F(1, 2):
                return True
        return False

    def narrow_containing(self, P):
        return [i for i, (cx, cy) in enumerate(self.squares)
                if abs(P[0] - cx) < F(1, 2) and abs(P[1] - cy) < F(1, 2)]

    def rect_in(self, rect):
        """Indices of narrow squares whose open interior contains the open rectangle."""
        (x0, x1), (y0, y1) = rect
        return [i for i, (cx, cy) in enumerate(self.squares)
                if cx - F(1, 2) <= x0 and x1 <= cx + F(1, 2) and cy - F(1, 2) <= y0 and y1 <= cy + F(1, 2)]

    def O_labels(self, fam):
        fx, fy = (T, B) if fam == "TL" else (B, T)
        labs = set()
        for k in range(1, 5):
            for m in range(1, 5):
                (x0, x1), (y0, y1) = fx(k), fy(m)
                for (cx, cy, r) in self.disks:
                    dx = max(x0 - cx, F(0), cx - x1)
                    dy = max(y0 - cy, F(0), cy - y1)
                    if dx * dx + dy * dy < r * r:
                        labs.add((k, m))
                for (cx, cy) in self.osq:
                    if max(x0, cx - F(1, 2)) < min(x1, cx + F(1, 2)) and max(y0, cy - F(1, 2)) < min(y1, cy + F(1, 2)):
                        labs.add((k, m))
        return labs

    def n_vert(self, xi):
        """n(xi): axis squares (w=1, ell(1)=1) whose window (cx-1/2, cx+1/2) contains xi."""
        return sum(1 for (cx, cy) in self.squares if cx - F(1, 2) < xi < cx + F(1, 2))

    def n_hor(self, eta):
        return sum(1 for (cx, cy) in self.squares if cy - F(1, 2) < eta < cy + F(1, 2))

    def n_const_on(self, iv, vertical=True):
        """Return the constant value of n on the open interval iv (raise if not constant)."""
        cs = [c for c, _ in self.squares] if vertical else [c for _, c in self.squares]
        for c in cs:
            for e in (c - F(1, 2), c + F(1, 2)):
                req(not (iv[0] < e < iv[1]), "n not constant on interval")
        mid = (iv[0] + iv[1]) / 2
        return self.n_vert(mid) if vertical else self.n_hor(mid)

    def O_chord_vert(self, xi):
        ivs = []
        for (cx, cy, r) in self.disks:
            h2 = r * r - (xi - cx) ** 2
            if h2 > 0:
                h = frac_sqrt(h2)
                ivs.append((cy - h, cy + h))
        for (cx, cy) in self.osq:
            if abs(xi - cx) < F(1, 2):
                ivs.append((cy - F(1, 2), cy + F(1, 2)))
        return ivs


def frac_sqrt(q):
    num, den = q.numerator, q.denominator
    rn, rd = isqrt(num), isqrt(den)
    req(rn * rn == num and rd * rd == den, "chord half-length not rational at this abscissa")
    return F(rn, rd)


def isqrt(n):
    import math
    return math.isqrt(n)


def capacity(ivs, Lside=V):
    """sum over components C of (0,Lside) minus the union of open intervals ivs of floor(|C|)."""
    ivs = sorted((max(a, F(0)), min(b, Lside)) for a, b in ivs if min(b, Lside) > max(a, F(0)))
    comps = []
    cur = F(0)
    for a, b in ivs:
        if a >= cur:
            comps.append(a - cur)   # closed/half-open component [cur, a] (length may be 0)
            cur = b
        else:
            cur = max(cur, b)
    comps.append(Lside - cur)
    return sum(floor(c) for c in comps), comps


def load_witness(fname):
    d = git_json(WIT + fname)
    L = F(d["L"])
    sq = []
    for s in d["squares"]:
        req(F(s["cos"]) == 1 and F(s["sin"]) == 0, "witness square not axis-parallel")
        sq.append((F(s["x"]), F(s["y"])))
    disks = [(F(t["x"]), F(t["y"]), F(t["r"])) for t in d["disks"]]
    return L, sq, disks


def check_witness_C():
    L, sq, disks = load_witness("witness_C_14sq_3disks_L23_5.json")
    C = Config("C", L, sq, disks)
    req(len(C.squares) == 14 and len(C.disks) == 3, "witness C shape")
    # (a) consistency with 'three jointly compatible points of O are impossible' (r=2)
    for fam in ("TL", "LT"):
        labs = C.O_labels(fam)
        req(labs == {(4, 3), (4, 4)}, f"witness C O-labels {fam}: {labs}")
    log("[3a] witness C (14 axis squares + 3 disks, L=23/5): O meets only labels (4,3),(4,4) in both "
        "families, so every grid has <= 2 points in O (consistent with the r=2 deficit): OK")
    # (b) independent-compatibility counterexample
    P1, P3, P = (F(19, 5), F(14, 5)), (F(19, 5), F(59, 20)), (F(19, 5), F(15, 4))
    d1, d2, d3 = [Config("x", L, [], [d]) for d in disks]
    req(d1.in_O(P1) and d2.in_O(P3) and d3.in_O(P), "memberships")
    req(label(P1, "TL") == (4, 3) and label(P3, "TL") == (4, 3) and label(P, "TL") == (4, 4), "labels")
    req(joint([(P, (4, 4)), (P1, (4, 3))], "TL"), "P ~ P1")
    req(joint([(P, (4, 4)), (P3, (4, 3))], "TL"), "P ~ P3")
    req(not joint([(P1, (4, 3)), (P3, (4, 3))], "TL"), "P1 !~ P3")
    req(not joint([(P, (4, 4)), (P1, (4, 3)), (P3, (4, 3))], "TL"), "triple not joint")
    req(C.in_O(P) and not C.narrow_containing(P), "P in O, in no narrow interior")
    log("[3b] witness C: P=(19/5,15/4) in O is compatible with each of the distinct O-points "
        "P1=(19/5,14/5), P3=(19/5,59/20), which are not jointly compatible; P is in no narrow square. "
        "Independent compatibility does NOT saturate: OK (hypothesis of the draft is necessary)")
    # (c) saturation with the jointly compatible anchors P1, P
    anchors = [(P1, (4, 3)), (P, (4, 4))]
    req(joint(anchors, "TL"), "anchors joint")
    used = set()
    rects = {}
    for k in (1, 2, 3):
        for m in (1, 2):
            R = explicit_rect(anchors, k, m, "TL")
            req(R is not None, "explicit rectangle empty")
            ids = C.rect_in(R)
            req(len(ids) == 1, f"rectangle {(k, m)} not in exactly one square")
            req(ids[0] not in used, "two labels in one square")
            used.add(ids[0])
            rects[(k, m)] = R
    xs, ys = complete_grid([(P1, (4, 3)), (P, (4, 4))], "TL")
    req(grid_ok(xs, ys, "TL"), "completed grid")
    counts = [0] * len(C.squares)
    for x in xs:
        for y in ys:
            Q = (x, y)
            ids = C.narrow_containing(Q)
            if Q in (P1, P):
                req(C.in_O(Q) and not ids, "anchor")
            else:
                req(len(ids) == 1, "non-anchor grid point not in exactly one narrow interior")
                counts[ids[0]] += 1
    req(all(c == 1 for c in counts), "bijection: each narrow interior holds exactly one grid point")
    log("[3c] witness C saturation: 6 explicit rectangles (k in 1..3, m in 1..2) each inside one "
        "narrow square, pairwise distinct squares; a completed grid meets every narrow interior "
        "exactly once (bijection addendum): OK")
    # (d) line version and capacity certificate
    xi = F(19, 5)
    n = C.n_vert(xi)
    cap, comps = capacity(C.O_chord_vert(xi))
    req(n == 2 and cap == 2 and n <= cap, "line 19/5: n=2, cap=2")
    s0 = xi - 3 * ELL
    for k in (1, 2, 3):
        iv = (s0 + (k - 1) * ELL, BX + (k - 1) * ELL)
        req(C.n_const_on(iv) == 4, "compatible line not full")
        for m in range(1, 5):
            req(len(C.rect_in((iv, B(m)))) == 1, "full-line rectangle")
    # (e) cross-orientation mixing is invalid: horizontal tight line eta=15/4 in T_4 has n'=3
    eta = F(15, 4)
    req(inside(eta, T(4)) and C.n_hor(eta) == 3, "horizontal line deficit 1")
    req((4 - n) + (4 - C.n_hor(eta)) == 3, "mixed sum 3 > r=2")
    log("[3d] witness C lines: n(19/5)=2=cap (deficit 2 = r), all compatible lines at k=1..3 full, "
        "their I x B_m rectangles in single squares; horizontal tight line 15/4 has deficit 1, so "
        "vertical+horizontal deficits sum to 3 > r=2 in an actual configuration: budgets are per "
        "orientation/family and must not be mixed: OK")
    return rects


def check_witness_AB():
    for fname, lab in (("witness_A_15sq_2disks_L467_100.json", {(2, 2)}),
                       ("witness_B_15sq_2disks_L467_100.json", {(4, 4)})):
        L, sq, disks = load_witness(fname)
        C = Config(fname, L, sq, disks)
        req(len(C.squares) == 15, "15 squares")
        for fam in ("TL", "LT"):
            req(C.O_labels(fam) == lab, f"{fname} {fam} labels {C.O_labels(fam)}")
    log("[4a] witnesses A, B (15 axis squares + 2 disks, L=467/100, r=1): O meets one label per family, "
        "so no grid has 2 points in O (the r=1 deficit, i.e. H16W rule G for the disk relaxation): OK")
    # A minus Q: an r=2 instance whose O contains a full square interior
    L, sq, disks = load_witness("witness_A_15sq_2disks_L467_100.json")
    Qc = (F(417, 100), F(417, 100))
    req(Qc in sq, "Q present")
    sq14 = [c for c in sq if c != Qc]
    C = Config("A-Q", L, sq14, disks, [Qc])
    req(C.O_labels("TL") == {(2, 2), (4, 4)} and C.O_labels("LT") == {(2, 2), (4, 4)}, "A-Q labels")
    P1, P3 = (F(9, 5), F(9, 5)), (F(369, 100), F(37, 10))
    req(C.in_O(P1) and C.in_O(P3) and not C.narrow_containing(P3), "A-Q memberships")
    req(label(P1, "TL") == (2, 2) and label(P3, "TL") == (4, 4), "A-Q labels of P1,P3")
    req(joint([(P1, (2, 2)), (P3, (4, 4))], "TL"), "P1 ~ P3")
    xi1, xi2 = P1[0], P3[0]
    req(C.n_vert(xi1) == 3 and C.n_vert(xi2) == 3, "n = 3 on both anchor lines")
    log("[4b] A minus Q (14 squares, O = 2 disks + int Q, r=2): P1=(9/5,9/5) in O on a line with n=3 "
        "(deficit exactly 1) and P3=(369/100,37/10) in int Q are jointly compatible; so counting P1 "
        "as a point AND its own line as a deficit (1+1=r) would wrongly force P3 into a narrow "
        "square: OK (double counting refuted)")
    # line saturation with the two compatible deficit-1 lines xi1 (k=2) and xi2 (k=4)
    s1, s2 = xi1 - ELL, xi2 - 3 * ELL
    req(s1 > s2, "lines compatible")
    for k, iv_off in ((1, (s1, BX)), (3, (s2, s1))):
        iv = (iv_off[0] + (k - 1) * ELL, iv_off[1] + (k - 1) * ELL)
        req(C.n_const_on(iv) == 4, "compatible line full")
        for m in range(1, 5):
            req(len(C.rect_in((iv, B(m)))) == 1, "full-line rectangle in one square")
    anchors = [(P1, (2, 2)), (P3, (4, 4))]
    used = set()
    for k in (1, 3):
        for m in (1, 3):
            R = explicit_rect(anchors, k, m, "TL")
            req(R is not None, "rect")
            ids = C.rect_in(R)
            req(len(ids) == 1 and ids[0] not in used, "explicit rectangle placement")
            used.add(ids[0])
            # full-line rectangle of the same column contains the explicit rectangle
            req(B(m)[0] <= R[1][0] and R[1][1] <= B(m)[1], "explicit rect inside full-line rect")
    log("[4c] A minus Q saturation: lines 9/5 (k=2) and 369/100 (k=4) each deficit 1, all compatible "
        "lines at k=1,3 full with I x B_m in single squares; the 4 explicit point rectangles lie in 4 "
        "distinct squares and inside the full-line rectangles: OK")


def check_r1_matches_CL(rng):
    """r=1 explicit rectangle equals H16W CL's I_1 x I_2 for a degenerate box and k'!=k, m'!=m."""
    cnt = 0
    for _ in range(500):
        k0, m0 = rng.randint(1, 4), rng.randint(1, 4)
        s0 = AX + DELTA * F(rng.randint(1, 99), 100)
        z0 = AY + (BY - AY) * F(rng.randint(1, 99), 100)
        P0 = (s0 + (k0 - 1) * ELL, z0 + (m0 - 1))
        for k in range(1, 5):
            for m in range(1, 5):
                if k == k0 or m == m0:
                    continue
                R = explicit_rect([(P0, (k0, m0))], k, m, "TL")
                I1 = (AX, s0) if k > k0 else (s0, BX)
                I2 = (AY, z0) if m > m0 else (z0, BY)
                RC = ((I1[0] + (k - 1) * ELL, I1[1] + (k - 1) * ELL), (I2[0] + (m - 1), I2[1] + (m - 1)))
                req(R == RC, "r=1 rectangle differs from H16W CL")
                cnt += 1
    log(f"[5] r=1 explicit rectangles coincide with H16W CL (point box, k'!=k, m'!=m) in {cnt} cases: OK")


def check_nonempty(rng):
    """Explicit I_k, J_m are never empty for jointly compatible point anchors (proved; sanity)."""
    cnt = 0
    n_eq = 0
    for _ in range(3000):
        r = rng.randint(1, 3)
        ks = rng.choices(range(1, 5), k=r)
        ms = rng.choices(range(1, 5), k=r)
        # equal indices share one offset (as joint compatibility requires); order is random
        sof = {k: AX + DELTA * F(rng.randint(1, 999), 1000) for k in set(ks)}
        zof = {m: AY + (BY - AY) * F(rng.randint(1, 999), 1000) for m in set(ms)}
        pts = [((sof[ks[i]] + (ks[i] - 1) * ELL, zof[ms[i]] + (ms[i] - 1)), (ks[i], ms[i]))
               for i in range(r)]
        uniq = []
        for p in pts:
            if p not in uniq:
                uniq.append(p)
        if len(uniq) != r or not joint(uniq, "TL"):
            continue
        if len(set(ks)) < r or len(set(ms)) < r:
            n_eq += 1
        for k in range(1, 5):
            for m in range(1, 5):
                if any(lab[0] == k for _, lab in uniq) or any(lab[1] == m for _, lab in uniq):
                    continue
                R = explicit_rect(uniq, k, m, "TL")
                req(R is not None, "explicit rectangle empty for jointly compatible anchors")
                cnt += 1
    req(cnt > 500 and n_eq > 100, "too few cases")
    log(f"[6] explicit rectangles nonempty for jointly compatible point anchors ({cnt} sanity cases, "
        f"including shared-index anchor sets): OK")


def check_box_pitfall():
    lo1, hi1 = F(17, 20), F(22, 25)   # anchor box, x-label 2
    lo2, hi2 = F(9, 10), F(19, 20)    # anchor box, x-label 3
    req(AX < lo1 and hi2 < BX, "boxes inside Omega_x")
    naive = (max(AX, lo1, lo2), BX)
    req(naive[0] < naive[1], "naive target interval nonempty")
    req(hi1 < lo2, "no s^(2) in box 2 exceeds any s^(3) in box 3: no jointly compatible anchors")
    log("[7] box pitfall: x-label-2 box [17/20,22/25], x-label-3 box [9/10,19/20]; naive target "
        "interval for k=1 is (9/10,799/800), nonempty, but no anchor pair is jointly compatible "
        "(needs s2 > s3): the box/corner rule needs jointly compatible chosen corners: OK")


def chain_feasible(groups):
    """groups: list of (index, p, q) with distinct indices; values must strictly decrease with index.
    Exact greedy from the largest index: returns (feasible, inf of the smallest-index value)."""
    gs = sorted(groups, key=lambda g: -g[0])
    val = None
    for _, p, q in gs:
        if val is None:
            val = p
            continue
        if not q > val:
            return False, None
        val = max(p, val)
    return True, val


def build_chain_below(groups, cap, eps):
    """values < cap for groups (index,p,q), strictly decreasing with index, greedy minimal + eps."""
    vals = {}
    prev = None
    for idx, p, q in sorted(groups, key=lambda g: -g[0]):
        v = p if prev is None else max(p, prev + eps)
        vals[idx] = v
        prev = v
    return vals


def build_chain_above(groups, floor_, eps):
    """values > floor_ for groups, strictly decreasing with index, greedy maximal - eps."""
    vals = {}
    prev = None
    for idx, p, q in sorted(groups, key=lambda g: g[0]):
        v = q if prev is None else min(q, prev - eps)
        vals[idx] = v
        prev = v
    return vals


def check_box_formula(rng):
    """Sanity for the repaired box rule: if the anchor boxes admit one jointly compatible selection,
    the exact target interval for an unused index k is (max(a,max_above p), min(b,min_below q))."""
    n_feas = n_inf = n_pts = 0
    for _ in range(3000):
        idxs = sorted(rng.sample(range(1, 5), rng.randint(1, 3)))
        groups = []
        for i in idxs:
            p = AX + DELTA * F(rng.randint(1, 98), 100)
            q = p + DELTA * F(rng.randint(0, 30), 100)
            q = min(q, BX - DELTA / 1000)
            groups.append((i, p, q))
        ok, _ = chain_feasible(groups)
        if not ok:
            n_inf += 1
            continue
        n_feas += 1
        for k in range(1, 5):
            if k in idxs:
                continue
            above = [g for g in groups if g[0] > k]
            below = [g for g in groups if g[0] < k]
            lo = max([AX] + [g[1] for g in above])
            hi = min([BX] + [g[2] for g in below])
            req(lo < hi, "formula interval empty although a compatible selection exists")
            for t in (F(1, 7), F(1, 2), F(6, 7)):
                s = lo + (hi - lo) * t
                eps = (min(s - lo, hi - s)) / 8
                for _ in range(60):
                    va = build_chain_below(above, s, eps)
                    vb = build_chain_above(below, s, eps)
                    vals = dict(va)
                    vals.update(vb)
                    vals[k] = s
                    okc = all(g[1] <= vals[g[0]] <= g[2] for g in groups)
                    seq = [vals[i] for i in sorted(vals)]
                    okc = okc and all(seq[j] > seq[j + 1] for j in range(len(seq) - 1))
                    okc = okc and all(AX < v < BX for v in seq)
                    if okc:
                        break
                    eps /= 2
                req(okc, "no compatible anchor selection found for a target inside the formula interval")
                n_pts += 1
    req(n_feas > 300 and n_inf > 100 and n_pts > 1000, "too few box cases")
    log(f"[12] box rule (sanity): {n_feas} feasible anchor-box chains, formula interval nonempty and every "
        f"tested target ({n_pts}) realised by an explicit jointly compatible selection; {n_inf} infeasible "
        f"chains (where the naive formula is unsupported, cf. [7]): OK")


def check_EN(rng):
    cnt = 0
    for _ in range(400):
        h = F(rng.randint(-25677, 25677), 1000000)
        c, s = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
        u, up = (c, s), (-s, c)
        P = (F(rng.randint(0, 4675), 1000), F(rng.randint(0, 4675), 1000))
        Pp = (F(rng.randint(0, 4675), 1000), F(rng.randint(0, 4675), 1000))
        dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
        a, b = dot(P, u), dot(Pp, up)
        q = (a * u[0] + b * up[0], a * u[1] + b * up[1])
        req(dot(q, u) == a and dot(q, up) == b, "q normal coordinates")
        qx = P[0] + (Pp[0] - P[0]) * s * s + (P[1] - Pp[1]) * s * c
        qy = Pp[1] + (P[1] - Pp[1]) * s * s + (P[0] - Pp[0]) * s * c
        req(q == (qx, qy), "H16W EN expansion")
        # quarter-turn relabelling: (u,u') -> (u',-u) swaps the roles of P and P'
        a2, b2 = dot(P, up), dot(Pp, (-u[0], -u[1]))
        q2 = (a2 * up[0] + b2 * (-u[0]), a2 * up[1] + b2 * (-u[1]))
        a3, b3 = dot(Pp, u), dot(P, up)
        q3 = (a3 * u[0] + b3 * up[0], a3 * u[1] + b3 * up[1])
        req(q2 == q3, "quarter turn swaps P and P'")
        cnt += 1
    log(f"[8] combined point: q has normal coordinates (P.u, P'.u'), matches the H16W expansion, and a "
        f"quarter-turn relabelling swaps P and P' ({cnt} exact cases): OK")


def check_chord_formula(rng):
    """Lemma 1 foundation (sanity): vertical chord of a tilted unit square, exact."""
    cnt = 0
    for _ in range(300):
        h = F(rng.randint(1, 25677), 1000000)
        c, s = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
        w = c + s
        lw = 1 + w - w * w
        req(lw == 1 + w - w * w and s * c == (w * w - 1) / 2, "identities")
        for v in [lw / 2 * F(i, 20) for i in range(0, 20)] + [lw / 2 * F(21, 20)]:
            # interior: |v c + y s| < 1/2 and |-v s + y c| < 1/2
            lo = max((-F(1, 2) - v * c) / s, (-F(1, 2) + v * s) / c)
            hi = min((F(1, 2) - v * c) / s, (F(1, 2) + v * s) / c)
            length = hi - lo
            if abs(v) <= (c - s) / 2:
                req(length == 1 / c, "central chord")
            else:
                req(length == (w / 2 - abs(v)) / (s * c), "outer chord")
            if abs(v) < lw / 2:
                req(length >= 1, "chord >= 1 inside window")
            else:
                req(length < 1, "chord < 1 beyond the window")
            cnt += 1
    log(f"[9] chord formula and window |v| < ell(w)/2 <=> chord >= 1 ({cnt} exact cases): OK")


def check_capacity_vs_Bm():
    """Removing one ordinate y from (0,V): floor(y)+floor(V-y) = 3 exactly on the union of B_m."""
    cnt = 0
    for i in range(1, 46756):
        y = F(i, 10000)
        if y >= V:
            break
        cap = floor(y) + floor(V - y)
        inB = any(inside(y, B(m)) for m in range(1, 5))
        req(cap in (3, 4), "capacity")
        req((cap == 3) == inB, "capacity drop exactly on B_m")
        cnt += 1
    log(f"[10] capacity certificate subsumes the 'meets B_m' forced condition ({cnt} exact ordinates): OK")


def check_E1V():
    d = git_json(E1V)
    L = F(d["L"])
    req(L == V, "E1V side")
    wide = sum(1 for s in d["squares"] if abs(F(s["cos"])) + abs(F(s["sin"])) > W1)
    req(len(d["squares"]) == 17 and wide >= 4, "E1V has >= 4 squares of width > 21/20")
    log(f"[11] E1V negative control: {wide} of 17 squares have width > 21/20 (>= 4), so the proposed "
        f"r=2 target (at least four such widths at L <= V) is not contradicted by E1V: OK")


def main():
    rng = random.Random(20260924)
    check_constants()
    check_joint_lemma(rng)
    check_witness_C()
    check_witness_AB()
    check_r1_matches_CL(rng)
    check_nonempty(rng)
    check_box_pitfall()
    check_EN(rng)
    check_chord_formula(rng)
    check_capacity_vs_Bm()
    check_E1V()
    check_box_formula(rng)
    log("GDEF AUDIT CHECKS PASS")


if __name__ == "__main__":
    try:
        main()
    except CheckFailure as e:
        print("CHECK FAILED:", e)
        sys.exit(1)
