"""Charge optimizer with exact per-angle sweeps (floating point).

Orbit-weighted D4-invariant features on a D4-closed site set.
LP: min sum_f w_f * |images_f| * budget_f  s.t. F(p) >= 1 at critical placements.
Critical placements: exact sweep minimum at each angle of a grid (core half-width b).
"""
import time
import numpy as np
import highspy
from scipy.spatial import cKDTree
from sweep import FeatureSystem, min_charge, multi_charge
from clique_lp import overlap_matrix_pairs

def d4(L):
    c = L / 2.0
    return [lambda X, Y: (X, Y), lambda X, Y: (-X, Y), lambda X, Y: (X, -Y), lambda X, Y: (-X, -Y),
            lambda X, Y: (Y, X), lambda X, Y: (-Y, X), lambda X, Y: (Y, -X), lambda X, Y: (-Y, -X)], c

class Sites:
    def __init__(self, pts, L):
        fs, c = d4(L)
        allp = []
        for x, y in pts:
            for f in fs:
                X, Y = f(x - c, y - c)
                allp.append((X + c, Y + c))
        allp = np.array(allp)
        key = np.round(allp * 1e8).astype(np.int64)
        _, idx = np.unique(key, axis=0, return_index=True)
        self.xy = allp[np.sort(idx)]
        self.tree = cKDTree(self.xy)
        self.fs = fs; self.c = c
        # permutation of site indices under each D4 element
        self.perm = []
        for f in fs:
            X, Y = f(self.xy[:, 0] - c, self.xy[:, 1] - c)
            d, j = self.tree.query(np.stack([X + c, Y + c], 1))
            assert d.max() < 1e-7
            self.perm.append(j)

    def orbit(self, tup):
        ims = set()
        for pm in self.perm:
            ims.add(tuple(sorted(int(pm[s]) for s in tup)))
        return sorted(ims)

class Rule:
    def __init__(self, k, coeffs):
        self.k = k; self.coeffs = tuple(coeffs)
    def fires(self, capmask):
        return sum(c for c, m in zip(self.coeffs, capmask) if m) >= self.k
    def budget(self):
        return sum(self.coeffs) // self.k

