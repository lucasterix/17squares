"""xv_geom.py -- auditor's OWN exact model of the strengthened coupled relaxation R14X+ for a
constant hole set (audit xaudit-c14-orbit20).  Written from the definitions in C14X.md sections
1-3 (inherited rows) and ORBIT20.md section 3 (Lemma W+, Lemma S1), NOT from the producer's code.
Imports nothing outside the standard library.

Conventions.  Closed unit squares, disjoint interiors, container [0,V]^2 (L <= V), boundary
contact allowed, chords open.  Cell (k,l): k = column (x index), l = row (y index); key "kl".
A T square: centre (x,y), m = tan(t/2) in a box [m0,m1], sign sg; c = cos t, a = sin t,
frame u = (c, sg*a), v = (-sg*a, c) (orientation sg*t).  Core of an A square: open axis-parallel
square of side s centred at the A-square centre (FOURTEEN Lemma core).

Every interval is a pair (lo, hi) of Fractions with lo <= hi and CONTAINS the true value for
every tilt in the box.  A row is 'sum_j C_j * z_j <= b' (absolute coordinates); it is stored as
(C: {j: interval}, b: interval).  The Farkas test is done in centred variables delta = z - zeta
(see check_leaf): it is sound for interval data (proof in the audit report, section 3)."""
from fractions import Fraction as F

V = F(11689, 2500)
S = F(3937, 4000)
D = V - 4 * S                    # 3693/5000
GAM = V - 4                      # 1689/2500
IOTA = (1 - S) / 2               # 63/8000
SIG0 = 1 - D / 64
EPSA = F(1, 64)
HALF = F(1, 2)
# sqrt(2) enclosure, own digits: 1.4142135623 < sqrt2 < 1.4142135624
R2LO, R2HI = F(14142135623, 10 ** 10), F(14142135624, 10 ** 10)
assert R2LO * R2LO < 2 < R2HI * R2HI
MMIN, MMAX = F(1, 128), F(41422, 100000)
assert MMAX < 1


# ---------------------------------------------------------------- interval helpers (own)
def I(a, b=None):
    a = F(a)
    return (a, a if b is None else F(b))


def add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def neg(p):
    return (-p[1], -p[0])


def sub(p, q):
    return (p[0] - q[1], p[1] - q[0])


def mul(p, q):
    cands = [p[0] * q[0], p[0] * q[1], p[1] * q[0], p[1] * q[1]]
    return (min(cands), max(cands))


def sc(k, p):
    """scalar k times interval p."""
    k = F(k)
    return (k * p[0], k * p[1]) if k >= 0 else (k * p[1], k * p[0])


def absv(p):
    if p[0] >= 0:
        return p
    if p[1] <= 0:
        return neg(p)
    return (F(0), max(-p[0], p[1]))


def sign_of(p):
    if p[0] > 0:
        return 1
    if p[1] < 0:
        return -1
    raise AssertionError("sign undetermined on the box")


# ---------------------------------------------------------------- structure
def occupied(holes):
    return [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]


def corner_bounds(occ, axis, wplus):
    """Tightest bounds on the core corner coordinate (p if axis 0, q if axis 1) implied by
    Fix [i s, i s + d], W1 [iota, V - s - iota], W2 chains (gap sig0 between any two occupied
    cells of one line, ordered by index) and, if wplus, Lemma W+:
       corner >= #occupied before on the line, corner + s <= V - #occupied after,
       corner_j - corner_i >= s + #occupied strictly between.
    All edges go from a smaller to a larger index, so one forward and one backward sweep in
    index order compute the longest-path values exactly (DAG)."""
    lo, hi = {}, {}
    for c in occ:
        i = c[axis]
        lo[c] = max(i * S, IOTA)
        hi[c] = min(i * S + D, V - S - IOTA)
    lines = {}
    for c in occ:
        lines.setdefault(c[1 - axis], []).append(c)
    for key in lines:
        lines[key].sort(key=lambda c: c[axis])
    gap = {}
    for key, cells in lines.items():
        for i1 in range(len(cells)):
            for i2 in range(i1 + 1, len(cells)):
                g = SIG0
                if wplus:
                    g = max(g, S + (i2 - i1 - 1))
                gap[(cells[i1], cells[i2])] = g
        if wplus:
            n = len(cells)
            for idx, c in enumerate(cells):
                lo[c] = max(lo[c], F(idx))
                hi[c] = min(hi[c], V - S - (n - 1 - idx))
    for key, cells in lines.items():
        for i2 in range(len(cells)):          # forward sweep
            for i1 in range(i2):
                lo[cells[i2]] = max(lo[cells[i2]], lo[cells[i1]] + gap[(cells[i1], cells[i2])])
        for i1 in reversed(range(len(cells))):  # backward sweep
            for i2 in range(i1 + 1, len(cells)):
                hi[cells[i1]] = min(hi[cells[i1]], hi[cells[i2]] - gap[(cells[i1], cells[i2])])
    for c in occ:
        assert lo[c] <= hi[c], ("empty corner range", c)
    return lo, hi


