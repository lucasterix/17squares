"""S4.2 cost simulation II (FLOAT): separate branch and bound for the POCKET sub-word (links L1,L6-L11) and the
CHAIN sub-word (links L1-L5), each in its own TREE coordinates, so that every kink of the LP value (a lateral
cell force changing sign where the relative angle across a link, or the tilt of a frame square against its wall,
passes through 0) is a coordinate hyperplane.

  block angle b := phi_4 (the hub).  Relative angles across block links (link A->B: r = phi_B - phi_A):
  pocket  p = (b, r6, r7, r8, d3, d9, d13, d16):  phi_10 = b + r8, phi_11 = phi_10 - r7, phi_14 = phi_11 - r6
  chain   p = (b, r2, r3, d3, d6, d8):            phi_1 = b - r3,  phi_14 = phi_1 - r2
  frame tilts d_q = phi_q (axis-parallel = 0).

Window: |r| <= w_rel, |d| <= w_frame, b in [b_lo, b_hi]; initial nodes = all orthants (every non-b coordinate
split at 0) x b-slabs of width <= 0.25 deg.
Node test for one branch (see bb_sim.py): fixed basis from the float LP at the node centre, g(p) = dual objective
of lam_B(p) = -B(p)^{-T} e_L;  g-model = g0 - SAFE_G*sum|dg/dp_k| H_k - 2*defect;  dual model
lam_i0 - SAFE_L*sum|dlam_i/dp_k| H_k;  a dual that may become negative is admitted with the rigorous slack
penalty  c^T z >= -lam^T r - sum_{lam_i<0} |lam_i| S_i  (S_i = bound of the slack of row i on the feasible set:
cell rows 2 rho <= 2.5, walls <= U, separations <= 5).  Pass iff g-model - penalty >= U + MU.
The node closes when all branches of the sub-word pass.
Usage: bb_tree.py <pocket|chain> <w_rel_deg> <w_frame_deg> <b_lo_deg> <b_hi_deg> [max_nodes] [cpu_cap_s]"""
import sys, json, math, time, itertools
import numpy as np
sys.path.insert(0, '.')
import word
from word import build, word_lp, NV, IL, D2R, U, PP, SQ, BB

SAFE_G = 1.10
SAFE_L = 1.02
MU = 1e-5
FD = 1e-6
CE = np.zeros(NV); CE[IL] = 1.0
FULL_LINKS = list(word.LINKS)
GROUPS = {'chain': ['L1', 'L2', 'L3', 'L4', 'L5'], 'pocket': ['L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11']}
COORDS = {'pocket': ['b', 'r6', 'r7', 'r8', 'd3', 'd9', 'd13', 'd16'], 'chain': ['b', 'r2', 'r3', 'd3', 'd6', 'd8']}


def ang_of(mode, p):
    b = p[0]
    a = {q: (b if q in (14, 1, 4, 11, 10) else 0.0) for q in SQ}
    if mode == 'pocket':
        _, r6, r7, r8, d3, d9, d13, d16 = p
        a[10] = b + r8; a[11] = a[10] - r7; a[14] = a[11] - r6
        a[3], a[9], a[13], a[16] = d3, d9, d13, d16
    else:
        _, r2, r3, d3, d6, d8 = p
        a[1] = b - r3; a[14] = a[1] - r2
        a[3], a[6], a[8] = d3, d6, d8
    return a


def group_branches(group):
    act = [x for x in PP if x in GROUPS[group]]
    return [dict(zip(act, bits)) for bits in itertools.product((0, 1), repeat=len(act))]


def pick_basis(A, rhs, z0, lam):
    slack = rhs - A @ z0
    rows = []
    for i in [i for i in range(len(rhs)) if lam[i] > 1e-10]:
        if np.linalg.matrix_rank(A[rows + [i]], tol=1e-9) == len(rows) + 1:
            rows.append(i)
    for i in np.argsort(slack):
        if len(rows) == NV or slack[i] > 1e-7:
            break
        if int(i) in rows:
            continue
        if np.linalg.matrix_rank(A[rows + [int(i)]], tol=1e-9) == len(rows) + 1:
            rows.append(int(i))
    return rows if len(rows) == NV else None


def slack_bound(tag):
    if tag[0] == 'cell':
        return 2.5
    if tag[0] == 'wall':
        return U
    return 5.0


def branch_test(mode, p0, H, br):
    dim = len(p0)
    ang0 = ang_of(mode, p0)
    v0, res = word_lp(ang0, br, want_x=True)
    if not math.isfinite(v0):
        return 'infeasible', dict(v0=None)
    A, rhs, tags = build(ang0, br)
    lam0 = -res.ineqlin.marginals
    rows = pick_basis(A, rhs, res.x, lam0)
    if rows is None:
        return 'nobasis', dict(v0=v0, split=int(np.argmax(H)), why='nobasis')
    S = np.array([slack_bound(tags[r]) for r in rows])

    def gl(p):
        A_, r_, _ = build(ang_of(mode, p), br)
        B = A_[rows]
        return np.linalg.solve(B, r_[rows])[IL], -np.linalg.solve(B.T, CE)
    g0, l0 = gl(p0)
    Jg = np.zeros(dim); Jl = np.zeros((NV, dim))
    for k in range(dim):
        if H[k] == 0:
            continue
        e = np.zeros(dim); e[k] = FD
        gp, lp = gl(p0 + e); gm, lm = gl(p0 - e)
        Jg[k] = (gp - gm)/(2*FD); Jl[:, k] = (lp - lm)/(2*FD)
    lin = np.abs(Jg)*H
    gv, _ = gl(p0 - np.sign(Jg)*H)
    defect = max(0.0, (g0 - lin.sum()) - gv)
    gmod = g0 - SAFE_G*lin.sum() - 2*defect
    lmod = l0 - SAFE_L*(np.abs(Jl) @ H)
    szero = (np.abs(l0) < 1e-10) & (np.abs(Jl).max(axis=1) < 1e-8)
    neg = (lmod < 0) & ~szero
    pen = float(np.sum(-lmod[neg]*S[neg]))
    tot = gmod - pen
    info = dict(v0=v0, g0=g0, gmod=gmod, pen=pen, tot=tot, rows=rows)
    if tot >= U + MU:
        return 'pass', info
    contrib = SAFE_G*lin + (SAFE_L*(np.abs(Jl[neg])*H[None, :])*S[neg][:, None]).sum(axis=0)
    info['split'] = int(np.argmax(contrib))
    info['why'] = 'g' if gmod < U + MU else 'pen'
    return 'fail', info


