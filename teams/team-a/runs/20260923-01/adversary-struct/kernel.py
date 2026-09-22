"""Independent exact kernel for the adversary audit of TEAM-A-R01-STRUCT.

Written from scratch by worker adversary-struct (Team A run 20260923-01).
Nothing is imported from the producer's struct_lemma.py.  All arithmetic is
fractions.Fraction; there are no floats in any decision.

Conventions (as in STRUCT.md / TOKEN_STRUCTURE.tex):
  V = 11689/2500, gamma = V - 4, core side s, d = V - 4s, I = (d, s),
  C_k = (ks + d, (k+1)s), iota = (1-s)/2, sigma0 = 1 - d/64, delta0 = sigma0 - s.
  Open intervals are pairs (lo, hi) with lo < hi.  kappa is a nondecreasing
  step function on I given by breakpoints a1 <= a2 <= a3 in [d, s]:
  kappa = k on (a_k, a_{k+1}) with a_0 = d, a_4 = s (empty pieces allowed).
"""
from fractions import Fraction as F

V = F(11689, 2500)
GAMMA = V - 4
S_OFF = F(3937, 4000)
S_ALT = F(12303, 12500)


class Scale:
    def __init__(self, s):
        self.s = F(s)
        self.d = V - 4 * self.s
        self.iota = (1 - self.s) / 2
        self.sigma0 = 1 - self.d / 64
        self.delta0 = self.sigma0 - self.s
        self.I = (self.d, self.s)

    def C(self, k):
        return (k * self.s + self.d, (k + 1) * self.s)


# ---------------------------------------------------------------- intervals
def norm(ivs):
    """Union of open intervals -> sorted disjoint list. Touching open
    intervals (a,b),(b,c) are NOT merged (the point b is missing)."""
    ivs = sorted((lo, hi) for lo, hi in ivs if lo < hi)
    out = []
    for lo, hi in ivs:
        if out and lo < out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def inter(A, B):
    out = []
    for a0, a1 in A:
        for b0, b1 in B:
            lo, hi = max(a0, b0), min(a1, b1)
            if lo < hi:
                out.append((lo, hi))
    return norm(out)


def length(A):
    return sum((hi - lo for lo, hi in A), F(0))


def contains(A, J):
    """open interval J contained in the union A (J must lie in one component
    or in touching components; we only need one-component containment)."""
    return any(lo <= J[0] and J[1] <= hi for lo, hi in A)


def member(A, x):
    return any(lo < x < hi for lo, hi in A)


# ------------------------------------------------------- W3: full-row ranges
def full_row_range(sc, k):
    """(P^-_k, P^+_k) from W1 + W2 chained along a full row (own derivation):
    p_0 >= iota, p_j - p_{j-1} >= sigma0, p_3 + s <= V - iota."""
    lo = sc.iota + k * sc.sigma0
    hi = (V - sc.s - sc.iota) - (3 - k) * sc.sigma0
    return lo, hi


def G(sc, k):
    lo, hi = full_row_range(sc, k)
    return (hi, lo + sc.s)


def X3(sc):
    return norm([G(sc, k) for k in range(4)])


# ------------------------------------------------ W5: full-row vertical ranges
def full_row_vertical(sc, r):
    """Q^-_l, Q^+_l for full rows l != r, chaining only through consecutive
    full rows; cor:packing range [ls, ls+d] always applies."""
    lo, hi = {}, {}
    for l in range(4):
        if l == r:
            continue
        cand = [l * sc.s]
        if l == 0:
            cand.append(sc.iota)
        elif l - 1 != r:
            cand.append(lo[l - 1] + sc.sigma0)
        lo[l] = max(cand)
    for l in range(3, -1, -1):
        if l == r:
            continue
        cand = [l * sc.s + sc.d]
        if l == 3:
            cand.append(V - sc.s - sc.iota)
        elif l + 1 != r:
            cand.append(hi[l + 1] - sc.sigma0)
        hi[l] = min(cand)
    return lo, hi


def Y4(sc, r):
    lo, hi = full_row_vertical(sc, r)
    return norm([(hi[l], lo[l] + sc.s) for l in lo])


# ------------------------------------------------ W4: exceptional-row cores
def kappa_pieces(sc, br):
    a = [sc.d] + list(br) + [sc.s]
    assert all(a[i] <= a[i + 1] for i in range(4)), "breakpoints must be nondecreasing"
    return [(k, a[k], a[k + 1]) for k in range(4) if a[k] < a[k + 1]]


def core_index(i, kap):
    """probe index of the i-th (1-based, left to right) row-r core when the
    missing column is kap: i-th smallest element of {0,1,2,3} minus {kap}."""
    rest = [k for k in range(4) if k != kap]
    return rest[i - 1]


def row_r_m_M(sc, br):
    """m_i = inf, M_i = sup over generic phases of k_i(a) s + a, computed
    piece by piece (inf/sup of an affine function over an open piece)."""
    pcs = kappa_pieces(sc, br)
    m, M = {}, {}
    for i in (1, 2, 3):
        vals_lo = [core_index(i, k) * sc.s + lo for k, lo, hi in pcs]
        vals_hi = [core_index(i, k) * sc.s + hi for k, lo, hi in pcs]
        m[i], M[i] = min(vals_lo), max(vals_hi)
    return m, M


