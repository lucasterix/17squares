"""a4b-slot-exact: exact integer combinatorics shared by search and checker (no floating point decisions).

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


def split_regions(K):
    in4 = ((K[:, 0] + K[:, 1]) > 5 * S) & ((K[:, 2] + K[:, 3]) * 20 > 54 * S)
    return K[in4], K[~in4]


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
