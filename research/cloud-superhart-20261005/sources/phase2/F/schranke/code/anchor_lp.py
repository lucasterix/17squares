"""Anchored charge LP (numerical): some squares restricted to small placement boxes
(anchors), others generic (placements avoiding the anchors' sure regions).

LP: min M(w)  s.t.  F(p) >= G_g (generic rows), F(p) >= G_a (anchor-class rows),
     sum_classes n_c * G_c = 17.   Node infeasible (numerically) iff M* < 17.
D4-symmetric orbit weights are used (valid for any node; weaker when the node is
not symmetric).
"""
import numpy as np, highspy, time
from sweep import sweep_multi

def box_lines(L, th, r, box=None):
    """Legal centre set: world x in [max(r,x0), min(L-r,x1)], y similarly (box may be None)."""
    c, s = np.cos(th), np.sin(th)
    xl, xh, yl, yh = r, L - r, r, L - r
    if box is not None:
        xl = max(xl, box[0]); xh = min(xh, box[1]); yl = max(yl, box[2]); yh = min(yh, box[3])
    if xl > xh or yl > yh:
        return None
    lo_a = [-s / c]; lo_b = [yl / c]; hi_a = [-s / c]; hi_b = [yh / c]
    if s > 1e-15:
        hi_a.append(c / s); hi_b.append(-xl / s)
        lo_a.append(c / s); lo_b.append(-xh / s)
    corners = np.array([[xl, yl], [xh, yl], [xl, yh], [xh, yh]])
    cu = c * corners[:, 0] + s * corners[:, 1]
    return (np.array(lo_a), np.array(lo_b), np.array(hi_a), np.array(hi_b), cu.min(), cu.max())

def sweep_class(fs, W, L, th, b, r, box, forbid, thr, K=6, bigw=1e6):
    ll = box_lines(L, th, r, box)
    if ll is None:
        return []
    u0, u1, v0, v1, w = fs.boxes(th, b, W)
    if forbid is not None and len(forbid):
        c, s = np.cos(th), np.sin(th)
        fu = c * forbid[:, 0] + s * forbid[:, 1]; fv = -s * forbid[:, 0] + c * forbid[:, 1]
        eps = 1e-9
        u0 = np.concatenate([u0, fu - 0.5 + eps]); u1 = np.concatenate([u1, fu + 0.5 - eps])
        v0 = np.concatenate([v0, fv - 0.5 + eps]); v1 = np.concatenate([v1, fv + 0.5 - eps])
        w = np.concatenate([w, np.full(len(fu), bigw)])
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
    from sweep import add_sentinel
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
    from sweep import legal_point_in_cell
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r, box=box, forbid=forbid)
            if p is not None:
                out.append((val, p))
    return out

class AnchorLP:
    def __init__(self, osys, L, classes, b=0.4999):
        """classes: list of dict(n=count, thetas=[...], box=None|(x0,x1,y0,y1), forbid=array|None)"""
        self.S = osys; self.L = L; self.b = b; self.classes = classes
        K = len(osys.orbits); C = len(classes)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), osys.cost)
        h.addVars(C, np.full(C, -inf), np.full(C, inf))
        idx = np.arange(K, K + C, dtype=np.int32)
        h.addRow(17.0, 17.0, C, idx, np.array([cl['n'] for cl in classes], float))
        self.h = h; self.K = K; self.C = C
        self.rows = 0

    def add_row(self, ci, p):
        if not hasattr(self, 'rowlog'):
            self.rowlog = []
        self.rowlog.append((ci, p))
        r = self.S.row(p, self.b)
        nz = np.nonzero(r)[0]
        idx = np.concatenate([nz, [self.K + ci]]).astype(np.int32)
        val = np.concatenate([r[nz], [-1.0]])
        self.h.addRow(0.0, highspy.kHighsInf, len(idx), idx, val)
        self.rows += 1

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:]
        return float(self.S.cost @ self.w)

    def loop(self, maxit=200, verbose=True, K=6):
        M = None
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
            nviol = 0; mins = []
            for ci, cl in enumerate(self.classes):
                g = self.G[ci]
                cm = np.inf
                for th in cl['thetas']:
                    r = 0.5 * (abs(np.cos(th)) + abs(np.sin(th)))
                    res = sweep_class(self.S.fs, W, self.L, th, self.b, r, cl.get('box'), cl.get('forbid'), g - 1e-7, K)
                    for v, p in res:
                        cm = min(cm, v)
                        if v < g - 1e-7:
                            self.add_row(ci, p); nviol += 1
                mins.append(cm - g)
            if verbose and (it % 5 == 0 or nviol == 0):
                print(f'  it {it} M={M:.5f} G={np.round(self.G,4)} slack_min={np.round(mins,5)} rows={self.rows} viol={nviol} t={time.time()-t0:.1f}', flush=True)
            if nviol == 0:
                break
        return M


class MaxGenLP(AnchorLP):
    """max generic mass t given anchors: min cost.w - sum_a n_a*G_a  s.t. F>=1 (generic, class 0), F>=G_a (anchor classes)."""
    def __init__(self, osys, L, classes, b=0.4999):
        self.S = osys; self.L = L; self.b = b; self.classes = classes
        K = len(osys.orbits); C = len(classes)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), osys.cost)
        # class 0 generic: G_0 fixed to 1 ; anchors free
        lo = np.array([1.0] + [-inf] * (C - 1)); hi = np.array([1.0] + [inf] * (C - 1))
        h.addVars(C, lo, hi)
        costs = np.array([0.0] + [-cl['n'] for cl in classes[1:]])
        h.changeColsCost(C, np.arange(K, K + C, dtype=np.int32), costs)
        self.h = h; self.K = K; self.C = C; self.rows = 0

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:]
        return self.h.getInfo().objective_function_value
