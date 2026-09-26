"""a4-lemmas (FLOAT) evidence for SLOT-CONFINEMENT.
free_map(obstacles, tol, h, dth): grid of poses (x,y,theta mod 90deg) of ONE unit square in [0,U]^2 with SAT gap
>= -tol to every obstacle square; connected components (theta periodic).
Experiments:
 A  obstacles = core C13 : components (h=0.005, dth=0.5, tol in {0.003, 0.01})
 B  capacity of the pocket component P: max number of centres pairwise >= 1 - diag apart (greedy+exhaustive)
 C  slot of 4 given core + 13 at family poses (Du13 in {-0.024052, 0, +0.047161}): component of 4's E1 pose:
    ranges of relative tilt phi4 = th - th8, tangential offset beta4 of 16's corner, normal offset
 D  slot of 13 given core + 4 + 9 (E1 poses): same for 13 (holder 3, corner of 12)
 E  slot of 2 given core + 9 (E1): ranges of x2, y2, phi2"""
import numpy as np, json, sys, itertools
from scipy import ndimage
from geom import Z0, U
TH = Z0[2]
EK = np.array([(1,1),(-1,1),(-1,-1),(1,-1)], float) / 2
tvec = np.array([np.cos(TH), np.sin(TH)]); nvec = np.array([np.sin(TH), -np.cos(TH)])
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
def pose(i): return (Z0[3*i], Z0[3*i+1], Z0[3*i+2])
def vgrid(X, Y, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([X[..., None] + EK[:, 0]*c - EK[:, 1]*s, Y[..., None] + EK[:, 0]*s + EK[:, 1]*c], -1)
def free_map(obst, tol, h, dth, box=(0.5, U-0.5, 0.5, U-0.5)):
    xs = np.arange(box[0], box[1] + 1e-12, h); ys = np.arange(box[2], box[3] + 1e-12, h)
    ths = np.radians(np.arange(-45.0, 45.0, dth)); X, Y = np.meshgrid(xs, ys, indexing='ij')
    OV = [vgrid(np.array(ox), np.array(oy), oa) for (ox, oy, oa) in obst]
    free = np.zeros((len(xs), len(ys), len(ths)), bool)
    for it, a in enumerate(ths):
        V = vgrid(X, Y, a)
        ok = (V[..., 0].min(-1) >= -tol) & (V[..., 1].min(-1) >= -tol) & (V[..., 0].max(-1) <= U + tol) & (V[..., 1].max(-1) <= U + tol)
        for (ox, oy, oa), CV in zip(obst, OV):
            cand = ok & (((X - ox)**2 + (Y - oy)**2) < 2.0)
            idx = np.nonzero(cand)
            if len(idx[0]) == 0: continue
            x, y = X[idx], Y[idx]; Vq = V[idx]; best = np.full(len(x), -9.0)
            for m in range(4):
                nv = np.array([np.cos(oa + m*np.pi/2), np.sin(oa + m*np.pi/2)])
                best = np.maximum(best, ((Vq - np.array([ox, oy])) @ nv).min(-1) - 0.5)
                nq = np.array([np.cos(a + m*np.pi/2), np.sin(a + m*np.pi/2)])
                best = np.maximum(best, ((CV[None] - np.stack([x, y], -1)[:, None]) @ nq).min(-1) - 0.5)
            sub = ok[idx]; sub &= best >= -tol; ok[idx] = sub
        free[:, :, it] = ok
    lab, nlab = ndimage.label(free, structure=np.ones((3, 3, 3)))
    parent = list(range(nlab + 1))
    def find(p):
        while parent[p] != p: parent[p] = parent[parent[p]]; p = parent[p]
        return p
    A0, A1 = lab[:, :, 0], lab[:, :, -1]
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            B = np.roll(np.roll(A1, dx, 0), dy, 1); mk = (A0 > 0) & (B > 0)
            for p, q in set(zip(A0[mk].tolist(), B[mk].tolist())): parent[find(p)] = find(q)
    roots = np.array([find(l) for l in range(nlab + 1)]); lab = roots[lab]; lab[free == 0] = 0
    return xs, ys, ths, lab
def comp_of(xs, ys, ths, lab, p):
    i = np.argmin(abs(xs - p[0])); j = np.argmin(abs(ys - p[1])); th = (p[2] + np.pi/4) % (np.pi/2) - np.pi/4
    k = np.argmin(abs(ths - th)); return lab[i, j, k]
def summarize(xs, ys, ths, lab):
    out = []
    for l in np.unique(lab[lab > 0]):
        ii, jj, kk = np.nonzero(lab == l)
        out.append(dict(label=int(l), n=len(ii), x=[float(xs[ii].min()), float(xs[ii].max())], y=[float(ys[jj].min()), float(ys[jj].max())],
                        th=[float(np.degrees(ths[kk]).min()), float(np.degrees(ths[kk]).max())], nth=int(len(np.unique(kk)))))
    return sorted(out, key=lambda d: -d['n'])
res = {}
core = [pose(i) for i in CORE]
exp = sys.argv[1] if len(sys.argv) > 1 else "ABCDE"
if "A" in exp or "B" in exp:
    for tol in (0.003, 0.01):
        xs, ys, ths, lab = free_map(core, tol, 0.005, 0.5)
        S = summarize(xs, ys, ths, lab); res["A_tol%g" % tol] = S
        print("A tol=%g components %d" % (tol, len(S)))
        for d in S: print("   ", d)
        if "B" in exp:
            lp = comp_of(xs, ys, ths, lab, pose(9))
            cen = np.array([(xs[i], ys[j]) for i, j in set(zip(*np.nonzero((lab == lp).any(-1))))])
            # max set of centres pairwise >= dmin (dmin = 1 - grid diagonal, conservative for "cannot fit")
            dmin = 1 - 0.005*np.sqrt(2)
            sub = cen[::max(1, len(cen)//4000)]
            # greedy from many random orders
            rng = np.random.default_rng(1); best = 0
            for rep in range(300):
                order = rng.permutation(len(sub)); chosen = []
                for q in order:
                    if all(np.linalg.norm(sub[q] - sub[c]) >= dmin for c in chosen): chosen.append(q)
                best = max(best, len(chosen))
            res["B_tol%g" % tol] = dict(ncentres=len(cen), sampled=len(sub), greedy_max=best,
                                         bbox=[float(cen[:, 0].min()), float(cen[:, 0].max()), float(cen[:, 1].min()), float(cen[:, 1].max())])
            print("B tol=%g pocket centre set: %d centres, bbox %s ; greedy max #centres pairwise>=%.4f : %d" % (tol, len(cen), res["B_tol%g" % tol]['bbox'], dmin, best))
def slot_stats(obst, target, holder, cornerpt, tol, h=0.004, dth=0.25, win=0.2):
    p = pose(target)
    box = (p[0]-win, p[0]+win, p[1]-win, p[1]+win)
    xs, ys, ths, lab = free_map(obst, tol, h, dth, box)
    l = comp_of(xs, ys, ths, lab, p)
    if l == 0: return dict(found=False)
    ii, jj, kk = np.nonzero(lab == l)
    X = xs[ii]; Y = ys[jj]; A = ths[kk]
    hx, hy, ha = pose(holder); n = np.array([np.sin(ha), -np.cos(ha)]) if holder != 2 else None
    phi = (A - ha + np.pi/4) % (np.pi/2) - np.pi/4
    out = dict(found=True, n=len(ii), x=[float(X.min()), float(X.max())], y=[float(Y.min()), float(Y.max())],
               phi_deg=[float(np.degrees(phi).min()), float(np.degrees(phi).max())])
    if cornerpt is not None:
        Arep = ha + phi   # representative of the slider angle closest to the holder angle (edge labels!)
        m = np.stack([np.sin(Arep), -np.cos(Arep)], -1); Jm = np.stack([np.cos(Arep), np.sin(Arep)], -1)
        d = cornerpt[None] - np.stack([X, Y], -1)
        beta = (d * Jm).sum(-1); alpha = (d * m).sum(-1)
        out.update(beta=[float(beta.min()), float(beta.max())], alpha=[float(alpha.min()), float(alpha.max())],
                   mu_min=float(0.5 - np.abs(beta).max()), tanhalfphi_max=float(np.tan(np.abs(phi).max()/2)))
        out['strut_hyp_ok'] = bool(np.tan(np.abs(phi)/2).max() <= 0.5 - np.abs(beta).max())
    return out
def moved(i, dt=0.0, ds=None):
    x, y, a = pose(i); return (x + dt*tvec[0], y + dt*tvec[1], a)
P16 = np.array([Z0[3*16] - 0.5, Z0[3*16+1] + 0.5]); P12 = np.array([Z0[3*12] - 0.5, Z0[3*12+1] + 0.5])
for tol in (0.002, 0.005):
    if "C" in exp:
        for d13 in (-0.0240519, 0.0, 0.0471613):
            r = slot_stats(core + [moved(13, d13), pose(9), pose(2)], 4, 8, P16, tol)
            res["C_tol%g_d13_%g" % (tol, d13)] = r; print("C tol=%g d13=%+.4f slot of 4:" % (tol, d13), r)
    if "D" in exp:
        for d4 in (-0.0480519, 0.0, 0.0231613):
            r = slot_stats(core + [moved(4, d4), pose(9), pose(2)], 13, 3, P12, tol)
            res["D_tol%g_d4_%g" % (tol, d4)] = r; print("D tol=%g d4=%+.4f slot of 13:" % (tol, d4), r)
    if "E" in exp:
        r = slot_stats(core + [pose(9), pose(13), pose(4)], 2, 2, None, tol)
        res["E_tol%g" % tol] = r; print("E tol=%g slot of 2:" % tol, r)
json.dump(res, open("slot_joint_%s.json" % exp, "w"), indent=1)
