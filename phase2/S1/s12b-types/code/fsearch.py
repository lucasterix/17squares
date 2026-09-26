"""p2-s12b-types  LAYER 1 (float search; proposes decisions only, nothing here is trusted).

Generalisation of a4b's search_bb.py (phase1/A/a4b-slot-exact, read-only; copy in ../inputs/):
  * every core square C has its own pose box  [x_C +- hx_C] x [y_C +- hy_C] x [th_C +- ht_C]  (centre need not be the
    E1 pose: used for the sub-boxes of square 12);
  * container bound Lmax is a parameter (default U + 1e-3);
  * the cell domain can be restricted (list of root cells).
Cells are dyadic boxes in integer units of 2^-16: x, y in [1/2, 17/4], theta in [-1, 5/8).
A cell is EXCLUDED if the square certainly leaves [0, Lmax]^2, or if for one core square C the disc test
(|d| < 1 for all poses) or the certain-overlap test of the SAT support form holds for all poses in cell x box(C).
Enclosures (Lemma encl of local_e1_v2.tex / slot_exact.tex Lemma 2), float with margin M = 1e-9.
"""
import numpy as np

S = 65536.0
M = 1e-9
S2 = np.sqrt(2.0)
LIP = S2 / 2        # Lipschitz constant of w(phi) = (|cos phi| + |sin phi|)/2
ROT = 1.0           # factor of the rotation terms ht*Dn (negative control TAMPER_CONST sets LIP = ROT = 0)


def cell_float(C):
    xc = (C[:, 0] + C[:, 1]) / (2 * S); hx = (C[:, 1] - C[:, 0]) / (2 * S)
    yc = (C[:, 2] + C[:, 3]) / (2 * S); hy = (C[:, 3] - C[:, 2]) / (2 * S)
    tc = (C[:, 4] + C[:, 5]) / (2 * S); ht = (C[:, 5] - C[:, 4]) / (2 * S)
    return xc, hx, yc, hy, tc, ht


def classify(C, coreboxes, Lmax, Lmin_free=None):
    """coreboxes: list of (i, xC, yC, thC, hxC, hyC, htC). Returns ex (bool), free (bool), wit (int16)."""
    xc, hx, yc, hy, tc, ht = cell_float(C)
    n = len(C)
    cq, sq = np.cos(tc), np.sin(tc)
    wq = (np.abs(cq) + np.abs(sq)) / 2
    wlb, wub = wq - LIP * ht, wq + S2 / 2 * ht
    wit = np.full(n, -1, np.int16)
    ex = (xc + hx - wlb < -M) | (xc - hx + wlb > Lmax + M) | (yc + hy - wlb < -M) | (yc - hy + wlb > Lmax + M)
    wit[ex] = 100
    Lf = Lmax - 0.06 if Lmin_free is None else Lmin_free
    free = (xc - hx - wub > M) & (xc + hx + wub < Lf - M) & (yc - hy - wub > M) & (yc + hy + wub < Lf - M)
    for (i, xC, yC, thC, hxC, hyC, htC) in coreboxes:
        cC, sC = np.cos(thC), np.sin(thC)
        dxc = xc - xC; dyc = yc - yC; rx = hx + hxC; ry = hy + hyC
        adx, ady = np.abs(dxc), np.abs(dyc)
        dlb = np.sqrt(np.maximum(adx - rx, 0) ** 2 + np.maximum(ady - ry, 0) ** 2)
        far = dlb > S2 + M
        idx = np.nonzero(~far & ~ex)[0]
        if len(idx) == 0:
            continue
        dxc, dyc, rx, ry = dxc[idx], dyc[idx], rx[idx], ry[idx]
        Dn = np.sqrt((np.abs(dxc) + rx) ** 2 + (np.abs(dyc) + ry) ** 2)
        disc = Dn < 1 - M
        ac, as_ = abs(cC), abs(sC)
        e1 = ac * rx + as_ * ry; e2 = as_ * rx + ac * ry
        pu = cC * dxc + sC * dyc; pv = -sC * dxc + cC * dyc
        cqi, sqi, hti = cq[idx], sq[idx], ht[idx]
        aq, asq = np.abs(cqi), np.abs(sqi)
        f1 = aq * rx + asq * ry; f2 = asq * rx + aq * ry
        qu = cqi * dxc + sqi * dyc; qv = -sqi * dxc + cqi * dyc
        AC = np.maximum(np.abs(pu) + e1, np.abs(pv) + e2) + ROT * htC * Dn
        AQ = np.maximum(np.abs(qu) + f1, np.abs(qv) + f2) + ROT * hti * Dn
        phi = tc[idx] - thC
        wp = (np.abs(np.cos(phi)) + np.abs(np.sin(phi))) / 2
        sep_ub = np.maximum(AC, AQ) - 0.5 - (wp - LIP * (hti + htC))
        exi = disc | (sep_ub < -M)
        ACl = np.maximum(np.abs(pu) - e1, np.abs(pv) - e2) - htC * Dn
        AQl = np.maximum(np.abs(qu) - f1, np.abs(qv) - f2) - hti * Dn
        sep_lb = np.maximum(ACl, AQl) - 0.5 - (wp + S2 / 2 * (hti + htC))
        newex = idx[exi]
        ex[newex] = True; wit[newex] = i
        fr = np.zeros(n, bool); fr[idx] = sep_lb > M; fr[np.nonzero(far)[0]] = True
        free &= fr
    free &= ~ex
    return ex, free, wit


