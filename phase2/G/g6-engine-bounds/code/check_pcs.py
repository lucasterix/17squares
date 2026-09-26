"""
Separate check of the chain-aware probing (pcs): every face elimination by the CHAIN part of _probe_semi is
re-derived by the independent LP checker of check_f.py (linprog arcs on the probed box with the probed face
decided + LP feasibility of the difference-constraint system).  Since the kernel uses node-box arcs for pairs
whose squares did not change (weaker, still valid), the independent check (all arcs from the probed box) must
also report infeasibility.

The capture replays the probing of _probe_semi in Python (same sub-kernels _fbbt, _arcs_dir, _arc_one,
_bf_override) at the nodes of a complete DFS with tighteners [ChainTighten, CapturingProbeSemi]; the tree itself
is driven by the numba kernel (identical decisions), the Python replay only records eliminations.
exit 0 iff all captured eliminations are confirmed.
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine6 import *            # noqa
import engine6 as E6
import probe6 as P6
from engine import _fbbt
from instrument import case_params
from check_f import check_capture

G = os.path.dirname(HERE)


class CapturingProbeSemi(P6.ProbeSemi):
    def __init__(self, prof, cap=40, rate=0.2, **kw):
        super().__init__(prof, **kw)
        self.caps = []
        self.cap = cap
        self.rate = rate
        self.elim = 0
        self.rng = np.random.default_rng(3)

    def tighten(self, eng, lo, hi):
        if len(self.caps) < self.cap and self.rng.random() < self.rate:
            self.replay(eng, lo.copy(), hi.copy())
        return super().tighten(eng, lo, hi)

    def replay(self, eng, lo, hi):
        p_ = eng.p
        n = eng.n
        st = eng.status
        df = eng.dface
        ND = len(self.dc)
        A_lo = np.zeros((ND, p_.P)); A_hi = np.zeros((ND, p_.P))
        for d in range(ND):
            if P6._arcs_dir(lo, hi, n, st, df, p_.pf_start, p_.f_i, p_.f_j, p_.f_nx, p_.f_ny, p_.f_h, eng.sameclass,
                            self.dc[d], self.ds[d], TOL_FEAS, A_lo[d], A_hi[d]):
                return
        rptr, rcol, rval, rlb, rub, nrows = eng.rptr.copy(), eng.rcol.copy(), eng.rval.copy(), eng.rlb.copy(), eng.rub.copy(), eng.nrows
        s0 = rptr[nrows]
        for p in range(p_.P):
            if st[p] != 0:
                continue
            i, j = int(p_.f_i[p_.pf_start[p]]), int(p_.f_j[p_.pf_start[p]])
            xl, xu, yl, yu = E6._pair_rect(lo, hi, n, i, j, eng.sameclass[p])
            feas = []
            for f in range(p_.pf_start[p], p_.pf_start[p + 1]):
                nx, ny = p_.f_nx[f], p_.f_ny[f]
                ub = (nx * xu if nx > 0 else nx * xl) + (ny * yu if ny > 0 else ny * yl)
                if ub >= p_.f_h[f] - TOL_FEAS:
                    feas.append(f)
            if len(feas) < 2 or len(feas) > self.maxcnt:
                continue
            for f in feas:
                nx, ny = p_.f_nx[f], p_.f_ny[f]
                q = s0
                rcol[q] = i; rval[q] = -nx; rcol[q + 1] = n + i; rval[q + 1] = -ny
                rcol[q + 2] = j; rval[q + 2] = nx; rcol[q + 3] = n + j; rval[q + 3] = ny
                rptr[nrows + 1] = q + 4; rlb[nrows] = p_.f_h[f]; rub[nrows] = 1e30
                lw, hw = lo.copy(), hi.copy()
                if _fbbt(lw, hw, rptr, rcol, rval, rlb, rub, nrows + 1, self.maxround):
                    continue
                chg = np.zeros(n, dtype=np.bool_)
                for a in range(n):
                    chg[a] = (lw[a] - lo[a] > self.thr) or (hi[a] - hw[a] > self.thr) or (lw[n + a] - lo[n + a] > self.thr) or (hi[n + a] - hw[n + a] > self.thr)
                chg[i] = chg[j] = True
                for d in range(ND):
                    T_lo = A_lo[d].copy(); T_hi = A_hi[d].copy()
                    dead = False
                    for q2 in range(p_.P):
                        a, b = int(self.pi[q2]), int(self.pj[q2])
                        if not (chg[a] or chg[b]):
                            continue
                        if q2 == p:
                            mn, mx, ok = P6._arc_one(lw, hw, n, q2, a, b, 1, f, p_.pf_start, p_.f_i, p_.f_j, p_.f_nx,
                                                     p_.f_ny, p_.f_h, eng.sameclass[q2], self.dc[d], self.ds[d], TOL_FEAS)
                        else:
                            mn, mx, ok = P6._arc_one(lw, hw, n, q2, a, b, st[q2], df[q2], p_.pf_start, p_.f_i, p_.f_j,
                                                     p_.f_nx, p_.f_ny, p_.f_h, eng.sameclass[q2], self.dc[d], self.ds[d], TOL_FEAS)
                        if not ok:
                            dead = True
                            break
                        T_lo[q2] = mn; T_hi[q2] = mx
                    if dead:
                        break
                    if P6._bf_plain(lw, hw, n, self.pi, self.pj, self.dc[d], self.ds[d], T_lo, T_hi, self.cmaxround,
                                    1e-9, self.cP, self.cQ):
                        self.elim += 1
                        st2 = st.copy(); st2[p] = 1
                        df2 = df.copy(); df2[p] = f
                        if len(self.caps) < self.cap:
                            psi = float(np.degrees(np.arctan2(self.ds[d], self.dc[d])))
                            self.caps.append((lw.copy(), hw.copy(), st2, df2, psi))
                        break


def main(cases):
    tot = conf = 0
    out = {}
    for case in cases:
        ang, L, ekw = case_params(case)
        prof = Profile(ang, L, case)
        eng = Engine6T(prof, tighteners=[], lpbox=True, **ekw)
        cp = CapturingProbeSemi(prof, cap=40, rate=0.3)
        eng.tighteners = [ChainTighten(prof, 'faces+diag'), cp]
        eng.dfs(stop_on_packing=True, max_nodes=200000, time_limit=300)
        c = sum(1 for s in cp.caps if check_capture(prof, s)[0])
        out[case] = dict(captured=len(cp.caps), confirmed=c, eliminations_seen=cp.elim)
        tot += len(cp.caps); conf += c
        print(case, out[case], flush=True)
    ok = tot == conf and tot > 0
    json.dump(dict(cases=out, captured=tot, confirmed=conf, exit_ok=ok), open(os.path.join(G, 'results', 'check_pcs.json'), 'w'), indent=1)
    print('captured', tot, 'confirmed', conf, 'exit_ok', ok)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
