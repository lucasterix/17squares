"""p2-s12b-types: copy of a4b combin.py (phase1/A/a4b-slot-exact) with two changes:
  (1) the 4-region is  { cell centre c : 16 c_x + 19 c_y > 71  and  c_y > 27/20 }  (an oblique split roughly
      perpendicular to the slide direction u_B of squares 4 and 13; a4b used c_x > 5/2), any partition is sound;
  (2) the 4-region capacity test uses the exact diameter of the union of the closed centre boxes of the 4-region
      cells (convex hull of the box corners in exact integers), instead of the bounding-box diagonal.
Original docstring follows.
a4b-slot-exact: exact integer combinatorics shared by search and checker (no floating point decisions).

Units: all cell coordinates are int64 in units of 2^-16; theta cells live in [-1, 5/8] (units -65536..40960).
Steps:
  split_regions : kept cells -> 4-region (cell centre x > 5/2 and y > 27/20) and pocket (the rest)
  diam_ok       : exact test that the 4-region centre bounding box has diameter < 1
  grid_cover    : pocket centre set covered by closed grid squares of side 1/64
  far_graph     : A[i,j] = 'the two grid squares can contain points at distance >= 1' (exact integers)
  clusters      : grid squares lying in some triangle of A, 8-connected components; PASS iff exactly 3
                  components and no A-edge inside a component (then every triangle, in particular the three
                  pocket squares, meets each component exactly once, and A has no 4-clique)
"""
import numpy as np

S = 65536
G = 1024            # grid side 1/64
TH0 = -65536        # theta offset


SPLIT_A, SPLIT_B, SPLIT_C = 16, 19, 71      # 4-region: A*cx + B*cy > C  (and cy > 27/20)


def split_regions(K):
    # cell centre = (x0+x1)/(2S): A*(x0+x1) + B*(y0+y1) > 2*C*S  <=>  A*cx + B*cy > C   (exact int64)
    in4 = (SPLIT_A * (K[:, 0] + K[:, 1]) + SPLIT_B * (K[:, 2] + K[:, 3]) > 2 * SPLIT_C * S) & ((K[:, 2] + K[:, 3]) * 20 > 54 * S)
    return K[in4], K[~in4]


def _hull(points):
    """exact convex hull (Andrew monotone chain) of integer points (list of (x, y) Python ints)"""
    P = sorted(set(points))
    if len(P) <= 2:
        return P
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower = []
    for p in P:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(P):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def hull_diam_ok(K4):
    """exact: max squared distance between points of the union of the closed centre boxes [x0,x1]x[y0,y1] of the cells
    K4 (integers, units 2^-16) is < S^2 (i.e. diameter < 1).  The union lies in the convex hull of all box corners and
    the diameter of a convex polygon is attained at two of its vertices.  Returns (ok, diam_float, hull size)."""
    # corners of all boxes
    C = np.concatenate([np.stack([K4[:, a], K4[:, b]], 1) for a in (0, 1) for b in (2, 3)])
    C = np.unique(C, axis=0)
    # exact reduction: for each x keep min and max y (hull vertices are among these)
    order = np.lexsort((C[:, 1], C[:, 0]))
    C = C[order]
    first = np.ones(len(C), bool); first[1:] = C[1:, 0] != C[:-1, 0]
    last = np.ones(len(C), bool); last[:-1] = C[1:, 0] != C[:-1, 0]
    C = C[first | last]
    H = _hull([(int(a), int(b)) for a, b in C.tolist()])
    best = 0
    for i in range(len(H)):
        for j in range(i + 1, len(H)):
            d = (H[i][0] - H[j][0]) ** 2 + (H[i][1] - H[j][1]) ** 2
            if d > best:
                best = d
    return best < S * S, (best ** 0.5) / S, len(H)


