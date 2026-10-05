"""Feature-generating charge optimizer (numerical).

Pool: scaled Kleddamag features (+ optional line features).  Rounds of:
  (1) cutting-plane LP over orbit weights with exact sweep pricing of placements;
  (2) separation on the fractional primal mu (row duals):
      - point sites at maximal coverage points (new point orbits),
      - triangles -> 2-of-3 features,
      - odd cycles (5,7) -> 2-of-(2m+1) features with budget m.
All features are D4 orbits.  Budget of an image = floor(sum coeff / k).
"""
import sys, time, pickle
import numpy as np, highspy
import networkx as nx
from scipy.spatial import cKDTree
from kopt import orbits_from_cert
from kopt2 import OrbitSystem2
from kload import load, GenFS
from linefeat import add_line_terms, line_site_positions
from reopt_inc import ReOptInc
from clique_lp import overlap_matrix_pairs

def d4_images_xy(x, y, L):
    c = L / 2; X, Y = x - c, y - c
    ims = [(X, Y), (-X, Y), (X, -Y), (-X, -Y), (Y, X), (-Y, X), (Y, -X), (-Y, -X)]
    return [(a + c, b + c) for a, b in ims]

class Pool:
    """Dynamic site/feature pool with D4 orbits."""
    def __init__(self, L, xy, orbits):
        self.L = L
        self.xy = [tuple(p) for p in xy]
        self.index = {}
        for i, p in enumerate(self.xy):
            self.index[self._key(p)] = i
        self.orbits = list(orbits)
        self.okeys = set(self._okey(ob) for ob in self.orbits)

    def _key(self, p):
        return (round(p[0], 9), round(p[1], 9))

    def _okey(self, ob):
        return (ob['kind'], ob['k'], tuple(ob['coeffs']), tuple(ob['masks']),
                min(tuple(sorted(im)) for im in ob['images']))

    def site(self, x, y):
        k = self._key((x, y))
        if k not in self.index:
            self.index[k] = len(self.xy); self.xy.append((x, y))
        return self.index[k]

    def add_orbit(self, kind, pts, k, coeffs=None, masks=()):
        """pts: list of (x,y) for one image; generate D4 images."""
        n = len(pts)
        coeffs = tuple(coeffs) if coeffs is not None else tuple([1] * n)
        imgs = []
        seen = set()
        for t in range(8):
            im = []
            for (x, y) in pts:
                X, Y = d4_images_xy(x, y, self.L)[t]
                im.append(self.site(X, Y))
            key = tuple(sorted(zip(coeffs, im))) if kind != 'line' else tuple(sorted(im))
            if key in seen:
                continue
            seen.add(key); imgs.append(tuple(im))
        ob = dict(kind=kind, images=imgs, k=k, coeffs=coeffs, masks=tuple(masks),
                  budget=(sum(coeffs) // k if kind != 'line' else len(pts) // k), w0=0)
        key = self._okey(ob)
        if key in self.okeys:
            return False
        self.okeys.add(key); self.orbits.append(ob)
        return True

def build_system(pool):
    return OrbitSystem2(np.array(pool.xy), pool.orbits)

class GenOpt:
    def __init__(self, L, with_lines=True, base=True):
        self.L = L
        c, xy, weights, triggers, tw, Ln, A = load()
        orbs = orbits_from_cert(c, weights, triggers, tw) if base else []
        xy2 = (L / 2) + (xy - Ln / 2) * (L / Ln) if base else np.zeros((0, 2))
        self.pool = Pool(L, xy2, orbs)
        if with_lines:
            delta = 0.05
            for h in [0.03, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, L / 2]:
                pts = [tuple(p) for p in line_site_positions(L, h, delta, True)]
                for k in [19, 20, 21]:
                    self.pool.add_orbit('line', pts, k)
        self.P = []
        self.rng = np.random.default_rng(0)

    def run_lp(self, thetas, maxit=400, verbose=False):
        S = build_system(self.pool)
        ro = ReOptInc(S, self.L)
        for p in self.P:
            ro.add(p)
        if not self.P:
            for _ in range(300):
                th = self.rng.uniform(0, np.pi / 4); r = (np.cos(th) + np.sin(th)) / 2
                ro.add((self.rng.uniform(r, self.L - r), self.rng.uniform(r, self.L - r), th))
        M = ro.loop(thetas, maxit=maxit, verbose=verbose)
        self.P = list(ro.P)
        self.ro = ro; self.S = S
        return M

    # ---------------- separation on primal mu -----------------
    def support(self):
        mu = self.ro.mu
        idx = np.nonzero(mu > 1e-7)[0]
        return idx, mu[idx], np.array([self.ro.P[i] for i in idx])

    def conflict_graph(self, P):
        n = len(P)
        tree = cKDTree(P[:, :2])
        pairs = np.array(sorted(tree.query_pairs(np.sqrt(2) - 1e-12)), dtype=np.int64)
        if len(pairs) == 0:
            return nx.Graph(), pairs
        ov = overlap_matrix_pairs(P, pairs[:, 0], pairs[:, 1])
        E = pairs[ov]
        G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(E.tolist())
        return G, E

    def inter_point(self, pa, pb, avoid=()):
        """a point in the interior of both squares pa, pb (deep), avoiding others."""
        best = None
        rng = self.rng
        ca = np.array(pa[:2]); cb = np.array(pb[:2])
        for t in range(200):
            q = ca + rng.uniform(0, 1) * (cb - ca) + rng.normal(0, 0.15, 2)
            da = self.depth(pa, q); db = self.depth(pb, q)
            d = min(da, db)
            if d <= 0.01:
                continue
            bad = any(self.depth(po, q) > -0.005 for po in avoid)
            score = d - (1.0 if bad else 0.0)
            if best is None or score > best[0]:
                best = (score, q)
        return None if best is None or best[0] < 0 else tuple(best[1])

    @staticmethod
    def depth(p, q):
        cx, cy, th = p
        c, s = np.cos(th), np.sin(th)
        dx, dy = q[0] - cx, q[1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        return 0.5 - max(abs(u), abs(v))

    def coverage_points(self, P, mu, h=0.01, tol=1e-4, max_pts=300):
        L = self.L
        g = np.arange(h / 2, L, h)
        X, Y = np.meshgrid(g, g, indexing='ij')
        cov = np.zeros_like(X)
        for (cx, cy, th), m in zip(P, mu):
            c, s = np.cos(th), np.sin(th)
            r = 0.5 * (abs(c) + abs(s))
            i0 = max(0, int((cx - r) / h) - 1); i1 = min(len(g), int((cx + r) / h) + 2)
            j0 = max(0, int((cy - r) / h) - 1); j1 = min(len(g), int((cy + r) / h) + 2)
            dx = X[i0:i1, j0:j1] - cx; dy = Y[i0:i1, j0:j1] - cy
            u = c * dx + s * dy; v = -s * dx + c * dy
            cov[i0:i1, j0:j1] += m * ((np.abs(u) < 0.4999) & (np.abs(v) < 0.4999))
        # restrict to fundamental domain x<=y<=L-x (D4)
        fd = (X <= Y + 1e-12) & (Y <= L - X + 1e-12)
        cand = np.argwhere(fd & (cov > 1 + tol))
        vals = cov[cand[:, 0], cand[:, 1]]
        order = np.argsort(-vals)
        chosen = []
        for o in order:
            i, j = cand[o]
            p = (X[i, j], Y[i, j])
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.03 ** 2 for q in chosen):
                chosen.append(p)
            if len(chosen) >= max_pts:
                break
        return chosen, cov.max()

    def separate(self, max_new=150):
        idx, mu, P = self.support()
        pts, cmax = self.coverage_points(P, mu)
        npt = 0
        for (x, y) in pts:
            if self.pool.add_orbit('pt', [(x, y)], 1):
                npt += 1
        self.last_cov = (cmax, npt)
        G, E = self.conflict_graph(P)
        new = npt
        # triangles
        tris = []
        for a, b in E:
            for c_ in set(G[a]) & set(G[b]):
                if c_ > b:
                    w = mu[a] + mu[b] + mu[c_]
                    if w > 1 + 1e-5:
                        tris.append((w, a, b, c_))
        tris.sort(key=lambda t: -t[0])
        for w, a, b, c_ in tris[:max_new]:
            pts = []
            for (u, v, other) in [(a, b, c_), (b, c_, a), (a, c_, b)]:
                q = self.inter_point(P[u], P[v], avoid=[P[other]])
                if q is None:
                    break
                pts.append(q)
            if len(pts) == 3 and self.pool.add_orbit('thr', pts, 2):
                new += 1
        # odd cycles (5 and 7) via short-cycle search on heavy nodes
        heavy = [i for i in range(len(mu)) if mu[i] > 0.15]
        H = G.subgraph(heavy)
        cyc_added = 0
        for m_ in [2, 3]:
            L_ = 2 * m_ + 1
            try:
                cycles = nx.simple_cycles(H, length_bound=L_) if hasattr(nx, 'simple_cycles') else []
            except TypeError:
                cycles = []
            cnt = 0
            for cyc in cycles:
                cnt += 1
                if cnt > 200000:
                    break
                if len(cyc) != L_:
                    continue
                w = sum(mu[i] for i in cyc)
                if w <= m_ + 1e-5:
                    continue
                # chordless check (induced cycle)
                sub = H.subgraph(cyc)
                if sub.number_of_edges() != L_:
                    continue
                pts = []
                ok = True
                for j in range(L_):
                    u, v = cyc[j], cyc[(j + 1) % L_]
                    others = [P[cyc[t]] for t in range(L_) if cyc[t] not in (u, v)]
                    q = self.inter_point(P[u], P[v], avoid=others)
                    if q is None:
                        ok = False; break
                    pts.append(q)
                if ok and self.pool.add_orbit('thr', pts, 2):
                    new += 1; cyc_added += 1
                if cyc_added >= max_new:
                    break
        return new, len(tris), cyc_added

if __name__ == '__main__':
    L = float(sys.argv[1]); rounds = int(sys.argv[2]); tag = sys.argv[3]
    lines = (sys.argv[4] == 'lines') if len(sys.argv) > 4 else True
    g = GenOpt(L, with_lines=lines)
    thetas = np.linspace(0, np.pi / 4, 61)
    for r in range(rounds):
        t0 = time.time()
        M = g.run_lp(thetas)
        new, ntri, ncyc = g.separate()
        print(f'round {r}: M*={M:.5f} orbits={len(g.pool.orbits)} sites={len(g.pool.xy)} rows={len(g.P)} newfeat={new} (points {g.last_cov[1]}, maxcov {g.last_cov[0]:.3f}) viol_tri={ntri} cycles={ncyc} t={time.time()-t0:.1f}', flush=True)
        pickle.dump({'L': L, 'xy': g.pool.xy, 'orbits': g.pool.orbits, 'w': g.ro.w, 'P': g.P, 'mu': g.ro.mu, 'M': M},
                    open(f'genopt_{tag}.pkl', 'wb'))
        if new == 0:
            break
