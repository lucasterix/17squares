"""p2-s12b-types: arc-consistency step with octree witnesses (FLOAT search), copied from a4b search_slot.py
(phase1/A/a4b-slot-exact, read-only) and turned into a module: set fslot.BINS and fslot.RES before calling step().
Decisions are re-verified by the interval checkers."""
import numpy as np
from combin2 import S, TH0, bin_boxes
BINS = {}
RES = {}
S2 = np.sqrt(2.0); M = 1e-9
MAXL = 6


def fbox(IB):
    B = IB.astype(np.float64) / S
    return ((B[:, 0] + B[:, 1]) / 2, (B[:, 1] - B[:, 0]) / 2, (B[:, 2] + B[:, 3]) / 2, (B[:, 3] - B[:, 2]) / 2,
            (B[:, 4] + B[:, 5]) / 2, (B[:, 5] - B[:, 4]) / 2)


def cert_overlap(A, B):
    xa, hxa, ya, hya, ta, hta = A; xb, hxb, yb, hyb, tb, htb = B
    dx = xb - xa; dy = yb - ya; rx = hxa + hxb; ry = hya + hyb
    Dn = np.sqrt((np.abs(dx) + rx) ** 2 + (np.abs(dy) + ry) ** 2)
    disc = Dn < 1 - M
    ca, sa, cb, sb = np.cos(ta), np.sin(ta), np.cos(tb), np.sin(tb)
    Aa = np.maximum(np.abs(ca * dx + sa * dy) + np.abs(ca) * rx + np.abs(sa) * ry,
                    np.abs(-sa * dx + ca * dy) + np.abs(sa) * rx + np.abs(ca) * ry) + hta * Dn
    Ab = np.maximum(np.abs(cb * dx + sb * dy) + np.abs(cb) * rx + np.abs(sb) * ry,
                    np.abs(-sb * dx + cb * dy) + np.abs(sb) * rx + np.abs(cb) * ry) + htb * Dn
    ph = tb - ta
    wlb = (np.abs(np.cos(ph)) + np.abs(np.sin(ph))) / 2 - S2 / 2 * (hta + htb)
    return disc | (np.maximum(Aa, Ab) - 0.5 - wlb < -M)


def sel(T, idx):
    return tuple(t[idx] for t in T)


def step(a, b):
    """remove bins of a that certainly overlap every pose of b; returns removed mask + witnesses"""
    Ab = BINS[a]; Bb = BINS[b]; ra, rb = RES[a], RES[b]
    FA = fbox(bin_boxes(Ab, 0, *ra))
    # octree of b
    lev_keys = [np.unique(Bb >> l, axis=0) for l in range(MAXL + 1)]
    lev_box = [fbox(bin_boxes(lev_keys[l], l, *rb)) for l in range(MAXL + 1)]
    # children index lists: child c at level l-1 belongs to parent (key>>1) at level l
    child_ptr = [None]
    for l in range(1, MAXL + 1):
        par = lev_keys[l - 1] >> 1
        pk = lev_keys[l]
        # lev_keys are lexicographically sorted; map parent key -> index via searchsorted on encoded keys
        enc = lambda X: (X[:, 0] << 42) | (X[:, 1] << 21) | X[:, 2]
        pe, ce = enc(pk), enc(par)
        pidx = np.searchsorted(pe, ce)
        assert (pe[pidx] == ce).all()
        order = np.argsort(pidx, kind="stable")
        ptr = np.searchsorted(pidx[order], np.arange(len(pk) + 1))
        child_ptr.append((order, ptr))
    # pre-screen: sample of b bins (extremes + regular sample); a-bins not overlapping all samples are supported
    nB = len(Bb)
    samp = np.unique(np.concatenate([np.argmin(Bb, 0), np.argmax(Bb, 0), np.linspace(0, nB - 1, min(nB, 256)).astype(int)]))
    FB0 = fbox(bin_boxes(Bb, 0, *rb))
    alive = np.ones(len(Ab), bool)
    for s_ in samp:
        idx = np.nonzero(alive)[0]
        if len(idx) == 0:
            break
        ok = cert_overlap(sel(FA, idx), tuple(np.full(len(idx), v[s_]) for v in FB0))
        alive[idx[~ok]] = False
    # BFS from the top level
    cand_idx = np.nonzero(alive)[0]
    top = MAXL
    pa = np.repeat(cand_idx, len(lev_keys[top])); pn = np.tile(np.arange(len(lev_keys[top])), len(cand_idx))
    wit_a, wit_l, wit_n = [np.zeros(0, np.int64)], [np.zeros(0, np.int64)], [np.zeros(0, np.int64)]
    supported = np.zeros(len(Ab), bool); supported[~alive] = True
    for l in range(top, -1, -1):
        keep = ~supported[pa]
        pa, pn = pa[keep], pn[keep]
        if len(pa) == 0:
            break
        ok = np.zeros(len(pa), bool)
        CH = 2_000_000
        for c0 in range(0, len(pa), CH):
            ok[c0:c0 + CH] = cert_overlap(sel(FA, pa[c0:c0 + CH]), sel(lev_box[l], pn[c0:c0 + CH]))
        wit_a.append(pa[ok]); wit_l.append(np.full(ok.sum(), l)); wit_n.append(pn[ok])
        fa, fn_ = pa[~ok], pn[~ok]
        if l == 0:
            supported[fa] = True
            break
        order, ptr = child_ptr[l]
        cnt = ptr[fn_ + 1] - ptr[fn_]
        pa = np.repeat(fa, cnt)
        pn = order[np.concatenate([np.arange(ptr[x], ptr[x + 1]) for x in fn_])] if len(fn_) else np.zeros(0, int)
    removed = ~supported
    wa = np.concatenate(wit_a); wl = np.concatenate(wit_l); wn = np.concatenate(wit_n)
    m = removed[wa]
    wa, wl, wn = wa[m], wl[m], wn[m]
    wkeys = np.zeros((len(wa), 3), np.int64)
    for l in range(top + 1):
        mm = wl == l
        wkeys[mm] = lev_keys[l][wn[mm]]
    return removed, wa, wl, wkeys


