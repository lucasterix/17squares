"""S4.2 cost simulation (FLOAT): a branch-and-bound over the window T_B(W) (block angle b in I_b, eleven
deviations in [-w, w]) with the node test that the rigorous version will use, evaluated in floating point:

  node Theta (12-dim box), branch beta of a (sub-)word LP:
    - float LP at the node centre p0 -> optimal primal z0, duals lam0 (HiGHS);
    - basis rows R: the dual support {lam0 > 0} completed by active zero-dual rows to a nonsingular 23 x 23 B;
    - fixed-basis functions   g(p) = e_L^T B(p)^{-1} r_B(p)   (dual objective of lam_B(p)),
                              lam_B(p) = -B(p)^{-T} e_L        (exact dual solution for the fixed basis);
      by weak duality LP(p, beta) >= g(p) for every p with lam_B(p) >= 0 (valid for ANY p, no optimality needed);
    - mean-value model over the node: g >= g(p0) - SAFE*sum_k |dg/dp_k| H_k - 2*(curvature defect at the worst
      linear vertex), and the same first-order model for every basic dual (structurally zero duals,
      |lam| < 1e-10 with zero gradient, are accepted);
    - pass iff g-model >= U + mu and all dual models >= 0.  Otherwise the dimension with the largest
      contribution gets a split vote; tests that passed on a parent are inherited by the children.
  mode 'full' : the node closes when all 128 branches of the full word LP pass.
  mode 'split': the node closes when all 16 branches of the POCKET sub-LP (links L1,L6-L11) pass, or all 8
                branches of the CHAIN sub-LP (L1-L5) pass (valid: L >= max(chain LP, pocket LP), so a pair of
                realised branches is covered as soon as one of its two sub-LPs is >= U).
  Infeasible branch LPs are counted separately (the rigorous version needs a Farkas certificate for them).
The rigorous version replaces the float mean-value model by an interval enclosure of the gradient
(python-flint arb); SAFE = 1.25 and the curvature probe mimic that overestimation.
Usage: bb_sim.py <mode> <w_deg> <b_lo_deg> <b_hi_deg> [max_nodes] [cpu_cap_s]
Writes runs/bb_sim_<mode>_w<w>_b<lo>-<hi>.json; progress lines in the log every 25 nodes."""
import sys, json, math, time
import numpy as np
sys.path.insert(0, '.')
import word
from word import build, word_lp, burns_angles, BLOCK, FRAME, NV, IL, D2R, U, PP

SAFE = 1.25
MU = 1e-5
FD = 1e-6
DIRS = BLOCK + FRAME                       # [14,1,4,11,10,3,6,8,9,13,16]
DIM = 1 + len(DIRS)
CE = np.zeros(NV); CE[IL] = 1.0
FULL_LINKS = list(word.LINKS)
GROUPS = {'full': [l[0] for l in FULL_LINKS],
          'chain': ['L1', 'L2', 'L3', 'L4', 'L5'],
          'pocket': ['L1', 'L6', 'L7', 'L8', 'L9', 'L10', 'L11']}


class Sub:
    """context manager restricting word.LINKS to a group of links"""
    def __init__(self, group):
        self.keep = GROUPS[group]
    def __enter__(self):
        word.LINKS = [l for l in FULL_LINKS if l[0] in self.keep]
    def __exit__(self, *a):
        word.LINKS = FULL_LINKS


def group_branches(group):
    act = [p for p in PP if p in GROUPS[group]]
    import itertools
    return [dict(zip(act, bits)) for bits in itertools.product((0, 1), repeat=len(act))]


def ang_of(p):
    return burns_angles(p[0], {q: p[1 + i] for i, q in enumerate(DIRS)})


def pick_basis(A, rhs, z0, lam):
    slack = rhs - A @ z0
    S = [i for i in range(len(rhs)) if lam[i] > 1e-10]
    rows = []
    for i in S:
        if np.linalg.matrix_rank(A[rows + [i]], tol=1e-9) == len(rows) + 1:
            rows.append(i)
    for i in np.argsort(slack):
        if len(rows) == NV:
            break
        if slack[i] > 1e-7:
            break
        if int(i) in rows:
            continue
        if np.linalg.matrix_rank(A[rows + [int(i)]], tol=1e-9) == len(rows) + 1:
            rows.append(int(i))
    return rows if len(rows) == NV else None


def gl(p, br, rows):
    A, rhs, _ = build(ang_of(p), br)
    B = A[rows]
    z = np.linalg.solve(B, rhs[rows])
    lam = -np.linalg.solve(B.T, CE)
    return z[IL], lam


def branch_test(p0, H, br):
    """(inside a Sub context) returns (status, info), status in {'pass','fail','infeasible','nobasis'}"""
    ang0 = ang_of(p0)
    v0, res = word_lp(ang0, br, want_x=True)
    if not math.isfinite(v0):
        return 'infeasible', dict(v0=None)
    A, rhs, tags = build(ang0, br)
    lam0 = -res.ineqlin.marginals
    rows = pick_basis(A, rhs, res.x, lam0)
    if rows is None:
        return 'nobasis', dict(v0=v0)
    g0, l0 = gl(p0, br, rows)
    Jg = np.zeros(DIM); Jl = np.zeros((NV, DIM))
    for k in range(DIM):
        if H[k] == 0:
            continue
        e = np.zeros(DIM); e[k] = FD
        gp, lp = gl(p0 + e, br, rows)
        gm, lm = gl(p0 - e, br, rows)
        Jg[k] = (gp - gm)/(2*FD); Jl[:, k] = (lp - lm)/(2*FD)
    lin = np.abs(Jg)*H
    glin = g0 - lin.sum()
    pv = p0 - np.sign(Jg)*H
    gv, _ = gl(pv, br, rows)
    defect = max(0.0, glin - gv)
    gmod = g0 - SAFE*lin.sum() - 2*defect
    lmod = l0 - SAFE*(np.abs(Jl) @ H)
    structural_zero = (np.abs(l0) < 1e-10) & (np.abs(Jl).max(axis=1) < 1e-8)
    lam_ok = bool(np.all((lmod >= 0) | structural_zero))
    info = dict(v0=v0, g0=g0, gmod=gmod, defect=defect)
    if gmod >= U + MU and lam_ok:
        return 'pass', info
    if gmod < U + MU:
        k = int(np.argmax(lin))
    else:
        bad = np.where((lmod < 0) & ~structural_zero)[0]
        i = bad[np.argmin(lmod[bad])]
        k = int(np.argmax(np.abs(Jl[i])*H))
    info['split'] = k
    info['why'] = 'g' if gmod < U + MU else 'lam'
    return 'fail', info