class ChargeLP:
    def __init__(self, L, sites, b=0.4999):
        self.L = L; self.S = sites; self.b = b
        self.orbits = []     # list of (images, rule)
        self.okeys = set()
        self.fs = FeatureSystem(sites.xy)
        self.P = []; self.cap = []; self.rows = []
        self.w = None

    def add_orbit(self, tup, k, coeffs):
        # canonical: sort sites by coefficient groups - keep given order for coefficient mapping
        ims = []
        seen = set()
        for pm in self.S.perm:
            im = tuple(int(pm[s]) for s in tup)
            key = tuple(sorted(zip(coeffs, im)))
            if key in seen:
                continue
            seen.add(key)
            ims.append(im)
        okey = (k, tuple(coeffs), min(tuple(sorted(zip(coeffs, im))) for im in ims))
        if okey in self.okeys:
            return False
        self.okeys.add(okey)
        oid = len(self.orbits)
        rule = Rule(k, coeffs)
        self.orbits.append((ims, rule))
        for im in ims:
            self.fs.add_image(im, k, coeffs, oid)
        # extend existing rows
        for r, cap in enumerate(self.cap):
            self.rows[r].append(sum(1 for im in ims if rule.fires([s in cap for s in im])))
        return True

    def captured(self, p):
        cx, cy, th = p
        c, s = np.cos(th), np.sin(th)
        J = np.array(self.S.tree.query_ball_point((cx, cy), self.b * np.sqrt(2) + 1e-9), dtype=np.int64)
        if len(J) == 0:
            return set()
        dx = self.S.xy[J, 0] - cx; dy = self.S.xy[J, 1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        return set(J[(np.abs(u) <= self.b) & (np.abs(v) <= self.b)].tolist())

    def add_placement(self, p):
        cap = self.captured(p)
        row = [sum(1 for im in ims if rule.fires([s in cap for s in im])) for ims, rule in self.orbits]
        self.P.append(p); self.cap.append(cap); self.rows.append(row)

    def charge(self, p):
        cap = self.captured(p)
        return sum(self.w[o] * sum(1 for im in ims if rule.fires([s in cap for s in im]))
                   for o, (ims, rule) in enumerate(self.orbits) if self.w[o] > 0)

    def solve(self):
        K = len(self.orbits)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'ipm'); h.setOptionValue('run_crossover', 'off')
        inf = highspy.kHighsInf
        cost = np.array([len(ims) * rule.budget() for ims, rule in self.orbits], float)
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), cost)
        R = np.array(self.rows, float)
        for r in R:
            nz = np.nonzero(r)[0]
            h.addRow(1.0, inf, len(nz), nz.astype(np.int32), r[nz])
        h.run()
        sol = h.getSolution()
        self.w = np.array(sol.col_value)
        self.mu = np.array(sol.row_dual)
        self.M = h.getInfo().objective_function_value
        return self.M

    def sweep_all(self, thetas, K=6):
        wd = {o: float(self.w[o]) for o in range(len(self.orbits))}
        res = []
        for th in thetas:
            r = 0.5 * (np.cos(th) + np.sin(th))
            res.extend(multi_charge(self.fs, wd, self.L, th, self.b, r, thr=1.0 - 1e-7, K=K))
        return res

    def placement_loop(self, thetas, maxit=200, tol=1e-7, verbose=True):
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            res = self.sweep_all(thetas)
            viol = [p for v, p in res if p is not None and v < 1 - tol]
            gmin = min(v for v, p in res)
            if verbose and (it % 5 == 0 or not viol):
                print(f'  it {it} M={M:.5f} orbits={len(self.orbits)} rows={len(self.P)} min={gmin:.5f} viol={len(viol)} t={time.time()-t0:.2f}', flush=True)
            if not viol:
                return M, gmin
            for p in viol:
                self.add_placement(p)
        return M, gmin

    def triple_candidates(self, maxc=400):
        S = [i for i in range(len(self.P)) if self.mu[i] > 1e-9]
        if len(S) < 3:
            return []
        P = np.array([self.P[i] for i in S])
        ii, jj = np.triu_indices(len(S), 1)
        dd = np.hypot(P[ii, 0] - P[jj, 0], P[ii, 1] - P[jj, 1])
        m = dd < np.sqrt(2)
        ii, jj = ii[m], jj[m]
        if len(ii) == 0:
            return []
        ov = overlap_matrix_pairs(P, ii, jj)
        ii, jj = ii[ov], jj[ov]
        adj = {}
        for a, b_ in zip(ii, jj):
            adj.setdefault(a, set()).add(b_); adj.setdefault(b_, set()).add(a)
        tris = []
        for a, b_ in zip(ii, jj):
            for c in adj[a] & adj[b_]:
                if c > b_:
                    wsum = self.mu[S[a]] + self.mu[S[b_]] + self.mu[S[c]]
                    if wsum > 1 + 1e-6:
                        tris.append((wsum, S[a], S[b_], S[c]))
        tris.sort(key=lambda t: -t[0])
        out = []
        for wsum, a, b_, c in tris[:maxc]:
            A, B, C = self.cap[a], self.cap[b_], self.cap[c]
            ab = (A & B) - C; bc = (B & C) - A; ac = (A & C) - B
            if not ab or not bc or not ac:
                continue
            def pick(Sset):
                arr = np.array(sorted(Sset)); xy = self.S.xy[arr]; cen = xy.mean(0)
                return int(arr[np.argmin(((xy - cen) ** 2).sum(1))])
            out.append((pick(ab), pick(bc), pick(ac)))
        return out

    def optimize(self, thetas, rounds=20, verbose=True):
        M, g = self.placement_loop(thetas, verbose=verbose)
        for r in range(rounds):
            cands = self.triple_candidates()
            added = 0
            for tup in cands:
                if self.add_orbit(tup, 2, (1, 1, 1)):
                    added += 1
            if verbose:
                print(f'round {r}: M={M:.5f} cand={len(cands)} added={added}', flush=True)
            if added == 0:
                break
            M, g = self.placement_loop(thetas, verbose=verbose)
        return M

def grid_sites(L, sp, jitter=0.0, seed=0):
    c = L / 2
    n = int(c / sp) + 2
    vals = [c + i * sp for i in range(-n, n + 1)]
    vals = [v for v in vals if 1e-6 < v < L - 1e-6]
    pts = [(x, y) for x in vals for y in vals if x <= y + 1e-12 and x + y <= L + 1e-12]
    if jitter > 0:
        rng = np.random.default_rng(seed)
        out = []
        for x, y in pts:
            on_axis = abs(x - y) < 1e-9 or abs(x + y - L) < 1e-9 or abs(x - c) < 1e-9 or abs(y - c) < 1e-9
            if on_axis:
                out.append((x, y))
            else:
                out.append((x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter)))
        pts = out
    return pts
