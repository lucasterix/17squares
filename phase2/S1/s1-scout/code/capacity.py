"""p2-s1-scout (deliverable 5, slot confinement): FLOAT capacity test of the non-core pockets (a4b Stage 2 analogue).

Free-centre set of ONE extra unit square (centre c on a grid of spacing H, angle theta on a grid of spacing 2 deg) that
is disjoint from the 13 core squares and inside [0, LMAX]^2 (LMAX = U + 0.01).  Exact support-form SAT for squares
with half-sides a, b:  disjoint iff  max_k |(R(-thA) d)_k| >= a + b w  or  max_k |(R(-thB) d)_k| >= b + a w,
w = |cos(thB - thA)| + |sin(thB - thA)| (d = cB - cA).
Two modes:
  union  : core squares at E1 poses SHRUNK to half-side 1/2 - m, m = (sqrt2 + sqrt2/2) delta (every core pose within
           sup-norm chart distance delta contains the shrunk square)  -> the a4b-type union region (conservative);
  config : core squares at the poses of given genuine configurations (growth minimisers of growth_dir.jsonl at delta).
Per component (8-connected on the centre grid; the component containing a non-core E1 centre is labelled by it):
  diameter of the centre set, and whether it holds TWO mutually disjoint placements (pair test on placements with
  centre distance >= 1).  'a4b 4-region' = centres with x > 5/2, y > 27/20.
Usage: capacity.py union <deltas comma> | capacity.py config <deltas comma> <max configs per delta>"""
import sys, json, time
import numpy as np
from scipy import ndimage
sys.dont_write_bytecode = True
from a5_model import E1, U, CORE, NONCORE

import os
PAIRTEST = os.environ.get("PAIRTEST", "0") == "1"   # two-placement test (slow for the big 2/9 pocket); default off
H = 0.01
ANG = np.deg2rad(np.arange(0.0, 90.0, 2.0))
LMAX = U + 0.01


def placements(Xc, half):
    """feasible (centre, angle) grid placements for the extra square; Xc: (13,3) core poses, half: (13,) half-sides"""
    xs = np.arange(0.5, LMAX - 0.5 + 1e-12, H)
    gx, gy = np.meshgrid(xs, xs, indexing="ij")
    C = np.stack([gx.ravel(), gy.ravel()], 1)
    # prefilter: centre distance to every core centre >= 1/2 + half - tiny (min distance of disjoint squares)
    dmin = np.full(len(C), np.inf)
    ok = np.ones(len(C), bool)
    for (x, y, t), h in zip(Xc, half):
        d = np.hypot(C[:, 0] - x, C[:, 1] - y)
        ok &= d >= 0.5 + h - 1e-9
    idx = np.nonzero(ok)[0]
    Cc = C[idx]
    feas = np.zeros((len(Cc), len(ANG)), bool)
    for a, th in enumerate(ANG):
        w = (abs(np.cos(th)) + abs(np.sin(th))) / 2.0
        f = (Cc[:, 0] >= w) & (Cc[:, 0] <= LMAX - w) & (Cc[:, 1] >= w) & (Cc[:, 1] <= LMAX - w)
        cth, sth = np.cos(th), np.sin(th)
        for (x, y, t), h in zip(Xc, half):
            dx = Cc[:, 0] - x; dy = Cc[:, 1] - y
            ww = abs(np.cos(th - t)) + abs(np.sin(th - t))
            # frame of the extra square (half 1/2)
            u1 = np.maximum(np.abs(cth * dx + sth * dy), np.abs(-sth * dx + cth * dy)) >= 0.5 + h * ww
            ct, st = np.cos(t), np.sin(t)
            u2 = np.maximum(np.abs(ct * dx + st * dy), np.abs(-st * dx + ct * dy)) >= h + 0.5 * ww
            f &= (u1 | u2)
        feas[:, a] = f
    return C, idx, feas


def disjoint_pairs(P1, P2):
    """P: (n,3) placements of unit squares; returns bool matrix (n1,n2) of disjointness"""
    dx = P2[None, :, 0] - P1[:, None, 0]; dy = P2[None, :, 1] - P1[:, None, 1]
    t1 = P1[:, None, 2]; t2 = P2[None, :, 2]
    ww = np.abs(np.cos(t2 - t1)) + np.abs(np.sin(t2 - t1))
    c1, s1 = np.cos(t1), np.sin(t1); c2, s2 = np.cos(t2), np.sin(t2)
    u1 = np.maximum(np.abs(c1 * dx + s1 * dy), np.abs(-s1 * dx + c1 * dy)) >= 0.5 * (1 + ww)
    u2 = np.maximum(np.abs(c2 * dx + s2 * dy), np.abs(-s2 * dx + c2 * dy)) >= 0.5 * (1 + ww)
    return u1 | u2


