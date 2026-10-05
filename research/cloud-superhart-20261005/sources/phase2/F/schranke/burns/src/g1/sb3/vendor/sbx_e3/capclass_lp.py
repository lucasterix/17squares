"""Class-profile charge LP (MaxGenLP form) with optional capacity columns.

Classes c = 0..C-1, each: n (count), thetas (grid), box (centre box x0,x1,y0,y1 or None).
Class 0 mass is maximised: min cost.w + capcost.z - sum_{c>=1} n_c G_c
  s.t. charge(p) >= 1 (p in class 0), charge(p) - G_c >= 0 (p in class c>=1).
Profile excluded (numerically) iff optimum < n_0.  NUMERICAL exploration tool.
"""
import sys, time, pickle
import numpy as np, highspy
from kopt import scaled_system
from sweep import sweep_multi, add_sentinel, legal_point_in_cell
from anchor_lp import box_lines
from capacity_lp import candidate_orbits, contain_counts, staircase


class CapClassLP:
    def __init__(self, osys, L, classes, cands=None, b=0.4999, delta=0.01):
        self.S = osys; self.L = L; self.b = b; self.delta = delta
        self.classes = classes; self.cands = cands or []
        K = len(osys.orbits); C = len(classes)
        self.K = K; self.C = C
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'simplex'); h.setOptionValue('simplex_strategy', 1)
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), osys.cost)
        lo = np.array([1.0] + [-inf] * (C - 1)); hi = np.array([1.0] + [inf] * (C - 1))
        h.addVars(C, lo, hi)
        h.changeColsCost(C, np.arange(K, K + C, dtype=np.int32), np.array([0.0] + [-cl['n'] for cl in classes[1:]]))
        self.h = h
        self.P = []; self.PC = []
        self.cols = []; self.colpos = {}
        self.z = np.zeros(0)

    def add_rows(self, items):
        """items: list of (class index, placement)."""
        if not items:
            return
        inf = highspy.kHighsInf
        Parr = np.array([p for _, p in items])
        capco = [contain_counts(self.cands[q]['images'], Parr) for q in self.cols]
        for i, (ci, p) in enumerate(items):
            r = self.S.row(p, self.b)
            nz = np.nonzero(r)[0]
            idx = list(nz); val = list(r[nz])
            idx.append(self.K + ci); val.append(-1.0)
            for j, q in enumerate(self.cols):
                if capco[j][i] > 0:
                    idx.append(self.K + self.C + j); val.append(capco[j][i])
            lb = 1.0 if ci == 0 else 0.0
            # class 0: G_0 fixed at 1 -> charge - 1 >= 0 equivalently
            self.h.addRow(0.0, inf, len(idx), np.array(idx, dtype=np.int32), np.array(val, float))
            self.P.append(p); self.PC.append(ci)

    def add_cols(self, qlist):
        if not qlist:
            return
        Parr = np.array(self.P)
        for q in qlist:
            co = contain_counts(self.cands[q]['images'], Parr)
            nz = np.nonzero(co)[0]
            cost = len(self.cands[q]['images']) * self.cands[q]['cap']
            self.h.addCol(float(cost), 0.0, highspy.kHighsInf, len(nz), nz.astype(np.int32), co[nz])
            self.colpos[q] = len(self.cols); self.cols.append(q)

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        self.w = np.maximum(x[:self.K], 0.0); self.G = x[self.K:self.K + self.C]
        self.z = np.maximum(x[self.K + self.C:], 0.0)
        self.mu = np.abs(np.array(sol.row_dual))
        return self.h.getInfo().objective_function_value

    def price(self, maxadd=40, tol=1e-7):
        if not self.cands:
            return []
        sup = np.nonzero(self.mu > 1e-9)[0]
        if len(sup) == 0:
            return []
        Ps = np.array(self.P)[sup]; ms = self.mu[sup]
        red = []
        for q, cd in enumerate(self.cands):
            if q in self.colpos:
                continue
            gain = float(contain_counts(cd['images'], Ps) @ ms)
            cost = len(cd['images']) * cd['cap']
            if gain > cost + tol:
                red.append((cost - gain, q))
        red.sort()
        return [q for _, q in red[:maxadd]]

    def charge(self, p):
        v = float(self.S.row(p, self.b) @ self.w)
        if len(self.z):
            P1 = np.array([p])
            for j, q in enumerate(self.cols):
                if self.z[j] > 0:
                    v += self.z[j] * contain_counts(self.cands[q]['images'], P1)[0]
        return v

    def separate(self, K=6, tol=1e-7):
        W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
        act = [(self.cands[q]['images'], self.z[j]) for j, q in enumerate(self.cols) if self.z[j] > 1e-12]
        new = []; mins = []
        for ci, cl in enumerate(self.classes):
            g = 1.0 if ci == 0 else self.G[ci]
            cm = np.inf
            for th in cl['thetas']:
                r = 0.5 * (abs(np.cos(th)) + abs(np.sin(th)))
                ll = box_lines(self.L, th, r, cl.get('box'))
                if ll is None:
                    continue
                lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
                u0, u1, v0, v1, w = self.S.fs.boxes(th, self.b, W)
                ext = [(u0, u1, v0, v1, w)]
                for ims, z in act:
                    for R in ims:
                        st = staircase(R, th, z, self.delta)
                        if st is not None:
                            ext.append(st)
                u0 = np.concatenate([e[0] for e in ext]); u1 = np.concatenate([e[1] for e in ext])
                v0 = np.concatenate([e[2] for e in ext]); v1 = np.concatenate([e[3] for e in ext])
                w = np.concatenate([e[4] for e in ext])
                u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
                vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
                vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b,
                                                 len(lo_a), g - tol, K, 0.05)
                for val, cell in zip(vals, cb):
                    if val >= 1e299:
                        continue
                    cm = min(cm, val)
                    if val < g - tol:
                        p = legal_point_in_cell(cell, th, self.L, r, box=cl.get('box'))
                        if p is None:
                            continue
                        if self.charge(p) < g - tol:
                            new.append((ci, p))
            mins.append(cm)
        return new, mins

    def loop(self, maxit=300, price_on=True, verbose=True, K=6, every=5):
        M = None
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            nq = []
            if price_on and self.cands:
                nq = self.price()
                self.add_cols(nq)
                if nq:
                    M = self.solve()
            new, mins = self.separate(K=K)
            self.add_rows(new)
            if verbose and (it % every == 0 or (not new and not nq)):
                nact = int((self.z > 1e-6).sum()) if len(self.z) else 0
                print(f'  it {it} M={M:.6f} G={np.round(self.G, 4)} rows={len(self.P)} cols={len(self.cols)} act={nact} newcols={len(nq)} viol={len(new)} t={time.time()-t0:.1f}', flush=True)
            if not new and not nq:
                break
        return M