def diam_ok(K4):
    dx = int(K4[:, 1].max() - K4[:, 0].min()); dy = int(K4[:, 3].max() - K4[:, 2].min())
    return dx * dx + dy * dy < S * S, (dx / S, dy / S, ((dx * dx + dy * dy) ** 0.5) / S)


def grid_cover(KP):
    """dict (i,j) -> list of cell indices whose closed centre box meets the closed grid square (i,j)"""
    i0 = KP[:, 0] // G; i1 = KP[:, 1] // G; j0 = KP[:, 2] // G; j1 = KP[:, 3] // G
    occ = {}
    for n in range(len(KP)):
        for i in range(int(i0[n]), int(i1[n]) + 1):
            for j in range(int(j0[n]), int(j1[n]) + 1):
                occ.setdefault((i, j), []).append(n)
    return occ


def far_graph(keys):
    C = np.array(keys, np.int64)
    di = np.abs(C[:, None, 0] - C[None, :, 0]) + 1; dj = np.abs(C[:, None, 1] - C[None, :, 1]) + 1
    return (di * di + dj * dj) >= (S // G) ** 2       # max distance >= 1  <=>  g^2((|di|+1)^2+(|dj|+1)^2) >= 1


def clusters(occ):
    keys = sorted(occ)
    A = far_graph(keys)
    Af = A.astype(np.float64)
    T = Af @ Af                  # integer counts < 2^53: exact
    part = ((T > 0.5) & A).any(1)
    # 8-connected components of the part cells (own union-find)
    idx = {k: n for n, k in enumerate(keys)}
    par = list(range(len(keys)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for n, (i, j) in enumerate(keys):
        if not part[n]:
            continue
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                m = idx.get((i + di, j + dj))
                if m is not None and part[m]:
                    ra, rb = find(n), find(m)
                    if ra != rb:
                        par[ra] = rb
    roots = sorted({find(n) for n in range(len(keys)) if part[n]})
    comp = {r: [n for n in range(len(keys)) if part[n] and find(n) == r] for r in roots}
    inner = {r: bool(A[np.ix_(c, c)].any()) for r, c in comp.items()}
    # order components by their minimal grid x index (then y)
    order = sorted(roots, key=lambda r: (min(keys[n][0] for n in comp[r]), min(keys[n][1] for n in comp[r])))
    comps = [[keys[n] for n in comp[r]] for r in order]
    ok = (len(roots) == 3) and not any(inner.values())
    return ok, comps, dict(ncover=len(keys), npart=int(part.sum()), ncomp=len(roots), inner_edges=[inner[r] for r in order])


def candidates(KP, occ, comp):
    s = set()
    for key in comp:
        s.update(occ[key])
    return KP[sorted(s)]


def to_bins(K, bxy, bt):
    """closed cells -> set of closed bins (dyadic, aligned) covering them; returns unique (n,3) int64"""
    out = []
    i0 = K[:, 0] // bxy; i1 = (K[:, 1] - 1) // bxy
    j0 = K[:, 2] // bxy; j1 = (K[:, 3] - 1) // bxy
    k0 = (K[:, 4] - TH0) // bt; k1 = (K[:, 5] - TH0 - 1) // bt
    ni, nj, nk = i1 - i0 + 1, j1 - j0 + 1, k1 - k0 + 1
    for di in range(int(ni.max())):
        for dj in range(int(nj.max())):
            for dk in range(int(nk.max())):
                m = (di < ni) & (dj < nj) & (dk < nk)
                out.append(np.stack([i0[m] + di, j0[m] + dj, k0[m] + dk], 1))
    return np.unique(np.concatenate(out), axis=0)


def bin_boxes(B, lev, bxy, bt):
    """integer boxes (n,6) of octree nodes B (n,3) at level lev"""
    s = 1 << lev
    x0 = B[:, 0] * s * bxy; y0 = B[:, 1] * s * bxy; t0 = B[:, 2] * s * bt + TH0
    return np.stack([x0, x0 + s * bxy, y0, y0 + s * bxy, t0, t0 + s * bt], 1)