def run(mode, w_deg, blo, bhi, max_nodes=4000, cpu_cap=1500.0, log=print):
    t0 = time.process_time()
    lo = np.array([blo*D2R] + [-w_deg*D2R]*len(DIRS))
    hi = np.array([bhi*D2R] + [w_deg*D2R]*len(DIRS))
    groups = ['full'] if mode == 'full' else ['pocket', 'chain']
    brs = {g: group_branches(g) for g in groups}
    pend0 = {g: list(range(len(brs[g]))) for g in groups}
    stack = [(lo, hi, pend0, 0)]
    stats = dict(nodes=0, leaves=0, branch_tests=0, infeasible=0, nobasis=0, fail_g=0, fail_lam=0,
                 closed_by={g: 0 for g in groups}, split_dims={}, max_depth=0, min_v0=math.inf,
                 below_U_centre=0, leaf_b_widths_deg=[])
    aborted = None
    while stack:
        if stats['nodes'] >= max_nodes:
            aborted = 'max_nodes'; break
        if time.process_time() - t0 > cpu_cap:
            aborted = 'cpu_cap'; break
        lo_, hi_, pend, depth = stack.pop()
        stats['nodes'] += 1
        stats['max_depth'] = max(stats['max_depth'], depth)
        p0 = 0.5*(lo_ + hi_); H = 0.5*(hi_ - lo_)
        newpend, votes, closed = {}, {}, None
        for g in groups:
            still = []
            with Sub(g):
                for jj, bi in enumerate(pend[g]):
                    st, info = branch_test(p0, H, brs[g][bi])
                    stats['branch_tests'] += 1
                    if st == 'infeasible':
                        stats['infeasible'] += 1; continue
                    if info.get('v0') is not None:
                        stats['min_v0'] = min(stats['min_v0'], info['v0'])
                    if st == 'nobasis':
                        stats['nobasis'] += 1; still.append(bi)
                        k = int(np.argmax(H)); votes[k] = votes.get(k, 0) + 1; continue
                    if st == 'pass':
                        continue
                    stats['fail_' + info['why']] += 1
                    still.append(bi)
                    votes[info['split']] = votes.get(info['split'], 0) + 1
                    if mode == 'split':
                        still.extend(pend[g][jj + 1:])   # untested branches stay pending
                        break          # this group cannot close this node; try the other group
            newpend[g] = still
            if not still:
                closed = g; break
        if closed is not None:
            stats['leaves'] += 1
            stats['closed_by'][closed] += 1
            stats['leaf_b_widths_deg'].append(round((hi_[0] - lo_[0])/D2R, 5))
            continue
        # a node whose centre value (full LP, or max of the two sub-LPs) is below U cannot be certified
        k = max(votes.items(), key=lambda kv: kv[1])[0]
        stats['split_dims'][str(k)] = stats['split_dims'].get(str(k), 0) + 1
        mid = 0.5*(lo_[k] + hi_[k])
        hiA = hi_.copy(); hiA[k] = mid
        loB = lo_.copy(); loB[k] = mid
        # children inherit only the still-pending branches of each group (passed ones stay passed)
        for g in groups:
            if g not in newpend:
                newpend[g] = pend[g]
        stack.append((lo_, hiA, newpend, depth + 1))
        stack.append((loB, hi_, newpend, depth + 1))
        if stats['nodes'] % 25 == 0:
            log("nodes %d leaves %d stack %d depth %d tests %d cpu %.0f s closed_by %s splits %s" % (
                stats['nodes'], stats['leaves'], len(stack), depth, stats['branch_tests'],
                time.process_time() - t0, stats['closed_by'], stats['split_dims']))
    stats['cpu_s'] = time.process_time() - t0
    stats['aborted'] = aborted
    stats['pending_nodes'] = len(stack)
    stats['ms_per_branch_test'] = 1000*stats['cpu_s']/max(1, stats['branch_tests'])
    lw = stats.pop('leaf_b_widths_deg')
    stats['leaf_b_width_deg_min_max'] = [min(lw), max(lw)] if lw else None
    return stats


if __name__ == "__main__":
    mode = sys.argv[1]
    w = float(sys.argv[2]); blo = float(sys.argv[3]); bhi = float(sys.argv[4])
    mx = int(sys.argv[5]) if len(sys.argv) > 5 else 4000
    cap = float(sys.argv[6]) if len(sys.argv) > 6 else 1500.0
    st = run(mode, w, blo, bhi, mx, cap, log=lambda s: print(s, flush=True))
    st.update(mode=mode, w_deg=w, b_range_deg=[blo, bhi], SAFE=SAFE, MU=MU)
    fn = '../runs/bb_sim_%s_w%.3f_b%.1f-%.1f.json' % (mode, w, blo, bhi)
    json.dump(st, open(fn, 'w'), indent=1)
    print(json.dumps(st, indent=1))
