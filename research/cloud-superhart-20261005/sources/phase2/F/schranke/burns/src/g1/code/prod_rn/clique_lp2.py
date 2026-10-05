"""Sampled clique-constrained fractional packing LP with exact pairwise overlaps.

max sum mu_p  s.t. sum_{p in K} mu_p <= 1 for cliques K (pairwise interior overlap).
Separation: max-weight cliques in conflict graph of current support; each violated
clique is extended greedily to a maximal clique over all sampled placements.
Numerical exploration only.
"""
import sys, time
import numpy as np
import highspy
import networkx as nx
from scipy.spatial import cKDTree
from clique_lp import overlap_matrix_pairs, legal_random

class CliqueLP2:
    def __init__(self, P):
        self.P = np.asarray(P, dtype=float)
        self.n = len(self.P)
        self.tree = cKDTree(self.P[:, :2])
        self.cons_keys = set()
        self.ncons = 0
        self.h = highspy.Highs()
        self.h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        self.h.addVars(self.n, np.zeros(self.n), np.full(self.n, inf))
        self.h.changeColsCost(self.n, np.arange(self.n, dtype=np.int32), -np.ones(self.n))

    def overlaps(self, i, J):
        J = np.asarray(J, dtype=np.int64)
        if len(J) == 0:
            return np.zeros(0, dtype=bool)
        return overlap_matrix_pairs(self.P, np.full(len(J), i), J)

    def neighbours(self, i):
        J = np.array(self.tree.query_ball_point(self.P[i, :2], np.sqrt(2) - 1e-12), dtype=np.int64)
        J = J[J != i]
        return J[self.overlaps(i, J)]

    def add_con(self, idx):
        idx = np.unique(np.asarray(idx, dtype=np.int32))
        key = idx.tobytes()
        if key in self.cons_keys or len(idx) < 2:
            return False
        self.cons_keys.add(key)
        self.ncons += 1
        self.h.addRow(-highspy.kHighsInf, 1.0, len(idx), idx, np.ones(len(idx)))
        return True

    def extend(self, clique):
        """greedily extend clique over all placements (prefer larger mu)."""
        cl = list(clique)
        cand = None
        for v in cl:
            nb = set(self.neighbours(v).tolist())
            cand = nb if cand is None else (cand & nb)
        cand -= set(cl)
        cand = list(cand)
        # order by mu desc then random
        cand.sort(key=lambda j: -self.mu[j] if hasattr(self, 'mu') else 0)
        for j in cand:
            if all(self.overlaps(j, [v])[0] for v in cl):
                cl.append(j)
        return cl

    def seed_point_cliques(self, sites):
        """add clique constraint for each site: all placements containing it."""
        for x, y in sites:
            J = np.array(self.tree.query_ball_point((x, y), np.sqrt(2) / 2 + 1e-12), dtype=np.int64)
            if len(J) < 2:
                continue
            Q = self.P[J]
            c, s = np.cos(Q[:, 2]), np.sin(Q[:, 2])
            dx = x - Q[:, 0]; dy = y - Q[:, 1]
            u = c * dx + s * dy; v = -s * dx + c * dy
            inside = (np.abs(u) < 0.5) & (np.abs(v) < 0.5)
            self.add_con(J[inside])

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        self.mu = np.array(sol.col_value)
        return -self.h.getInfo().objective_function_value

    def separate(self, tol=1e-6, maxadd=500):
        S = np.nonzero(self.mu > 1e-9)[0]
        G = nx.Graph()
        G.add_nodes_from(S.tolist())
        Sset = set(S.tolist())
        for i in S:
            J = np.array(self.tree.query_ball_point(self.P[i, :2], np.sqrt(2) - 1e-12), dtype=np.int64)
            J = J[(J > i)]
            J = np.array([j for j in J if j in Sset], dtype=np.int64)
            if len(J) == 0:
                continue
            ov = self.overlaps(i, J)
            for j in J[ov]:
                G.add_edge(int(i), int(j))
        added = 0
        best = 0.0
        viol = []
        for cl in nx.find_cliques(G):
            w = self.mu[cl].sum()
            best = max(best, w)
            if w > 1 + tol:
                viol.append((w, cl))
        viol.sort(key=lambda t: -t[0])
        for w, cl in viol[:maxadd]:
            if self.add_con(self.extend(cl)):
                added += 1
        return added, best

def run(L, npl, seed=0, extra=None, iters=200, site_h=0.1, verbose=True):
    rng = np.random.default_rng(seed)
    P = legal_random(L, npl, rng)
    if extra is not None:
        P = np.vstack([P, extra])
    lp = CliqueLP2(P)
    g = np.arange(site_h / 2, L, site_h)
    lp.seed_point_cliques([(x, y) for x in g for y in g])
    val = None
    for it in range(iters):
        t0 = time.time()
        val = lp.solve()
        added, best = lp.separate()
        if verbose:
            print(f'it {it} mass={val:.4f} cons={lp.ncons} maxclique={best:.4f} added={added} t={time.time()-t0:.1f}', flush=True)
        if added == 0:
            break
    return val, lp

if __name__ == '__main__':
    L = float(sys.argv[1]); npl = int(sys.argv[2])
    val, lp = run(L, npl)
    print('RESULT', L, npl, val)