def analyse(Xc, half):
    C, idx, feas = placements(Xc, half)
    n = int(round((LMAX - 1.0) / H)) + 1
    xs = np.arange(0.5, LMAX - 0.5 + 1e-12, H)
    n = len(xs)
    grid = np.zeros((n, n), bool)
    anyf = feas.any(1)
    gi = idx[anyf]
    grid.ravel()[gi] = True
    lab, ncomp = ndimage.label(grid, structure=np.ones((3, 3)))
    comps = []
    for k in range(1, ncomp + 1):
        cells = np.argwhere(lab == k)
        pts = np.stack([xs[cells[:, 0]], xs[cells[:, 1]]], 1)
        # diameter (pts small): via convex hull extreme points if many
        if len(pts) > 2000:
            from scipy.spatial import ConvexHull
            hp = pts[ConvexHull(pts).vertices]
        else:
            hp = pts
        D = np.sqrt(((hp[:, None, :] - hp[None, :, :]) ** 2).sum(-1)).max() if len(hp) > 1 else 0.0
        names = [int(i) for i in NONCORE if np.hypot(pts[:, 0] - E1[i, 0], pts[:, 1] - E1[i, 1]).min() <= 1.5 * H]
        two = False
        if D >= 1.0 - 1e-12 and PAIRTEST:
            # placements of this component
            flat = np.ravel_multi_index((cells[:, 0], cells[:, 1]), (n, n))
            sel = np.isin(idx, flat)
            rows = np.nonzero(sel)[0]
            Pl = np.array([[C[idx[r], 0], C[idx[r], 1], ANG[a]] for r in rows for a in np.nonzero(feas[r])[0]])
            # candidate pairs: centre distance >= 1
            far = np.sqrt(((Pl[:, None, :2] - Pl[None, :, :2]) ** 2).sum(-1)) >= 1.0 if len(Pl) < 6000 else None
            if far is not None and far.any():
                ii, jj = np.nonzero(np.triu(far))
                if len(ii):
                    dj = disjoint_pairs(Pl[ii], Pl[jj]) if len(ii) < 3000 else None
                    if dj is None:
                        ok = []
                        for s in range(0, len(ii), 2000):
                            a, b = ii[s:s + 2000], jj[s:s + 2000]
                            ok.append(np.diag(disjoint_pairs(Pl[a], Pl[b])))
                        two = bool(np.concatenate(ok).any())
                    else:
                        two = bool(np.diag(dj).any())
            elif far is None:
                two = None
        in4 = pts[(pts[:, 0] > 2.5) & (pts[:, 1] > 1.35)]
        D4 = np.sqrt(((in4[:, None, :] - in4[None, :, :]) ** 2).sum(-1)).max() if len(in4) > 1 else 0.0
        comps.append(dict(ncells=int(len(pts)), diam=float(D), noncore=names, two_fit=two,
                          bbox=[float(pts[:, 0].min()), float(pts[:, 0].max()), float(pts[:, 1].min()), float(pts[:, 1].max())],
                          diam_4region_part=float(D4)))
    return comps


if __name__ == "__main__":
    mode = sys.argv[1]
    deltas = [float(d) for d in sys.argv[2].split(",")]
    t0 = time.process_time()
    out = []
    Xc0 = E1[CORE].copy()
    if mode == "union":
        for d in deltas:
            m = (np.sqrt(2) + np.sqrt(2) / 2) * d
            comps = analyse(Xc0, np.full(len(CORE), 0.5 - m))
            big = sorted(comps, key=lambda c: -c["diam"])[:6]
            print("union delta %.3f (shrink %.4f): %d comps; " % (d, m, len(comps)) + "; ".join(
                "%s diam %.3f two %s 4reg %.3f" % (c["noncore"], c["diam"], c["two_fit"], c["diam_4region_part"]) for c in big),
                "cpu %.0fs" % (time.process_time() - t0), flush=True)
            out.append(dict(mode=mode, delta=d, shrink=m, comps=comps))
    else:
        nmax = int(sys.argv[3])
        R = [json.loads(l) for l in open("../data/growth_dir.jsonl")]
        for d in deltas:
            runs = [r for r in R if r["delta"] == d and r.get("genuine") and r["L_minus_U"] <= 0.01]
            runs = sorted(runs, key=lambda r: r["L_minus_U"])[:nmax] if nmax > 0 else runs
            worst = dict(diam4=0.0, two=[], maxdiam={})
            for r in runs:
                X = E1.copy()
                for a, i in enumerate(CORE):
                    X[i] = E1[i] + np.array(r["z"][3 * a:3 * a + 3])
                comps = analyse(X[CORE], np.full(len(CORE), 0.5))
                for c in comps:
                    key = ",".join(map(str, c["noncore"])) or "none"
                    worst["maxdiam"][key] = max(worst["maxdiam"].get(key, 0.0), c["diam"])
                    worst["diam4"] = max(worst["diam4"], c["diam_4region_part"])
                    if c["two_fit"]:
                        worst["two"].append([r["face"], key, c["diam"]])
            print("config delta %.3f: %d genuine configs (L-U<=0.01); max comp diam by slot %s; max 4-region diam %.3f; two-fit %s  cpu %.0fs" % (
                d, len(runs), {k: round(v, 3) for k, v in worst["maxdiam"].items()}, worst["diam4"], worst["two"][:5],
                time.process_time() - t0), flush=True)
            out.append(dict(mode=mode, delta=d, n=len(runs), worst=worst))
    with open("../data/capacity_%s.json" % mode, "w") as fh:
        json.dump(dict(status="FLOAT", H=H, ang_step_deg=2.0, LMAX=LMAX, results=out), fh)
