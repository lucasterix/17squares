"""Re-optimise weights of a (Kleddamag-type) orbit feature system at container side L,
with optional restrictions.  Numerical (float) cutting-plane LP with exact sweeps.

Restrictions supported (all as extra 'forbidden' or 'class' structure):
  - forbid_points: list of (x,y): placements whose PARENT interior contains the point are
    excluded (implemented by a huge penalty box in the sweep, parent-sized open box).
"""
import sys, json, time, pickle
from fractions import Fraction as F
import numpy as np
import highspy
from scipy.spatial import cKDTree
from kload import load, GenFS
from sweep import multi_charge, legal_lines
import numba as nb


@nb.njit(cache=True)
def _row_sparse_nb(cx, cy, c, s, b, R, xs, ys, xo, xsorted, sptr, spairs, porb, pptr, psites, pcoef, pk, mptr, masks,
                   incap, stamp, stampval, acc, touched):
    """numba kernel of OrbitSystem.row (fa-perf B); returns (sorted orbit indices, counts)."""
    lo = np.searchsorted(xsorted, cx - R)
    hi = np.searchsorted(xsorted, cx + R, 'right')
    capl = np.empty(max(hi - lo, 1), np.int64)
    ncap = 0
    for q in range(lo, hi):
        j = xo[q]
        dy = ys[j] - cy
        if dy > R or dy < -R:
            continue
        dx = xs[j] - cx
        u = c * dx + s * dy
        v = -s * dx + c * dy
        if abs(u) <= b and abs(v) <= b:
            incap[j] = True
            capl[ncap] = j
            ncap += 1
    ntouch = 0
    for q in range(ncap):
        j = capl[q]
        for e in range(sptr[j], sptr[j + 1]):
            pid = spairs[e]
            if stamp[pid] == stampval:
                continue
            stamp[pid] = stampval
            a0 = pptr[pid]; a1 = pptr[pid + 1]
            m0 = mptr[pid]; m1 = mptr[pid + 1]
            fires = False
            if m1 > m0:
                for mi in range(m0, m1):
                    mk = masks[mi]
                    ok = True
                    for i in range(a1 - a0):
                        if (mk >> i) & 1:
                            if not incap[psites[a0 + i]]:
                                ok = False
                                break
                    if ok:
                        fires = True
                        break
            else:
                tot = 0
                for i in range(a1 - a0):
                    if incap[psites[a0 + i]]:
                        tot += pcoef[a0 + i]
                fires = tot >= pk[pid]
            if fires:
                o = porb[pid]
                if acc[o] == 0.0:
                    touched[ntouch] = o
                    ntouch += 1
                acc[o] += 1.0
    for q in range(ncap):
        incap[capl[q]] = False
    idx = np.sort(touched[:ntouch])
    vals = np.empty(ntouch)
    for q in range(ntouch):
        vals[q] = acc[idx[q]]
        acc[idx[q]] = 0.0
    return idx, vals


