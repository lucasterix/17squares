"""jx_geom.py -- exact (Fraction) geometry of R AND X for family A-JX.

Written for worker joint-x-decide (Team A run 20260923-01).  No code imported
from the producers (structural-alternative/struct_lemma.py, joint-budget
myR.py, family-C pairgeom.py); the definitions follow STRUCT.md (Lemma W,
Theorem X) and family C's R, re-derived in JX.md.

Scale: V = 11689/2500, gamma = V - 4, core side s (official 3937/4000 or the
alternate 12303/12500), d = V - 4s, iota = (1-s)/2, sigma0 = 1 - d/64,
delta0 = sigma0 - s.

kappa is given as a list of pieces [(lo, hi, value)] covering I = (d, s) in
order (open pieces; breakpoints are non-generic phases), values nondecreasing.

Conventions: cores and bands are OPEN; windows H_m = [m, m+gamma] CLOSED;
chords are OPEN interior chords; sup over an open knot-free sub-interval is the
max of the two one-sided affine limits.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
GAMMA = V - 4


class Scale:
    def __init__(self, s=Fr(3937, 4000)):
        s = Fr(s)
        self.s = s
        self.d = V - 4 * s
        assert 0 < self.d < s < 1 and 4 * s < V < 5 * s
        self.iota = (1 - s) / 2
        self.sigma0 = 1 - self.d / 64
        self.delta0 = self.sigma0 - s
        assert self.delta0 > 0


OFFICIAL = Scale()
ALT = Scale(Fr(12303, 12500))


# ------------------------------------------------------------------ intervals
def norm(ivs):
    ivs = sorted((lo, hi) for lo, hi in ivs if lo < hi)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1]:
            if hi > out[-1][1]:
                out[-1] = (out[-1][0], hi)
        else:
            out.append((lo, hi))
    return out


def meet(A, B):
    return norm([(max(a[0], b[0]), min(a[1], b[1])) for a in A for b in B])


def minus(A, B):
    """A minus closure-free B (open intervals): returns open pieces of A \\ B
    (points of B's endpoints are removed as well; harmless for sup checks)."""
    out = []
    for lo, hi in A:
        cur = [(lo, hi)]
        for blo, bhi in B:
            nxt = []
            for clo, chi in cur:
                if bhi <= clo or blo >= chi:
                    nxt.append((clo, chi))
                    continue
                if clo < blo:
                    nxt.append((clo, blo))
                if bhi < chi:
                    nxt.append((bhi, chi))
            cur = nxt
        out += cur
    return norm(out)


# ------------------------------------------------------------------ kappa
def kappa_const(sc, k):
    return [(sc.d, sc.s, k)]


def kappa_pieces(sc, breaks):
    """breaks = [a1, a2, a3] (kappa = k on (a_k, a_{k+1}), a0 = d, a4 = s); empty pieces dropped."""
    a = [sc.d] + [Fr(t) for t in breaks] + [sc.s]
    return [(a[k], a[k + 1], k) for k in range(4) if a[k] < a[k + 1]]


def kappa_admissible(sc, pieces):
    """Corollary K (a),(b): consecutive nonempty pieces have values k, k+1; the
    phase distance of two consecutive jumps is >= delta0.  Returns (ok, reason)."""
    for (l1, h1, v1), (l2, h2, v2) in zip(pieces, pieces[1:]):
        if not (h1 == l2 and v2 == v1 + 1):
            return False, "jump by %d at %s" % (v2 - v1, h1)
    jumps = [p[1] for p in pieces[:-1]]
    for j1, j2 in zip(jumps, jumps[1:]):
        if j2 - j1 < sc.delta0:
            return False, "consecutive jumps closer than delta0"
    return True, ""


def core_index(i, kap):
    """i-th smallest (i = 1,2,3) element of {0,1,2,3} \\ {kap}."""
    return [k for k in range(4) if k != kap][i - 1]


# ------------------------------------------------------------------ Lemma W bounds
def full_row_bounds(sc):
    """W3: P^-_k = ks + iota + k delta0 <= p_{k,l} <= P^+_k = ks + d - iota - (3-k) delta0."""
    s, d, io, de = sc.s, sc.d, sc.iota, sc.delta0
    return [(k * s + io + k * de, k * s + d - io - (3 - k) * de) for k in range(4)]


def G_sets(sc):
    """G_k = (P^+_k, P^-_k + s): x-range contained in all three full-row cores of column k."""
    return [(Pp, Pm + sc.s) for (Pm, Pp) in full_row_bounds(sc)]


def row_r_bounds(sc, pieces):
    """W4: m_i = inf_a (k_i(a) s + a), M_i = sup_a (k_i(a) s + a), recursion
    L_1 = max(M_1 - s, iota), L_{i+1} = max(M_{i+1} - s, L_i + sigma0),
    U_3 = min(m_3, V - s - iota), U_i = min(m_i, U_{i+1} - sigma0)."""
    s = sc.s
    m, M = {}, {}
    for i in (1, 2, 3):
        m[i] = min(core_index(i, v) * s + lo for lo, hi, v in pieces)
        M[i] = max(core_index(i, v) * s + hi for lo, hi, v in pieces)
    L, U = {}, {}
    L[1] = max(M[1] - s, sc.iota)
    for i in (2, 3):
        L[i] = max(M[i] - s, L[i - 1] + sc.sigma0)
    U[3] = min(m[3], V - s - sc.iota)
    for i in (2, 1):
        U[i] = min(m[i], U[i + 1] - sc.sigma0)
    return m, M, L, U


def X_sets(sc, pieces):
    """X_3 = U_k G_k ; X_4 = X_3 cap U_i (U_i, L_i + s)."""
    X3 = norm(G_sets(sc))
    m, M, L, U = row_r_bounds(sc, pieces)
    strips = norm([(U[i], L[i] + sc.s) for i in (1, 2, 3)])
    return X3, meet(X3, strips), (m, M, L, U)


def W5_bounds(sc, r):
    """Q^-_l, Q^+_l for full rows l != r (chain through consecutive full rows only)."""
    s, d, io, sg = sc.s, sc.d, sc.iota, sc.sigma0
    Qm, Qp = {}, {}
    for l in range(4):
        if l == r:
            continue
        if l == 0:
            Qm[l] = io
        elif l - 1 == r:
            Qm[l] = l * s
        else:
            Qm[l] = max(l * s, Qm[l - 1] + sg)
    for l in (3, 2, 1, 0):
        if l == r:
            continue
        if l == 3:
            Qp[l] = V - s - io
        elif l + 1 == r:
            Qp[l] = l * s + d
        else:
            Qp[l] = min(l * s + d, Qp[l + 1] - sg)
    return Qm, Qp


def Y4_set(sc, r):
    Qm, Qp = W5_bounds(sc, r)
    return norm([(Qp[l], Qm[l] + sc.s) for l in range(4) if l != r])


def classical_full(sc, pieces):
    """R's full column set {a + ks : a in I, kappa(a) != k} as open pieces."""
    out = []
    for k in range(4):
        for lo, hi, v in pieces:
            if v != k:
                out.append((k * sc.s + lo, k * sc.s + hi))
    return norm(out)


# ------------------------------------------------------------------ squares and chords
def frame_from_m(m, sigma):
    m = Fr(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sigma * a)


def verts(z, u):
    x, y = z
    c, sn = u
    assert c * c + sn * sn == 1
    return [(x + (e1 * c - e2 * sn) / 2, y + (e1 * sn + e2 * c) / 2)
            for e1, e2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]


def chord_lims(P, axis, p, q):
    """Open chord of the convex quadrilateral P on lines {coord_axis = t},
    t in the knot-free open interval (p, q).  Returns ((lo_p, hi_p), (lo_q, hi_q))
    one-sided limits, or None if the lines miss the interior."""
    o = 1 - axis
    mid = (p + q) / 2
    if not (min(v[axis] for v in P) < mid < max(v[axis] for v in P)):
        return None
    ep, eq = [], []
    for i in range(4):
        A, B = P[i], P[(i + 1) % 4]
        if A[axis] == B[axis]:
            continue
        if min(A[axis], B[axis]) < mid < max(A[axis], B[axis]):
            sl = (B[o] - A[o]) / (B[axis] - A[axis])
            ep.append(A[o] + (p - A[axis]) * sl)
            eq.append(A[o] + (q - A[axis]) * sl)
    assert len(ep) == 2
    return (min(ep), max(ep)), (min(eq), max(eq))


def window_signed(ch, gamma):
    """min over m of max violation for both limit chords to lie in [m, m+gamma]."""
    (lp, hp), (lq, hq) = ch
    return min(max(m - lp, m - lq, hp - m - gamma, hq - m - gamma) for m in range(5))


def fat_len(u, gamma=GAMMA):
    w = abs(u[0]) + abs(u[1])
    return w - gamma * (w * w - 1)


# ------------------------------------------------------------------ R AND X evaluator
def evaluate_RX(sc, sq1, sq2, r, pieces, with_R=True):
    """All atoms of R AND X for two squares (z, u), missing row r and kappa pieces.
    Returns list of (name, signed); witness iff every signed value <= 0.
    Atoms: container; disjointness (SAT); Corollary K admissibility; W4 feasibility
    (L_i <= U_i); X_4 pieces: window per square + sum <= gamma; X_3 \\ X_4 pieces:
    sum <= gamma + 1; Y_4 pieces: window + sum <= gamma; C_r: sum <= gamma + 1.
    With with_R, family C's R atoms are evaluated too (they are implied by the
    X atoms when X_4 contains R's full set, which is asserted)."""
    L0 = 4 * sc.s + sc.d
    gamma = L0 - 4
    out = []
    P1, P2 = verts(*sq1), verts(*sq2)
    for j, P in ((1, P1), (2, P2)):
        for i, v in enumerate(P):
            out.append((f"container Q{j} v{i}", max(-v[0], -v[1], v[0] - L0, v[1] - L0)))
    normals = [sq1[1], (-sq1[1][1], sq1[1][0]), sq2[1], (-sq2[1][1], sq2[1][0])]
    best = None
    for n in normals:
        p1 = [v[0] * n[0] + v[1] * n[1] for v in P1]
        p2 = [v[0] * n[0] + v[1] * n[1] for v in P2]
        g = max(min(p2) - max(p1), min(p1) - max(p2))
        best = g if best is None or g > best else best
    out.append(("disjoint (neg. best SAT gap)", -best))
    ok, why = kappa_admissible(sc, pieces)
    out.append(("CorK admissible " + why, Fr(0) if ok else Fr(1)))
    X3, X4, (m, M, L, U) = X_sets(sc, pieces)
    for i in (1, 2, 3):
        out.append((f"W4 L{i}<=U{i}", L[i] - U[i]))
    Y4 = Y4_set(sc, r)
    # containment sanity (Theorem X(5)): classical full sets inside X_4 / Y_4
    assert minus(classical_full(sc, pieces), X4) == [], "X_4 must contain R's full set"
    assert minus([(l * sc.s + sc.d, (l + 1) * sc.s) for l in range(4) if l != r], Y4) == []
    pieces_x = [(lo, hi, "X4") for lo, hi in X4] + [(lo, hi, "X3-X4") for lo, hi in minus(X3, X4)]
    pieces_y = [(lo, hi, "Y4") for lo, hi in Y4] + [(r * sc.s + sc.d, (r + 1) * sc.s, "Cr")]
    if with_R:
        for k in range(4):
            for lo, hi, v in pieces:
                pieces_x.append((k * sc.s + lo, k * sc.s + hi, "Rfull" if v != k else "Rmiss"))
        for l in range(4):
            pieces_y.append((l * sc.s + sc.d, (l + 1) * sc.s, "Rfull" if l != r else "Rmiss"))
    for axis, plist in ((0, pieces_x), (1, pieces_y)):
        kn = sorted({v[axis] for v in P1 + P2})
        for lo, hi, kind in plist:
            cuts = sorted({lo, hi} | {t for t in kn if lo < t < hi})
            full = kind in ("X4", "Y4", "Rfull")
            budget = gamma if full else gamma + 1
            for p, q in zip(cuts, cuts[1:]):
                chs = [chord_lims(P, axis, p, q) for P in (P1, P2)]
                if all(c is None for c in chs):
                    continue
                sp = sum(c[0][1] - c[0][0] for c in chs if c)
                sq = sum(c[1][1] - c[1][0] for c in chs if c)
                tag = ("col" if axis == 0 else "row") + f" {kind} ({float(p):.5f},{float(q):.5f})"
                out.append((tag + " sum", max(sp, sq) - budget))
                if full:
                    for j, c in enumerate(chs, 1):
                        if c:
                            out.append((tag + f" window Q{j}", window_signed(c, gamma)))
    return out


def summary(atoms):
    bad = [(n, v) for n, v in atoms if v > 0]
    return {"atoms": len(atoms), "violated": len(bad),
            "max_excess": max([v for _, v in bad], default=Fr(0)),
            "worst": sorted(bad, key=lambda t: -t[1])[:4]}
