"""a4b-slot-exact LAYER 1, step 1: single-square exclusion branch and bound (float search, own code).

Decisions made here are NOT trusted: every exclusion is re-verified in arb by check_bb.py.
Cells are dyadic boxes in integer units of 2^-16: x, y in [1/2, 17/4] (covers [1/2, U+1e-4-1/2]),
theta in [-1, 5/8] (length > pi/2, so every pose has a representative).  Level 0 cell = 1/8 in all three
coordinates; each split halves all three.  A cell is EXCLUDED if
  (container)  the square certainly sticks out of [0, Lmax]^2, Lmax = U + 1e-4, or
  (core i)     for all poses in the cell and all poses of core square i within rho of E1 the interiors
               intersect: disc test |d| < 1, or the exact SAT reformulation
               max_{lines} [ n.(a_other - a_owner) - 1/2 - w(phi) ] < 0,  w(phi) = (|cos phi|+|sin phi|)/2,
               enclosed by first-order bounds (see check_bb.py for the exact inequalities).
FREE cells (certainly feasible w.r.t. every single-square constraint) are kept without refinement.
Output: cert_bb_rho<rho>.npz with per-level arrays (cells, status, witness).
Usage: python search_bb.py rho maxlev [drop_core]"""
import numpy as np, sys, time, os
from e1arb import SQ, CORE, U, fl

rho = float(sys.argv[1]); maxlev = int(sys.argv[2])
drop = int(sys.argv[3]) if len(sys.argv) > 3 else -1
CORES = [i for i in CORE if i != drop]
S = 65536.0
Lmax = fl(U) + 1e-4
Lmin = fl(U) - 0.05          # only used for the FREE shortcut (never affects soundness)
M = 1e-9
S2 = np.sqrt(2.0)
TC = os.environ.get("TAMPER_CONST")          # negative control: drop the rotation/Lipschitz terms (INVALID enclosure)
LIP = 0.0 if TC else S2 / 2                  # Lipschitz constant of w
ROT = 0.0 if TC else 1.0                     # factor of the rotation terms rho*|D|, ht*|D|
cdat = [(i, fl(SQ[i]["x"]), fl(SQ[i]["y"]), fl(SQ[i]["th"]), fl(SQ[i]["c"]), fl(SQ[i]["s"])) for i in CORES]


def classify(C):
    xc = (C[:, 0] + C[:, 1]) / (2 * S); hx = (C[:, 1] - C[:, 0]) / (2 * S)
    yc = (C[:, 2] + C[:, 3]) / (2 * S); hy = (C[:, 3] - C[:, 2]) / (2 * S)
    tc = (C[:, 4] + C[:, 5]) / (2 * S); ht = (C[:, 5] - C[:, 4]) / (2 * S)
    n = len(C)
    cq, sq = np.cos(tc), np.sin(tc)
    wq = (np.abs(cq) + np.abs(sq)) / 2
    wlb, wub = wq - S2 / 2 * ht, wq + S2 / 2 * ht
    wit = np.full(n, -1, np.int16)
    ex = (xc + hx - wlb < -M) | (xc - hx + wlb > Lmax + M) | (yc + hy - wlb < -M) | (yc - hy + wlb > Lmax + M)
    wit[ex] = 100
    free = (xc - hx - wub > M) & (xc + hx + wub < Lmin - M) & (yc - hy - wub > M) & (yc + hy + wub < Lmin - M)
    for (i, xC, yC, thC, cC, sC) in cdat:
        dxc = xc - xC; dyc = yc - yC; rx = hx + rho; ry = hy + rho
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
        AC = np.maximum(np.abs(pu) + e1, np.abs(pv) + e2) + ROT * rho * Dn
        AQ = np.maximum(np.abs(qu) + f1, np.abs(qv) + f2) + ROT * hti * Dn
        phi = tc[idx] - thC
        wp = (np.abs(np.cos(phi)) + np.abs(np.sin(phi))) / 2
        sep_ub = np.maximum(AC, AQ) - 0.5 - (wp - LIP * (hti + rho))
        exi = disc | (sep_ub < -M)
        ACl = np.maximum(np.abs(pu) - e1, np.abs(pv) - e2) - rho * Dn
        AQl = np.maximum(np.abs(qu) - f1, np.abs(qv) - f2) - hti * Dn
        sep_lb = np.maximum(ACl, AQl) - 0.5 - (wp + S2 / 2 * (hti + rho))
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
    return np.concatenate(out)


if __name__ == "__main__":
    t0 = time.time()
    h = 8192
    xs = np.arange(32768, 278528, h); ts = np.arange(-65536, 40960, h)
    X, Y, T = np.meshgrid(xs, xs, ts, indexing="ij")
    cells = np.stack([X.ravel(), X.ravel() + h, Y.ravel(), Y.ravel() + h, T.ravel(), T.ravel() + h], 1).astype(np.int64)
    levels = []
    for lev in range(maxlev + 1):
        ex, fr, wit = classify(cells)
        und = ~ex & ~fr
        st = np.zeros(len(cells), np.int8)   # 0 excluded, 1 kept(free), 2 split, 3 kept(leaf)
        st[fr] = 1
        st[und] = 3 if lev == maxlev else 2
        levels.append((cells, st, wit))
        print("level %d: cells %d excluded %d free %d undecided %d (%.1fs)" % (lev, len(cells), ex.sum(), fr.sum(), und.sum(), time.time() - t0), flush=True)
        if lev < maxlev:
            cells = split(cells[und])
    tag = "rho%g_L%d%s%s" % (rho, maxlev, "_drop%d" % drop if drop >= 0 else "", "_TAMPERCONST" if TC else "")
    np.savez_compressed("cert_bb_%s.npz" % tag, rho=rho, maxlev=maxlev, drop=drop,
                        **{"cells%d" % k: l[0] for k, l in enumerate(levels)},
                        **{"st%d" % k: l[1] for k, l in enumerate(levels)},
                        **{"wit%d" % k: l[2] for k, l in enumerate(levels)})
    kept = np.concatenate([l[0][(l[1] == 1) | (l[1] == 3)] for l in levels])
    print("kept cells %d  -> cert_bb_%s.npz (%.1fs)" % (len(kept), tag, time.time() - t0))
