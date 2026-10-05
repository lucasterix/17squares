import sys, time, json
import numpy as np
import highspy
from chargeopt import SiteSet, ChargeModel
from clique_lp import overlap_matrix_pairs
from refine import local_min

class Opt:
    def __init__(self, L, spacing, off=0.0, seed=0, jitter=0.0):
        self.L = L
        c = L / 2
        n = int(c / spacing) + 2
        vals = [c + (i + off) * spacing for i in range(-n, n + 1)]
        vals = [v for v in vals if 1e-6 < v < L - 1e-6]
        pts = [(x, y) for x in vals for y in vals if x <= y + 1e-12 and x <= L - y + 1e-12]
        if jitter > 0:
            jr = np.random.default_rng(seed + 12345)
            pts2 = []
            for (x, y) in pts:
                if abs(x - y) < 1e-9 or abs(x - (L - y)) < 1e-9 or abs(x - c) < 1e-9 or abs(y - c) < 1e-9:
                    pts2.append((x, y))  # keep symmetric-axis points (avoid breaking orbit sizes)
                else:
                    x2 = min(max(x + jr.uniform(-jitter, jitter), 1e-3), L - 1e-3)
                    y2 = min(max(y + jr.uniform(-jitter, jitter), 1e-3), L - 1e-3)
                    pts2.append((x2, y2))
            pts = pts2
        self.S = SiteSet(pts, L)
        self.M = ChargeModel(L, self.S)
        # point features: one per orbit
        seen = set()
        for i in range(len(self.S.xy)):
            key = min(self.S.orbit_of_tuple((i,)))
            if key in seen:
                continue
            seen.add(key)
            self.M.add_feature('pt', (i,))
        self.P = []
        self.cap = []
        self.FC = np.zeros((0, len(self.M.feats)))
        self.rng = np.random.default_rng(seed)

    def fire_row(self, cap, feats):
        row = np.zeros(len(feats))
        for k, f in enumerate(feats):
            n = 0
            for im in f.images:
                if sum(1 for s in im if s in cap) >= f.thr:
                    n += 1
            row[k] = n
        return row

    def add_placements(self, ps):
        rows = []
        for p in ps:
            cap = self.M.captured(p)
            self.P.append(p); self.cap.append(cap)
            rows.append(self.fire_row(cap, self.M.feats))
        if rows:
            self.FC = np.vstack([self.FC, np.array(rows)])

    def add_features(self, new):
        """new: list of (kind, tup). returns number added"""
        k0 = len(self.M.feats)
        for kind, tup in new:
            self.M.add_feature(kind, tup)
        nf = self.M.feats[k0:]
        if not nf:
            return 0
        cols = np.array([self.fire_row(cap, nf) for cap in self.cap])
        self.FC = np.hstack([self.FC, cols.reshape(len(self.cap), len(nf))])
        return len(nf)

    def solve(self):
        K = len(self.M.feats)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        cost = np.array([len(f.images) for f in self.M.feats], float)
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), cost)
        for r in self.FC:
            nz = np.nonzero(r)[0]
            h.addRow(1.0, inf, len(nz), nz.astype(np.int32), r[nz])
        h.run()
        sol = h.getSolution()
        self.M.w = np.array(sol.col_value)
        self.mu = np.array(sol.row_dual)
        self.cost = cost
        return h.getInfo().objective_function_value

    def placement_loop(self, thetas, h=0.01, maxit=50, verbose=True):
        val = None
        for it in range(maxit):
            t0 = time.time()
            val = self.solve()
            cands, gmin = self.M.search_min(thetas, h=h)
            viol = []
            exmin = np.inf
            for p in cands:
                ch, q = local_min(self.M, p, w=0.03, dth=(0.0, 0.003, -0.003))
                exmin = min(exmin, ch)
                if ch < 1 - 1e-7:
                    viol.append(q)
            if verbose:
                print(f'  it {it} M={val:.5f} feats={len(self.M.feats)} rows={len(self.P)} gridmin={gmin:.4f} exmin={exmin:.4f} viol={len(viol)} t={time.time()-t0:.1f}', flush=True)
            if not viol:
                break
            self.add_placements(viol)
        return val

    def triple_candidates(self, maxc=300):
        mu = self.mu
        S = [i for i in range(len(self.P)) if mu[i] > 1e-9]
        P = np.array([self.P[i] for i in S])
        if len(S) < 3:
            return []
        # pairwise overlaps among support
        ii, jj = np.triu_indices(len(S), 1)
        d = np.hypot(P[ii, 0] - P[jj, 0], P[ii, 1] - P[jj, 1])
        m = d < np.sqrt(2)
        ii, jj = ii[m], jj[m]
        ov = overlap_matrix_pairs(P, ii, jj)
        ii, jj = ii[ov], jj[ov]
        adj = {}
        for a, b in zip(ii, jj):
            adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
        tris = []
        for a, b in zip(ii, jj):
            for c in adj[a] & adj[b]:
                if c > b:
                    w = mu[S[a]] + mu[S[b]] + mu[S[c]]
                    if w > 1 + 1e-6:
                        tris.append((w, S[a], S[b], S[c]))
        tris.sort(key=lambda t: -t[0])
        out = []
        for w, a, b, c in tris[:maxc]:
            A, B, C = self.cap[a], self.cap[b], self.cap[c]
            ab = (A & B) - C; bc = (B & C) - A; ac = (A & C) - B
            if not ab or not bc or not ac:
                continue
            # choose sites nearest to the centroid of each pairwise intersection
            def pick(Sset):
                arr = np.array(sorted(Sset))
                xy = self.S.xy[arr]
                cen = xy.mean(0)
                return int(arr[np.argmin(((xy - cen) ** 2).sum(1))])
            out.append(('tri', (pick(ab), pick(bc), pick(ac))))
        return out

    def feature_loop(self, thetas, rounds=10, h=0.01, verbose=True):
        val = self.placement_loop(thetas, h=h, verbose=verbose)
        for r in range(rounds):
            cands = self.triple_candidates()
            # reduced cost check
            added = self.add_features(cands)
            if verbose:
                print(f'round {r}: M={val:.5f} triple candidates={len(cands)} added={added}', flush=True)
            if added == 0:
                break
            val = self.placement_loop(thetas, h=h, verbose=verbose)
        return val

if __name__ == '__main__':
    L = float(sys.argv[1]); sp = float(sys.argv[2]); off = float(sys.argv[3])
    rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    jit = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
    o = Opt(L, sp, off, jitter=jit)
    rng = np.random.default_rng(0)
    init = []
    for _ in range(1500):
        th = rng.uniform(0, np.pi / 4); r = (np.cos(th) + np.sin(th)) / 2
        init.append((rng.uniform(r, L - r), rng.uniform(r, L - r), th))
    o.add_placements(init)
    thetas = np.linspace(0, np.pi / 4, 46)
    t0 = time.time()
    if rounds:
        val = o.feature_loop(thetas, rounds=rounds)
    else:
        val = o.placement_loop(thetas)
    print('RESULT L', L, 'sp', sp, 'M*', val, 'feats', len(o.M.feats), 'time', time.time() - t0)