class OrbitSystem:
    def __init__(self, xy, orbits):
        """orbits: list of dict(kind='pt'|'thr', images=[tuple sites], k, coeffs, masks, budget)"""
        self.xy = np.asarray(xy, float)
        self.tree = cKDTree(self.xy)
        self.orbits = orbits
        self.fs = GenFS(self.xy)
        self.site_imgs = {}
        for o, ob in enumerate(orbits):
            for im in ob['images']:
                self.fs.add_rule(im, ob['k'], ob['coeffs'], ob['masks'], o)
                for s in im:
                    self.site_imgs.setdefault(s, []).append((o, im))
        self.cost = np.array([len(ob['images']) * ob['budget'] for ob in orbits], float)

    def fires(self, ob, im, cap):
        m = [s in cap for s in im]
        if ob['masks']:
            n = len(im)
            return any(all(((mk >> i) & 1) == 0 or m[i] for i in range(n)) for mk in ob['masks'])
        return sum(c for c, mm in zip(ob['coeffs'], m) if mm) >= ob['k']

    def row(self, p, b):
        cx, cy, th = p
        c, s = np.cos(th), np.sin(th)
        J = np.array(self.tree.query_ball_point((cx, cy), b * np.sqrt(2) + 1e-9), dtype=np.int64)
        row = np.zeros(len(self.orbits))
        if len(J) == 0:
            return row
        dx = self.xy[J, 0] - cx; dy = self.xy[J, 1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        cap = set(J[(np.abs(u) <= b) & (np.abs(v) <= b)].tolist())
        seen = set()
        for sidx in cap:
            for (o, im) in self.site_imgs.get(sidx, []):
                if (o, im) in seen:
                    continue
                seen.add((o, im))
                if self.fires(self.orbits[o], im, cap):
                    row[o] += 1
        return row

    # ---- fast rows (fa-perf, PERF_REPORT B): the same row as row(), computed by a numba kernel ----
    # Identical by construction: the same captured-site test (float ops c*dx + s*dy, (-s)*dx + c*dy,
    # |u| <= b, |v| <= b, with c, s = np.cos/np.sin of the same angle), each distinct (orbit, image) pair
    # counted once if its rule fires (masks: some mask fully captured; threshold: captured coefficient
    # sum >= k), integer counts.  The kd-tree ball (radius b*sqrt(2)+1e-9) only pre-filters sites that
    # cannot pass the test; here a sorted-x window + |dy| window of radius b*sqrt(2)+1e-6 does the same.
    def _fast_prep(self):
        if getattr(self, '_fp', None) is not None:
            return self._fp
        pid = {}; porb = []; pptr = [0]; psites = []; pcoef = []; pk = []; mptr = [0]; masks = []
        for o, ob in enumerate(self.orbits):
            for im in ob['images']:
                key = (o, tuple(im))
                if key in pid:
                    continue
                pid[key] = len(porb); porb.append(o)
                n = len(im); co = tuple(ob['coeffs'])
                psites.extend(int(s) for s in im); pptr.append(len(psites))
                pcoef.extend((int(co[i]) if i < len(co) else 0) for i in range(n))
                pk.append(int(ob['k']))
                masks.extend(int(m) for m in ob['masks']); mptr.append(len(masks))
        ns = len(self.xy)
        lists = [[] for _ in range(ns)]
        for (o, im), q in pid.items():
            for s in set(im):
                lists[s].append(q)
        sptr = np.zeros(ns + 1, np.int64)
        sptr[1:] = np.cumsum([len(l) for l in lists])
        spairs = np.array([q for l in lists for q in l], np.int64)
        xs = np.ascontiguousarray(self.xy[:, 0]); ys = np.ascontiguousarray(self.xy[:, 1])
        xo = np.argsort(xs, kind='mergesort').astype(np.int64)
        self._fp = dict(xs=xs, ys=ys, xo=xo, xsorted=np.ascontiguousarray(xs[xo]), sptr=sptr, spairs=spairs,
                        porb=np.array(porb, np.int64), pptr=np.array(pptr, np.int64), psites=np.array(psites, np.int64),
                        pcoef=np.array(pcoef, np.int64), pk=np.array(pk, np.int64), mptr=np.array(mptr, np.int64),
                        masks=np.array(masks if masks else [0], np.int64),
                        incap=np.zeros(ns, np.bool_), stamp=np.zeros(len(porb), np.int64), acc=np.zeros(len(self.orbits)),
                        touched=np.zeros(len(self.orbits), np.int64), cnt=[0])
        return self._fp

    def row_sparse(self, p, b):
        """(sorted nonzero orbit indices, counts) of row(p, b)"""
        fp = self._fast_prep()
        cx, cy, th = p
        c, s = np.cos(th), np.sin(th)
        fp['cnt'][0] += 1
        return _row_sparse_nb(float(cx), float(cy), float(c), float(s), float(b), float(b) * 1.4142135623730951 + 1e-6,
                              fp['xs'], fp['ys'], fp['xo'], fp['xsorted'], fp['sptr'], fp['spairs'], fp['porb'], fp['pptr'],
                              fp['psites'], fp['pcoef'], fp['pk'], fp['mptr'], fp['masks'], fp['incap'], fp['stamp'],
                              fp['cnt'][0], fp['acc'], fp['touched'])

    def rows_sparse(self, pbs):
        return [self.row_sparse(p, b) for (p, b) in pbs]

def orbits_from_cert(c, weights, triggers, tw):
    orbs = []
    # point orbits: consecutive points per orbit as built by expand
    D = c['coordinate_denominator']; LD = int(F(c['L']) * D)
    idx = 0
    for x, y, w in c['point_orbits']:
        oo = sorted({(a, b) for u, v in [(x, y), (y, x)] for a in (u, LD - u) for b in (v, LD - v)})
        ims = [(idx + j,) for j in range(len(oo))]
        orbs.append(dict(kind='pt', images=ims, k=1, coeffs=(1,), masks=(), budget=1, w0=w))
        idx += len(oo)
    t = 0
    for entry in c['threshold_orbits']:
        g = entry['sets']; n = len(g)
        tri, k, coeff, rules = triggers[t]
        ims = [tuple(triggers[t + j][0]) for j in range(n)]
        bud = 1 if rules else sum(coeff) // k
        orbs.append(dict(kind='thr', images=ims, k=k, coeffs=tuple(coeff), masks=tuple(rules), budget=bud, w0=entry['weight']))
        t += n
    assert t == len(triggers)
    return orbs

class ReOpt:
    def __init__(self, osys, L, b=0.4999, forbid=()):
        self.S = osys; self.L = L; self.b = b
        self.forbid = list(forbid)
        self.P = []; self.R = []
        self.w = None

    def add(self, p):
        self.P.append(p); self.R.append(self.S.row(p, self.b))

    def solve(self):
        K = len(self.S.orbits)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'ipm'); h.setOptionValue('run_crossover', 'off')
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), self.S.cost)
        for r in self.R:
            nz = np.nonzero(r)[0]
            h.addRow(1.0, inf, len(nz), nz.astype(np.int32), r[nz])
        h.run()
        sol = h.getSolution()
        self.w = np.maximum(np.array(sol.col_value), 0.0)
        self.mu = np.array(sol.row_dual)
        return float(self.S.cost @ self.w)

    def weights_dict(self):
        W = {o: float(self.w[o]) for o in range(len(self.S.orbits)) if self.w[o] > 0}
        return W

    def sweep(self, thetas, K=6, thr=1.0 - 1e-7):
        W = self.weights_dict()
        fs = self.S.fs
        out = []
        for th in thetas:
            r = 0.5 * (np.cos(th) + np.sin(th))
            extra = None
            if self.forbid:
                # forbidden open parent boxes around points: add big weight boxes in rotated coords
                c, s = np.cos(th), np.sin(th)
                extra = []
                for (x, y) in self.forbid:
                    uu = c * x + s * y; vv = -s * x + c * y
                    extra.append((uu - 0.5, uu + 0.5, vv - 0.5, vv + 0.5, 1e6))
            out.extend(multi_charge_extra(fs, W, self.L, th, self.b, r, thr, K, extra))
        return out

    def loop(self, thetas, maxit=300, verbose=True, K=6):
        M = None
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            res = self.sweep(thetas, K=K)
            viol = [p for v, p in res if v < 1 - 1e-7]
            gmin = min(v for v, p in res) if res else np.inf
            if verbose and (it % 5 == 0 or not viol):
                print(f'  it {it} M={M:.5f} rows={len(self.P)} min={gmin:.5f} viol={len(viol)} t={time.time()-t0:.1f}', flush=True)
            if not viol:
                break
            for p in viol:
                self.add(p)
        return M