def frame_classes(L, f, D, nint=91, nfrm=180):
    th_int = np.linspace(0, np.pi / 4, nint)
    th_frm = np.linspace(0, np.pi / 2, nfrm, endpoint=False)
    return [dict(n=17 - f, thetas=th_int, box=(D, L - D, D, L - D)),
            dict(n=f, thetas=th_frm, box=(0, L, 0, D))]


def seed(lp, L, nper=300, rng=None):
    rng = rng or np.random.default_rng(0)
    items = []
    for ci, cl in enumerate(lp.classes):
        bx = cl.get('box') or (0, L, 0, L)
        for _ in range(nper):
            th = rng.choice(cl['thetas']); r = 0.5 * (abs(np.cos(th)) + abs(np.sin(th)))
            x0, x1, y0, y1 = max(r, bx[0]), min(L - r, bx[1]), max(r, bx[2]), min(L - r, bx[3])
            if x0 <= x1 and y0 <= y1:
                items.append((ci, (rng.uniform(x0, x1), rng.uniform(y0, y1), th)))
    lp.add_rows(items)


if __name__ == '__main__':
    L = 4.675530093604551
    f = int(sys.argv[1]); D = float(sys.argv[2]); usecap = sys.argv[3] == 'cap'
    tag = sys.argv[4] if len(sys.argv) > 4 else f'f{f}_{D}'
    osys, orbs = scaled_system(L)
    cands = candidate_orbits(L, 0.05) if usecap else []
    lp = CapClassLP(osys, L, frame_classes(L, f, D), cands)
    seed(lp, L)
    t0 = time.time()
    M0 = lp.loop(price_on=False, verbose=True, every=10)
    print(f'NOCAP f {f} D {D} max class-0 mass {M0:.6f} need {17-f} margin {M0-(17-f):+.6f} time {time.time()-t0:.0f}', flush=True)
    if usecap:
        M = lp.loop(price_on=True, verbose=True, every=1)
        print(f'CAP f {f} D {D} max class-0 mass {M:.6f} need {17-f} margin {M-(17-f):+.6f} cols {len(lp.cols)} time {time.time()-t0:.0f}', flush=True)
        act = sorted([(float(lp.z[j]), lp.cands[q]['sigma'], lp.cands[q]['images'][0].tolist()) for j, q in enumerate(lp.cols) if lp.z[j] > 1e-7], reverse=True)
        for a in act[:30]:
            print('   active', a, flush=True)
    pickle.dump({'L': L, 'f': f, 'D': D, 'w': lp.w, 'G': lp.G, 'z': lp.z, 'cols': lp.cols, 'P': lp.P, 'PC': lp.PC, 'mu': lp.mu},
                open(f'capclass_{tag}.pkl', 'wb'))