def run(mode, w_rel, w_frame, blo, bhi, max_nodes=20000, cpu_cap=900.0, log=print):
    t0 = time.process_time()
    names = COORDS[mode]
    wv = [w_rel*D2R if n[0] == 'r' else w_frame*D2R for n in names[1:]]
    nb = max(1, int(math.ceil((bhi - blo)/0.25)))
    bedges = np.linspace(blo*D2R, bhi*D2R, nb + 1)
    brs = group_branches(mode)
    stack = []
    for j in range(nb):
        for signs in itertools.product((0, 1), repeat=len(wv)):
            lo = np.array([bedges[j]] + [(-w if s == 0 else 0.0) for w, s in zip(wv, signs)])
            hi = np.array([bedges[j + 1]] + [(0.0 if s == 0 else w) for w, s in zip(wv, signs)])
            stack.append((lo, hi, list(range(len(brs))), 0))
    n_init = len(stack)
    st = dict(initial_nodes=n_init, nodes=0, leaves=0, branch_tests=0, infeasible=0, nobasis=0, fail_g=0,
              fail_pen=0, split_dims={}, max_depth=0, min_v0=math.inf, min_tot_pass=math.inf, max_pen_pass=0.0,
              centre_below_U=0)
    aborted = None
    while stack:
        if st['nodes'] >= max_nodes:
            aborted = 'max_nodes'; break
        if time.process_time() - t0 > cpu_cap:
            aborted = 'cpu_cap'; break
        lo, hi, pend, depth = stack.pop()
        st['nodes'] += 1; st['max_depth'] = max(st['max_depth'], depth)
        p0 = 0.5*(lo + hi); H = 0.5*(hi - lo)
        still, votes = [], {}
        with_ctx = [l for l in FULL_LINKS if l[0] in GROUPS[mode]]
        word.LINKS = with_ctx
        try:
            for bi in pend:
                s, info = branch_test(mode, p0, H, brs[bi])
                st['branch_tests'] += 1
                if s == 'infeasible':
                    st['infeasible'] += 1; continue
                st['min_v0'] = min(st['min_v0'], info['v0'])
                if info['v0'] < U:
                    st['centre_below_U'] += 1
                if s == 'pass':
                    st['min_tot_pass'] = min(st['min_tot_pass'], info['tot'])
                    st['max_pen_pass'] = max(st['max_pen_pass'], info['pen'])
                    continue
                st['fail_' + info['why']] = st.get('fail_' + info['why'], 0) + 1
                still.append(bi)
                votes[info['split']] = votes.get(info['split'], 0) + 1
        finally:
            word.LINKS = FULL_LINKS
        if not still:
            st['leaves'] += 1
            continue
        if st['centre_below_U'] > 0:
            aborted = 'centre below U at p=%s' % [round(x/D2R, 5) for x in p0]; break
        k = max(votes.items(), key=lambda kv: kv[1])[0]
        st['split_dims'][names[k]] = st['split_dims'].get(names[k], 0) + 1
        mid = 0.5*(lo[k] + hi[k])
        hA = hi.copy(); hA[k] = mid
        lB = lo.copy(); lB[k] = mid
        stack.append((lo, hA, still, depth + 1))
        stack.append((lB, hi, still, depth + 1))
        if st['nodes'] % 100 == 0:
            log("nodes %d leaves %d stack %d tests %d cpu %.0f s splits %s" % (
                st['nodes'], st['leaves'], len(stack), st['branch_tests'], time.process_time() - t0, st['split_dims']))
    st.update(cpu_s=time.process_time() - t0, aborted=aborted, pending_nodes=len(stack),
              ms_per_branch_test=1000*(time.process_time() - t0)/max(1, st['branch_tests']))
    return st


if __name__ == "__main__":
    mode = sys.argv[1]; w_rel = float(sys.argv[2]); w_frame = float(sys.argv[3])
    blo = float(sys.argv[4]); bhi = float(sys.argv[5])
    mx = int(sys.argv[6]) if len(sys.argv) > 6 else 20000
    cap = float(sys.argv[7]) if len(sys.argv) > 7 else 900.0
    st = run(mode, w_rel, w_frame, blo, bhi, mx, cap, log=lambda s: print(s, flush=True))
    st.update(mode=mode, w_rel_deg=w_rel, w_frame_deg=w_frame, b_range_deg=[blo, bhi], SAFE_G=SAFE_G,
              SAFE_L=SAFE_L, MU=MU)
    fn = '../runs/bb_tree_%s_wr%.3f_wf%.3f_b%.2f-%.2f.json' % (mode, w_rel, w_frame, blo, bhi)
    json.dump(st, open(fn, 'w'), indent=1)
    print(json.dumps(st, indent=1))
