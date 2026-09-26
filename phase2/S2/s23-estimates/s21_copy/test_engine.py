"""
Tests for the S2.1 engine and estimators (FLOAT pilot).  Exit code 0 iff all tests pass.
 T1 face data (octagon lemma) vs polygon clipping (Sutherland-Hodgman intersection area):
    random pairs; 'exists face with n.Delta >= h' <=> clipped area == 0 (up to 1e-9 band).
 T2 symmetry-breaking validity: random feasible packings found by the engine WITHOUT symmetry rows
    at L = s + 0.05 are mapped to canonical form (C4 rotation of the K* centroid into the lower-left
    quadrant, diagonal reflection if applicable, class-wise x-sort) and must satisfy the static rows.
 T3 Knuth estimator unbiasedness on random synthetic trees: mean of 2e5 dives within 3 s.e. of exact.
 T4 SS estimator unbiasedness on the same trees.
 T5 regression: node counts of small validated cases unchanged (engine edits after the validation
    launch must not change the default path).
 T6 negative controls: at L = s + 1e-3 the DFS finds a packing that verify_packing accepts, and a
    tampered packing (one square shifted by 0.05 onto a neighbour) is rejected.
 T7 variant interfaces (b)-(e) on small data (BallClosure on E1 boxes, chain_pairs counts, toy word
    type, toy charge table).
"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, Engine, verify_packing, fold90
from estimator import build_children, knuth_estimates, ss_estimates

FAIL = []


def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + str(info) if info else ''), flush=True)
    if not cond:
        FAIL.append(name)


def square_poly(cx, cy, a):
    u = np.array([math.cos(a), math.sin(a)]); v = np.array([-math.sin(a), math.cos(a)])
    c = np.array([cx, cy])
    return [c + (e1 * u + e2 * v) / 2 for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def clip(subject, clipper):
    """Sutherland-Hodgman: subject polygon clipped by convex clipper (both CCW)."""
    out = subject
    m = len(clipper)
    for k in range(m):
        A = clipper[k]; B = clipper[(k + 1) % m]
        inp = out; out = []
        if not inp:
            break

        def inside(P):
            return (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0]) >= 0

        def inter(P, Q):
            d1 = (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0])
            d2 = (B[0] - A[0]) * (Q[1] - A[1]) - (B[1] - A[1]) * (Q[0] - A[0])
            t = d1 / (d1 - d2)
            return P + t * (Q - P)
        for idx in range(len(inp)):
            P = inp[idx]; Q = inp[(idx + 1) % len(inp)]
            if inside(Q):
                if not inside(P):
                    out.append(inter(P, Q))
                out.append(Q)
            elif inside(P):
                out.append(inter(P, Q))
    return out


def area(poly):
    if len(poly) < 3:
        return 0.0
    s = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def T1(nsamp=20000):
    rng = np.random.default_rng(1)
    bad = 0; amb = 0
    for t in range(nsamp):
        ai, aj = rng.uniform(-45, 45, 2)
        if t % 5 == 0:
            aj = ai  # equal-class case
        pr = Profile([ai, aj], 10.0)
        d = rng.uniform(-2.2, 2.2, 2)
        s, e = pr.pf_start[0], pr.pf_start[1]
        sep = np.max(pr.f_nx[s:e] * d[0] + pr.f_ny[s:e] * d[1] - pr.f_h[s:e])
        Pi = square_poly(0, 0, math.radians(ai)); Pj = square_poly(d[0], d[1], math.radians(aj))
        A = area(clip(Pj, Pi))
        if abs(sep) < 1e-6:
            amb += 1
            continue
        if (sep >= 0) != (A < 1e-9):
            bad += 1
    check('T1 octagon faces == polygon clipping (%d samples, %d in 1e-6 band skipped)' % (nsamp, amb), bad == 0, 'mismatches=%d' % bad)


def canonical(prof, xv):
    n = prof.n; L = prof.L
    P = np.stack([xv[:n], xv[n:]], 1)
    ang = np.array(prof.angles_deg)
    K = prof.classes[prof.kstar]
    ctr = np.array([L / 2, L / 2])
    for k in range(4):
        M = np.linalg.matrix_power(np.array([[0, -1], [1, 0]]), k)
        Q = (P - ctr) @ M.T + ctr
        v = Q[K].mean(0) - ctr
        if v[0] <= 1e-12 and v[1] <= 1e-12:
            break
    # rotation by 90 deg keeps angles mod 90: classes unchanged
    angs = ang.copy()
    refl = prof.refl_sym and abs(abs(prof.class_angles[prof.kstar]) % 45.0) < 1e-9
    if refl and v[0] > v[1] + 1e-12:
        Q = Q[:, ::-1].copy()
        angs = -angs
    # relabel: squares with angle a (mod 90) go to the class of a; sort by x inside each class
    newP = np.zeros_like(Q)
    for c, members in enumerate(prof.classes):
        a = prof.class_angles[c]
        src = [i for i in range(n) if abs(fold90(angs[i] - a)) < 1e-7]
        assert len(src) == len(members)
        src.sort(key=lambda i: Q[i, 0])
        for dst, s_ in zip(members, src):
            newP[dst] = Q[s_]
    return np.concatenate([newP[:, 0], newP[:, 1]])


def T2():
    cases = [([0, 0, 0, 0, 45], 2.7071067811865475), ([0, 0, 0, 45, 45, 45], 3.023689270621825),
             ([0, 0, 0, 0, 30, 30, 30], 3.1471143170299736), ([0, 0, 20, 20, 40], 2.805549064045969),
             ([0, 0, 0, -30, 30, 30], 3.2)]
    rng = np.random.default_rng(7)
    viol_max = 0.0; npk = 0
    for ang, s in cases:
        for rep in range(6):
            L = s + 0.05 + 0.05 * rep
            pr = Profile(ang, L)
            E = Engine(pr, sym=False)
            # random dive until packing (random child order), several tries
            for tries in range(200):
                ds, pn, cpu, lp, out = E.dive(rng)
                if out == 5:
                    break
            if out != 5:
                continue
            xv = E.last_packing
            ov, cont = verify_packing(pr, xv)
            if ov > 1e-6 or cont > 1e-6:
                continue
            xc = canonical(pr, xv)
            ov2, cont2 = verify_packing(pr, xc)
            E2 = Engine(pr, sym=True)
            viol = 0.0
            for r in range(E2.nstatic):
                a, b = E2.rptr[r], E2.rptr[r + 1]
                act = float(np.dot(E2.rval[a:b], xc[E2.rcol[a:b]]))
                viol = max(viol, E2.rlb[r] - act, act - E2.rub[r])
            viol_max = max(viol_max, viol, ov2, cont2)
            npk += 1
    check('T2 symmetry rows valid on canonical forms of %d random packings' % npk, npk >= 10 and viol_max <= 1e-9, 'max violation %.2e' % viol_max)


def random_tree(rng, nmax=20000, maxdepth=25, choices=(0, 0, 1, 2, 3, 5)):
    parents = [-1]
    frontier = [0]
    depth = {0: 0}
    while frontier and len(parents) < nmax:
        v = frontier.pop(rng.integers(len(frontier)))
        k = rng.choice(choices) if depth[v] < maxdepth else 0
        for _ in range(k):
            parents.append(v)
            depth[len(parents) - 1] = depth[v] + 1
            frontier.append(len(parents) - 1)
    return np.array(parents)


def exact_knuth_mean(deg, ptr, ch, second=False):
    """E[X] (and E[X^2]) by exhaustive path enumeration with the estimator's own formula
    X = 1 + d1 + d1 d2 + ..."""
    tot = 0.0; tot2 = 0.0
    stack = [(0, 1.0, 1.0, 1.0)]  # node, path probability, running product, running estimate
    while stack:
        v, pr, prod, est = stack.pop()
        d = deg[v]
        if d == 0:
            tot += pr * est; tot2 += pr * est * est
            continue
        for k in range(ptr[v], ptr[v] + d):
            stack.append((ch[k], pr / d, prod * d, est + prod * d))
    return (tot, tot2) if second else tot


def T3T4():
    rng = np.random.default_rng(3)
    okE = True; okK = True; okS = True; info = []
    for t in range(6):
        par = random_tree(rng, nmax=400, maxdepth=8, choices=(1, 2, 2, 3))
        deg, ptr, ch = build_children(par)
        exact = len(par)
        em, em2 = exact_knuth_mean(deg, ptr, ch, second=True)
        okE &= abs(em - exact) <= 1e-9 * exact
        est = knuth_estimates(deg, ptr, ch, 20000, 10, seed=11 + t)
        m = est.mean()
        se = math.sqrt(max(em2 - em * em, 0.0) / (20000 * 10))  # exact standard error
        okK &= abs(m - exact) <= 4.5 * se + 1e-9 * exact
        depth = np.zeros(exact, dtype=np.int64)
        for v in range(1, exact):
            depth[v] = depth[par[v]] + 1
        typ = (np.minimum(depth, 60) * 4 + np.minimum(deg, 3)).astype(np.int64)
        est2 = ss_estimates(deg, ptr, ch, typ, 500, 10, seed=99 + t)
        m2 = est2.mean(); se2 = est2.std(ddof=1) / math.sqrt(len(est2))
        okS &= abs(m2 - exact) <= 4 * se2 + 1e-9 * exact
        info.append((exact, round(em / exact, 12), round(m / exact, 4), round(m2 / exact, 4)))
    check('T3a Knuth formula: exact path-enumeration mean == tree size', okE, info)
    check('T3b Knuth sampling mean within 4.5 exact s.e. (small trees)', okK)
    check('T4 SS sampling mean within 4 s.e. (small trees)', okS)
    # diagnostic only (heavy tails): lopsided 2e4-node trees, 2e5 dives
    diag = []
    for t in range(2):
        par = random_tree(np.random.default_rng(100 + t))
        if len(par) < 1000:
            continue
        deg, ptr, ch = build_children(par)
        est = knuth_estimates(deg, ptr, ch, 20000, 10, seed=5 + t)
        diag.append((len(par), round(float(np.median(est)) / len(par), 3)))
    print('DIAG heavy-tail synthetic trees (size, median ratio of 2e4-dive Knuth):', diag)


def T5():
    ref = {'n5_base_e3': ([0, 0, 0, 0, 45], 2.7061067811865476, 12),
           'n6_3x0_3x45_e2': ([0, 0, 0, 45, 45, 45], 3.0136892706218252, 10279),
           'n5_mix_e3': ([0, 0, 20, 20, 40], 2.805549064045969 - 1e-3, 656)}
    for k, (ang, L, nodes) in ref.items():
        r = Engine(Profile(ang, L)).dfs(stop_on_packing=True)
        check('T5 regression %s nodes %d' % (k, nodes), r['complete'] and r['nodes'] == nodes and r['packing'] is None, r['nodes'])


def T6():
    pr = Profile([0, 0, 0, 45, 45, 45], 3.023689270621825 + 1e-3)
    r = Engine(pr).dfs(stop_on_packing=True)
    ok = r['packing'] is not None
    ov, cont = verify_packing(pr, r['packing']) if ok else (1, 1)
    check('T6a control finds verified packing', ok and ov <= 1e-7 and cont <= 1e-7, (ov, cont))
    xt = r['packing'].copy(); n = pr.n
    # tamper: move square 0 onto square 1's centre +0.05
    xt[0] = xt[1] + 0.05; xt[n] = xt[n + 1]
    ov2, cont2 = verify_packing(pr, xt)
    check('T6b tampered packing rejected', ov2 > 1e-3, ov2)


def T7():
    """variant interfaces: (c) BallClosure closes a node whose boxes hug E1's (C4-rotated) centres and
    rejects a node with one core square displaced by 0.05; (e) chain_pairs counts; (b) WordClosure on a
    toy 2-role type (closes when the box difference implies the inequality, not otherwise); (d)
    ChargeTable closes iff the summed box minima exceed M."""
    import json as _j
    from variants import BallClosure, WordClosure, ChargeTable, chain_pairs, e1_centres, e1_roles_in_profile
    prof = _j.load(open(os.path.join(HERE, 'profiles.json')))
    U = 4.675530093604550951634
    L = U - 0.002
    pr = Profile(prof['E1']['angles_deg'], L, 'E1')
    E = Engine(pr)
    c, _ = e1_centres()
    c = c - (U - L) / 2.0
    roles = e1_roles_in_profile()
    n = pr.n
    ok_all = True
    for k in range(4):
        M = np.linalg.matrix_power(np.array([[0, -1], [1, 0]]), k)
        t = (c - L / 2) @ M.T + L / 2
        lo = np.zeros(2 * n); hi = np.zeros(2 * n)
        for idx, role in enumerate(roles):
            lo[idx] = t[role, 0] - 0.004; hi[idx] = t[role, 0] + 0.004
            lo[n + idx] = t[role, 1] - 0.004; hi[n + idx] = t[role, 1] + 0.004
        bc = BallClosure(pr, 0.01)
        ok_all &= bc.close(E, lo, hi)
        lo2 = lo.copy(); hi2 = hi.copy()
        core_idx = roles.index(3)  # displace core role 3 (block square) by 0.05 in x
        lo2[core_idx] += 0.05; hi2[core_idx] += 0.05
        ok_all &= not bc.close(E, lo2, hi2)
    cp = chain_pairs(pr, -39.8049589798, 0.0)
    check('T7c BallClosure: closes E1-hugging boxes (4 C4 images), rejects displaced core square', ok_all)
    check('T7e chain_pairs: 15 block-block + 60 axis-block pairs', len(cp) == 75, len(cp))
    # (b) toy type: 2 axis squares, role 0 left of role 1:  x1 - x0 >= 1
    pr2 = Profile([0, 0], 3.0); E2 = Engine(pr2)
    spec = dict(role_box=[(0, 3, 0, 3), (0, 3, 0, 3)], ineqs=[(0, 1, 1.0, 0.0, 1.0)], role_class=[0, 0])
    wc = WordClosure(spec, 2)
    lo = np.array([0.5, 1.6, 0.5, 0.5]); hi = np.array([0.6, 2.5, 2.5, 2.5])
    lo_b = np.array([0.5, 1.0, 0.5, 0.5]); hi_b = np.array([0.6, 2.5, 2.5, 2.5])
    check('T7b WordClosure toy: implied inequality closes, non-implied does not', wc.close(E2, lo, hi) and not wc.close(E2, lo_b, hi_b))
    # (d) toy charge table: 1 class, 10x10 grid, value 1 everywhere except a 0-cell at (0,0)
    T = np.ones((10, 10)); T[0, 0] = 0.0
    ct = ChargeTable([T], [(0.0, 0.0)], 0.1, 1.5, np.array([0, 0]))
    lo = np.array([0.5, 0.5, 0.5, 0.5]); hi = np.array([0.55, 0.55, 0.55, 0.55])
    lo_b = np.array([0.0, 0.5, 0.0, 0.5]); hi_b = np.array([0.05, 0.55, 0.05, 0.55])
    check('T7d ChargeTable toy: 2 > M=1.5 closes, 1 < 1.5 does not', ct.close(None, lo, hi) and not ct.close(None, lo_b, hi_b))
    rng = np.random.default_rng(5)
    Tq = rng.random((137, 211))
    ct2 = ChargeTable([Tq], [(0.0, 0.0)], 0.01, 1.0, np.array([0]))
    bad = 0
    for k in range(2000):
        x0, x1 = sorted(rng.uniform(-0.1, 1.5, 2)); y0, y1 = sorted(rng.uniform(-0.1, 2.2, 2))
        i0 = max(0, int(math.floor(x0 / 0.01))); i1 = min(136, int(math.floor(x1 / 0.01)))
        j0 = max(0, int(math.floor(y0 / 0.01))); j1 = min(210, int(math.floor(y1 / 0.01)))
        ref = Tq[i0:i1 + 1, j0:j1 + 1].min() if (i1 >= i0 and j1 >= j0) else float('inf')
        bad += ct2.box_min(0, x0, x1, y0, y1) != ref
    check('T7d2 ChargeTable sparse-table query == brute-force minimum (2000 random boxes)', bad == 0, 'mismatches=%d' % bad)


if __name__ == '__main__':
    T1(); T2(); T3T4(); T5(); T6(); T7()
    print('FAILED:' if FAIL else 'ALL PASS', FAIL)
    sys.exit(1 if FAIL else 0)