def x4_pieces(guar):
    """guar: list of open intervals (a,b).  Returns the list of maximal open intervals of
    {x in (0,V): #{(a,b): a < x < b} >= 4} and the closed complement pieces in [0,V]."""
    pts = sorted(set([F(0), V] + [e for iv in guar for e in iv if 0 <= e <= V]))

    def cnt(x):
        return sum(1 for (a, b) in guar if a < x < b)
    opens = []
    for a, b in zip(pts, pts[1:]):
        if cnt((a + b) / 2) >= 4:
            if opens and opens[-1][1] == a and cnt(a) >= 4:
                opens[-1] = (opens[-1][0], b)
            else:
                opens.append((a, b))
    comp = []
    cur = F(0)
    for a, b in opens:
        comp.append((cur, a))
        cur = b
    comp.append((cur, V))
    return opens, comp


def is_live(length):
    """length >= sqrt2 - gamma, decided exactly: (length + gamma)^2 >= 2."""
    return length + GAM > 0 and (length + GAM) ** 2 >= 2


def build(holes, wplus):
    holes = [tuple(h) for h in holes]
    occ = occupied(holes)
    st = {"holes": holes, "occ": occ, "keys": sorted("%d%d" % c for c in occ)}
    for axis in (0, 1):
        lo, hi = corner_bounds(occ, axis, False)     # components: plain W14 bounds (as C14X)
        guar = [(hi[c], lo[c] + S) for c in occ]
        opens, comp = x4_pieces(guar)
        hole_idx = sorted(set(h[axis] for h in holes))
        live = []
        for a, b in comp:
            if is_live(b - a):
                bands = [k for k in hole_idx if max(a, k * S + D) < min(b, (k + 1) * S)]
                assert bands, "live component without hole band"
                live.append((a, b, bands))
        st["opens%d" % axis] = opens
        st["live%d" % axis] = live
        st["w14_%d" % axis] = (lo, hi)
    bx = corner_bounds(occ, 0, wplus)
    by = corner_bounds(occ, 1, wplus)
    st["cbox"] = {}
    for c in occ:
        k = "%d%d" % c
        st["cbox"][k] = ((bx[0][c] + S / 2, bx[1][c] + S / 2), (by[0][c] + S / 2, by[1][c] + S / 2))
    return st


# ---------------------------------------------------------------- tilt enclosure
def tilt_box(m0, m1, sg):
    m0, m1 = F(m0), F(m1)
    assert 0 < m0 <= m1 <= MMAX and sg in (1, -1)

    def cosm(m):
        return (1 - m * m) / (1 + m * m)

    def sinm(m):
        return 2 * m / (1 + m * m)
    c = (cosm(m1), cosm(m0))            # cos decreasing in m on [0,1]
    a = (sinm(m0), sinm(m1))            # sin increasing in m on [0,1]
    wlo = min(cosm(m0) + sinm(m0), cosm(m1) + sinm(m1))   # w unimodal, max at m = sqrt2 - 1
    if m1 * m1 + 2 * m1 - 1 <= 0:        # m1 <= sqrt2 - 1: w increasing on the box
        whi = cosm(m1) + sinm(m1)
    elif m0 * m0 + 2 * m0 - 1 >= 0:      # m0 >= sqrt2 - 1: w decreasing on the box
        whi = cosm(m0) + sinm(m0)
    else:
        whi = R2HI
    w = (wlo, whi)

    def fw(x):
        return x - GAM * (x * x - 1)
    assert 2 * GAM * wlo > 1             # f decreasing in w on [wlo, whi]
    f = (fw(whi), fw(wlo))
    sa = a if sg > 0 else neg(a)
    u = (c, sa)
    v = (neg(sa), c)
    return {"c": c, "a": a, "w": w, "f": f, "u": u, "v": v, "sg": sg}


def side_normals(T, side):
    """Outward edge normals at the extreme vertex of `side` (L,R: leftmost/rightmost vertex, chord
    on a vertical line; B,T: lowest/highest vertex, chord on a horizontal line).  Returns
    (n_first, n_second): for L/R the normal bounding the chord from below, then from above;
    for B/T from the left, then from the right.  Decided by exact signs of the components."""
    cand = [T["u"], T["v"], (neg(T["u"][0]), neg(T["u"][1])), (neg(T["v"][0]), neg(T["v"][1]))]
    prim = 0 if side in "LR" else 1
    want = -1 if side in "LB" else 1
    sel = [n for n in cand if sign_of(n[prim]) == want]
    assert len(sel) == 2
    first = [n for n in sel if sign_of(n[1 - prim]) == -1]
    second = [n for n in sel if sign_of(n[1 - prim]) == 1]
    assert len(first) == 1 and len(second) == 1
    return first[0], second[0]