def multi_charge_extra(fs, W, L, th, b, r, thr, K, extra):
    from sweep import sweep_multi
    u0, u1, v0, v1, w = fs.boxes(th, b, W)
    if extra:
        E = np.array(extra)
        # open forbidden boxes: shrink slightly so that boundary placements stay allowed
        eps = 1e-9
        u0 = np.concatenate([u0, E[:, 0] + eps]); u1 = np.concatenate([u1, E[:, 1] - eps])
        v0 = np.concatenate([v0, E[:, 2] + eps]); v1 = np.concatenate([v1, E[:, 3] - eps])
        w = np.concatenate([w, E[:, 4]])
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    from sweep import add_sentinel
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    from sweep import legal_point_in_cell
    fb = np.array([(e[0] + e[1]) / 2 for e in []]) if False else None
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r)
            if p is not None:
                out.append((val, p))
    return out

def scaled_system(Lnew):
    c, xy, weights, triggers, tw, Ln, A = load()
    orbs = orbits_from_cert(c, weights, triggers, tw)
    cen = Ln / 2
    xy2 = cen + (xy - cen) * (Lnew / Ln) if Lnew != Ln else xy
    xy2 = (Lnew / 2) + (xy - cen) * (Lnew / Ln)
    return OrbitSystem(xy2, orbs), orbs

if __name__ == '__main__':
    Lnew = float(sys.argv[1]); nth = int(sys.argv[2])
    tag = sys.argv[3] if len(sys.argv) > 3 else 'k'
    forbid = []
    if len(sys.argv) > 4 and sys.argv[4] != '-':
        a = float(sys.argv[4])
        forbid = [(a, a), (Lnew - a, a), (a, Lnew - a), (Lnew - a, Lnew - a)]
    osys, orbs = scaled_system(Lnew)
    from reopt_inc import ReOptInc
    ro = ReOptInc(osys, Lnew, forbid=forbid)
    # seed with certificate weights evaluation placements: random
    rng = np.random.default_rng(0)
    for _ in range(300):
        th = rng.uniform(0, np.pi / 4); r = (np.cos(th) + np.sin(th)) / 2
        ro.add((rng.uniform(r, Lnew - r), rng.uniform(r, Lnew - r), th))
    thetas = np.linspace(0, np.pi / 4, nth)
    t0 = time.time()
    M = ro.loop(thetas)
    print('RESULT L', Lnew, 'forbid', forbid[:1], 'M*', M, 'rows', len(ro.P), 'time', time.time() - t0, flush=True)
    pickle.dump({'L': Lnew, 'w': ro.w, 'P': ro.P, 'mu': ro.mu, 'forbid': forbid}, open(f'kopt_{tag}.pkl', 'wb'))
