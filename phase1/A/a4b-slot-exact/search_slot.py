"""a4b-slot-exact LAYER 1, steps 2-4 (float search; every removal is re-verified in arb by check_slot.py).
Input: cert_bb_<tag>.npz from search_bb.py.  Steps: 4-region / pocket split, capacity, 3 pocket clusters
(exact integers, combin.py), then arc consistency on the path 4-13-9-2 over dyadic bins with octree
witnesses: a bin r of square a is removed only if a set of octree nodes covering ALL current bins of the
neighbour b is found such that r certainly overlaps every pose in every node box.
Output: cert_slot_<tag>.npz.   Usage: python search_slot.py cert_bb_<tag>.npz"""
import numpy as np, sys, time
from combin import S, TH0, split_regions, diam_ok, grid_cover, clusters, candidates, to_bins, bin_boxes

t00 = time.time()
fn = sys.argv[1]
d = np.load(fn); L = int(d["maxlev"]); rho = float(d["rho"])
K = np.concatenate([d["cells%d" % k][(d["st%d" % k] == 1) | (d["st%d" % k] == 3)] for k in range(L + 1)])
K4, KP = split_regions(K)
ok4, dd = diam_ok(K4)
occ = grid_cover(KP)
okc, comps, info = clusters(occ)
print("4-region cells %d diam-ok %s %s ; pocket cells %d ; clusters %s %s" % (len(K4), ok4, dd, len(KP), okc, info), flush=True)
assert ok4 and okc
cand = {"2": candidates(KP, occ, comps[0]), "9": candidates(KP, occ, comps[1]), "13": candidates(KP, occ, comps[2]), "4": K4}
RES = {"2": (512, 512), "13": (512, 512), "4": (512, 512), "9": (1024, 1024)}
BINS = {s: to_bins(cand[s], *RES[s]) for s in cand}
print("bins:", {s: len(b) for s, b in BINS.items()}, "(%.1fs)" % (time.time() - t00), flush=True)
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


chain = [("4", "13"), ("13", "4"), ("13", "9"), ("9", "13"), ("9", "2"), ("2", "9")]
steps = []
for it in range(1, 9):
    changed = False
    for a, b in chain:
        removed, wa, wl, wk = step(a, b)
        if removed.any():
            changed = True
            rem_bins = BINS[a][removed]
            # remap witness a-index to index among removed bins
            newidx = -np.ones(len(BINS[a]), np.int64); newidx[np.nonzero(removed)[0]] = np.arange(removed.sum())
            steps.append(dict(a=a, b=b, rem=rem_bins, wa=newidx[wa], wl=wl, wk=wk))
            BINS[a] = BINS[a][~removed]
        print("iter %d step %s<-%s: removed %d, witnesses %d; sizes %s (%.1fs)" % (it, a, b, removed.sum(), len(wa),
              {s: len(v) for s, v in BINS.items()}, time.time() - t00), flush=True)
    if not changed:
        break
tag = fn.replace("cert_bb_", "").replace(".npz", "")
out = {"nsteps": len(steps), "rho": rho}
for k, s_ in enumerate(steps):
    out["a%d" % k] = s_["a"]; out["b%d" % k] = s_["b"]; out["rem%d" % k] = s_["rem"]
    out["wa%d" % k] = s_["wa"]; out["wl%d" % k] = s_["wl"]; out["wk%d" % k] = s_["wk"]
for s_ in BINS:
    out["final_" + s_] = BINS[s_]
np.savez_compressed("cert_slot_%s.npz" % tag, **out)
for s_ in ("2", "9", "13", "4"):
    Bx = bin_boxes(BINS[s_], 0, *RES[s_]) / S
    print(s_, len(Bx), "x [%.4f,%.4f] y [%.4f,%.4f] th [%.4f,%.4f] deg" % (Bx[:, 0].min(), Bx[:, 1].max(), Bx[:, 2].min(), Bx[:, 3].max(),
          np.degrees(Bx[:, 4].min()), np.degrees(Bx[:, 5].max())))
print("done (%.1fs) -> cert_slot_%s.npz" % (time.time() - t00, tag))