def split(C):
    x0, x1, y0, y1, t0, t1 = C.T
    xm, ym, tm = (x0 + x1) // 2, (y0 + y1) // 2, (t0 + t1) // 2
    out = []
    for (a, b) in ((x0, xm), (xm, x1)):
        for (c, d) in ((y0, ym), (ym, y1)):
            for (e, f) in ((t0, tm), (tm, t1)):
                out.append(np.stack([a, b, c, d, e, f], 1))
    return np.concatenate(out) if len(C) else np.zeros((0, 6), np.int64)


def root_cells():
    h = 8192
    xs = np.arange(32768, 278528, h); ts = np.arange(-65536, 40960, h)
    X, Y, T = np.meshgrid(xs, xs, ts, indexing="ij")
    return np.stack([X.ravel(), X.ravel() + h, Y.ravel(), Y.ravel() + h, T.ravel(), T.ravel() + h], 1).astype(np.int64)


def run_tree(cells, coreboxes, Lmax, maxlev, verbose=False, t0=None):
    """returns list of levels (cells, status, wit); status 0 excluded, 1 free, 2 split, 3 kept leaf"""
    import time
    levels = []
    for lev in range(maxlev + 1):
        ex, fr, wit = classify(cells, coreboxes, Lmax)
        und = ~ex & ~fr
        st = np.zeros(len(cells), np.int8)
        st[fr] = 1
        st[und] = 3 if lev == maxlev else 2
        levels.append((cells, st, wit))
        if verbose:
            print("  level %d: cells %d excluded %d free %d undecided %d (%.1fs)" % (
                lev, len(cells), ex.sum(), fr.sum(), und.sum(), time.time() - t0), flush=True)
        if lev < maxlev:
            cells = split(cells[und])
    return levels


def kept_of(levels):
    return np.concatenate([l[0][(l[1] == 1) | (l[1] == 3)] for l in levels])


def hull_diam(K):
    """float diameter of the union of the centre boxes of cells K (via corner points + convex hull)"""
    from scipy.spatial import ConvexHull
    P = np.concatenate([np.stack([K[:, a], K[:, b]], 1) for a in (0, 1) for b in (2, 3)]).astype(np.float64) / S
    P = np.unique(P, axis=0)
    if len(P) < 3:
        return 0.0
    H = P[ConvexHull(P).vertices]
    D = np.sqrt(((H[:, None, :] - H[None, :, :]) ** 2).sum(-1))
    k = np.unravel_index(np.argmax(D), D.shape)
    return float(D.max()), H[k[0]], H[k[1]]