def row_r_bounds(sc, br):
    m, M = row_r_m_M(sc, br)
    L, U = {}, {}
    L[1] = max(M[1] - sc.s, sc.iota)
    L[2] = max(M[2] - sc.s, L[1] + sc.sigma0)
    L[3] = max(M[3] - sc.s, L[2] + sc.sigma0)
    U[3] = min(m[3], V - sc.s - sc.iota)
    U[2] = min(m[2], U[3] - sc.sigma0)
    U[1] = min(m[1], U[2] - sc.sigma0)
    return m, M, L, U


def feasible_W4(sc, br):
    _, _, L, U = row_r_bounds(sc, br)
    return all(L[i] <= U[i] for i in (1, 2, 3))


def row_r_cover(sc, br):
    _, _, L, U = row_r_bounds(sc, br)
    return norm([(U[i], L[i] + sc.s) for i in (1, 2, 3)])


def X4(sc, br):
    return inter(X3(sc), row_r_cover(sc, br))


def jumps(sc, br):
    """list of (position, from, to) for the jumps of kappa between consecutive
    NONEMPTY pieces."""
    pcs = kappa_pieces(sc, br)
    return [(pcs[j][2], pcs[j][0], pcs[j + 1][0]) for j in range(len(pcs) - 1)]


def K_violation(sc, br):
    js = jumps(sc, br)
    if any(b - a >= 2 for _, a, b in js):
        return "skip"
    for (p1, a1, b1), (p2, a2, b2) in zip(js, js[1:]):
        if b1 == a2 and p2 - p1 < sc.delta0:
            return "close"
    return None


def classical_full(sc, br):
    """closure-free description of {a + ks : a generic, k != kappa(a)}:
    union over pieces (k0, lo, hi) of (lo + ks, hi + ks) for k != k0."""
    out = []
    for k0, lo, hi in kappa_pieces(sc, br):
        for k in range(4):
            if k != k0:
                out.append((lo + k * sc.s, hi + k * sc.s))
    return norm(out)


# ------------------------------------------------------------ square geometry
def check_frame(u):
    c, sn = F(u[0]), F(u[1])
    assert c * c + sn * sn == 1, "frame must be exactly orthonormal"
    return c, sn


def verts(z, u):
    c, sn = check_frame(u)
    x, y = F(z[0]), F(z[1])
    e1, e2 = (c / 2, sn / 2), (-sn / 2, c / 2)
    return [(x + a * e1[0] + b * e2[0], y + a * e1[1] + b * e2[1])
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def closed_chord(P, axis, t):
    """closed segment P ∩ {coord_axis = t} as (lo, hi) in the other
    coordinate, or None if empty.  axis = 0: vertical line x = t."""
    o = 1 - axis
    pts = []
    n = len(P)
    for j in range(n):
        A, B = P[j], P[(j + 1) % n]
        if A[axis] == B[axis]:
            if A[axis] == t:
                pts += [A[o], B[o]]
            continue
        lo, hi = min(A[axis], B[axis]), max(A[axis], B[axis])
        if lo <= t <= hi:
            lam = (t - A[axis]) / (B[axis] - A[axis])
            pts.append(A[o] + lam * (B[o] - A[o]))
    if not pts:
        return None
    return (min(pts), max(pts))


def chord(P, axis, t):
    """interior chord: the open segment int(P) ∩ line, returned by its
    closure (lo, hi); None if the line misses int(P) (t outside the OPEN
    projection).  Its length equals the closed chord length there."""
    xs = [p[axis] for p in P]
    if not (min(xs) < t < max(xs)):
        return None
    return closed_chord(P, axis, t)


def chord_len(P, axis, t):
    ch = chord(P, axis, t)
    return F(0) if ch is None else ch[1] - ch[0]


def superlevel(P, axis, level):
    """open interval {t : interior chord length > level}; the length is
    piecewise affine between knots (vertex coordinates) and concave on the
    open projection; knot values are the one-sided limits = closed chords."""
    ks = sorted(set(p[axis] for p in P))
    vals = []
    for t in ks:
        cc = closed_chord(P, axis, t)
        vals.append(F(0) if cc is None else cc[1] - cc[0])
    def crossing(j):
        t0, t1, v0, v1 = ks[j], ks[j + 1], vals[j], vals[j + 1]
        return t0 + (level - v0) * (t1 - t0) / (v1 - v0)
    if vals[0] > level:
        left = ks[0]
    else:
        j = 0
        while not (vals[j + 1] > level):
            j += 1
        left = crossing(j)
    if vals[-1] > level:
        right = ks[-1]
    else:
        j = len(ks) - 2
        while not (vals[j] > level):
            j -= 1
        right = crossing(j)
    assert left < right
    return (left, right)


def width(u):
    c, sn = check_frame(u)
    return abs(c) + abs(sn)


def fat_len(u, level=GAMMA):
    w = width(u)
    return w - level * (w * w - 1)


def interiors_disjoint(P, Q):
    """exact SAT: interiors of convex polygons P, Q are disjoint iff some
    edge normal of P or Q has projection intervals meeting in at most a point."""
    for poly in (P, Q):
        n = len(poly)
        for j in range(n):
            A, B = poly[j], poly[(j + 1) % n]
            nx, ny = B[1] - A[1], A[0] - B[0]
            pa = [nx * p[0] + ny * p[1] for p in P]
            pb = [nx * p[0] + ny * p[1] for p in Q]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return True
    return False


def inside_box(P, L=V):
    return all(0 <= p[0] <= L and 0 <= p[1] <= L for p in P)


def fr(x):
    return str(x)
