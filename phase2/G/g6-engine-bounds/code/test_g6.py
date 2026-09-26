"""
G6 unit tests (exit code 0 iff all pass).
T1  _rect_half_minmax vs dense brute force (random rectangles / half-planes).
T2  support cone logic on hand-made boxes (corner square supported; floating square closed; floor-only closed;
    right wall + ceiling closed; left wall + floor supported; K* virtual normals).
T3  chain kernel on a hand-made disjunctive instance (3 axis squares, diagonal chain) closes, and a relaxed
    version does not.
T4  (h) table lower bound: for random boxes, the table query <= S8's exact min_charge over the box.
T5  Engine6 (no tests) == S2.1 Engine on 3 stored trees (parents and outcomes identical).
"""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine6 import *            # noqa
import engine6 as E6

FAIL = []


def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + str(info) if info else ''), flush=True)
    if not cond:
        FAIL.append(name)


def t1():
    rng = np.random.default_rng(1)
    worst = 0.0
    bad = 0
    for t in range(300):
        xl, yl = rng.uniform(-2, 1, 2)
        xu, yu = xl + rng.uniform(0.01, 2), yl + rng.uniform(0.01, 2)
        th = rng.uniform(0, 2 * np.pi)
        nx, ny = np.cos(th), np.sin(th)
        h = rng.uniform(-1.5, 1.5)
        ps = rng.uniform(0, 2 * np.pi)
        c, s = np.cos(ps), np.sin(ps)
        mn, mx, ok = E6._rect_half_minmax(c, s, xl, xu, yl, yu, nx, ny, h)
        X, Y = np.meshgrid(np.linspace(xl, xu, 401), np.linspace(yl, yu, 401))
        sel = nx * X + ny * Y >= h
        if not sel.any():
            if ok and (mx - mn) > 1e-3:
                bad += 1
            continue
        v = c * X[sel] + s * Y[sel]
        if not ok:
            bad += 1
            continue
        # brute force on a grid can only be >= true min and <= true max
        if v.min() < mn - 1e-9 or v.max() > mx + 1e-9:
            bad += 1
        worst = max(worst, v.min() - mn, mx - v.max())
    check('T1 rect/half-plane min-max (300 random, grid never beats the exact value)', bad == 0, 'bad=%d grid gap %.2e' % (bad, worst))


def mkprof(angles, L):
    return Profile(angles, L)


def t2():
    # two axis squares, L = 3
    pr = mkprof([0, 0], 3.0)
    eng = Engine6(pr, sym=False)
    sc = SupportClosure(pr, eng)
    n = 2
    def box(c0, c1, w=0.0):
        lo = np.array([c0[0] - w, c1[0] - w, c0[1] - w, c1[1] - w])
        hi = np.array([c0[0] + w, c1[0] + w, c0[1] + w, c1[1] + w])
        return lo, hi
    eng.reset()
    lo, hi = box((0.5, 0.5), (1.5, 0.5))      # 0 in corner, 1 on floor touching 0 from the right
    check('T2a corner + floor-neighbour supported', not sc.test(eng, lo, hi))
    lo, hi = box((1.6, 1.6), (0.5, 0.5))      # 0 floating in the middle (no corner contact with 1)
    check('T2b floating square closed', sc.test(eng, lo, hi))
    lo, hi = box((1.5, 1.5), (0.5, 0.5))      # corner-corner contact: both normals count (weaker condition)
    check('T2b2 corner-corner contact counts as support (weaker form)', not sc.test(eng, lo, hi))
    lo, hi = box((1.2, 0.5), (2.5, 2.5))      # 0 on the floor only (no left support)
    check('T2c floor only closed', sc.test(eng, lo, hi))
    lo, hi = box((2.5, 2.5), (0.5, 0.5))      # 0 in the top-right corner
    check('T2d right wall + ceiling closed', sc.test(eng, lo, hi))
    lo, hi = box((0.5, 1.5), (0.5, 0.5))      # 0 on top of 1 at the left wall
    check('T2e left wall + resting on square supported', not sc.test(eng, lo, hi))
    lo, hi = box((1.8, 0.5), (0.5, 0.5), w=0.05)    # 1 in the corner (supported), 0 on the floor, gap to 1
    check('T2f floor-only with a box that reaches no support closed', sc.test(eng, lo, hi))
    lo, hi = box((0.56, 1.5), (0.5, 0.5), w=0.07)   # 0 box reaches the left wall and floor; 1 touches 0
    check('T2g box reaching the left wall supported', not sc.test(eng, lo, hi))
    # tilted square on the floor at 45 deg: only a vertex touches the floor -> needs a left support
    pr2 = mkprof([45, 0], 3.0)
    eng2 = Engine6(pr2, sym=False)
    sc2 = SupportClosure(pr2, eng2)
    eng2.reset()
    r = pr2.r[0]
    lo = np.array([1.5, 2.5, r, 2.5]); hi = lo.copy()
    check('T2h 45-deg square on the floor, nothing on the left: closed', sc2.test(eng2, lo, hi))


def t3():
    # three axis squares; boxes force 1 up-right of 0 and 2 up-right of 1 (disjunction right/up), L small
    L = 1.95
    pr = mkprof([0, 0, 0], L)
    eng = Engine6(pr, sym=False)
    eng.reset()
    ch = ChainClosure(pr, 'faces+diag')
    lo = np.array([0.5, 0.5, 0.5, 0.5, 0.5, 0.5]); hi = np.array([0.6, L - 0.5, L - 0.5, 0.6, L - 0.5, L - 0.5])
    # squares 1,2 must avoid square 0 (at the corner) and each other; pair faces undecided
    closed = ch.test(eng, lo, hi)
    # sanity: is there really no packing?  3 unit squares in [0,1.95]^2 is impossible (s(3)=2), so any closure is
    # correct; the test is whether the diagonal chain sees it
    check('T3a disjunctive diagonal chain closes 3 squares in L=1.95 (s3=2)', closed, ch.hist.tolist())
    L2 = 2.05
    pr2 = mkprof([0, 0, 0], L2)
    eng2 = Engine6(pr2, sym=False)
    eng2.reset()
    ch2 = ChainClosure(pr2, 'faces+diag')
    lo2 = np.array([0.5] * 6); hi2 = np.array([L2 - 0.5] * 6)
    check('T3b no closure at L=2.05 (3 squares fit)', not ch2.test(eng2, lo2, hi2))


def t4():
    try:
        from charge6 import ChargeClosure6, bundle, t_up, LK
        from charge_engine import min_charge
    except Exception as ex:
        check('T4 charge import', False, ex)
        return
    import json
    from fractions import Fraction as Fr
    # use a validation profile whose tables exist (n6_3x0_3x45_e2): L from the stored result
    r0 = json.load(open(os.path.join(os.path.dirname(HERE), 'base', 'results', 'n6_3x0_3x45_e2.json')))
    pr = Profile(r0['angles'], r0['L'])
    try:
        cc = ChargeClosure6(pr, k=64)
    except Exception as ex:
        check('T4 tables available', False, ex)
        return
    b = bundle()
    rng = np.random.default_rng(5)
    bad = 0
    tests = 0
    s = float(LK) / pr.L
    for t in range(12):
        i = int(rng.integers(pr.n))
        a = abs(fold90(pr.angles_deg[i]))
        r = pr.r[i]
        cx, cy = rng.uniform(r, pr.L - r, 2)
        w = rng.uniform(0.02, 0.4)
        lo = np.concatenate([pr.r, pr.r]); hi = np.concatenate([pr.L - pr.r, pr.L - pr.r])
        lo[i] = max(r, cx - w); hi[i] = min(pr.L - r, cx + w); lo[pr.n + i] = max(r, cy - w); hi[pr.n + i] = min(pr.L - r, cy + w)
        # table value for square i alone
        t_i = E6_box = None
        from charge6 import _box_min_bf
        k = cc.sqtab[i]
        x0, x1 = s * lo[i], s * hi[i]
        if cc.sqrefl[i]:
            x0, x1 = cc.LKf - x1, cc.LKf - x0
        tv = _box_min_bf(cc.tabs[k], cc.g0s[k], cc.cells[k], x0, x1, s * lo[pr.n + i], s * hi[pr.n + i])
        box = (Fr(x0), Fr(x1), Fr(s * lo[pr.n + i]), Fr(s * hi[pr.n + i]))
        ex = min_charge(b, t_up(pr.L), angle_range_deg=(a, a), box=box)['Gamma']
        tests += 1
        if ex is not None and tv > ex:
            bad += 1
    check('T4 table query <= exact S8 box minimum (12 random boxes)', bad == 0 and tests == 12, 'bad=%d' % bad)


def t5():
    from instrument import case_params
    for case in ['n5_mix_e3', 'n6_3x0_3x45_e2_v', 'n7_6x0_1x45_e3']:
        ang, L, ekw = case_params(case)
        pr = Profile(ang, L)
        eng = Engine6(pr, **ekw)
        r = eng.dfs(stop_on_packing=True, store=True)
        z = np.load(os.path.join(os.path.dirname(HERE), 'base', 'trees', case + '.npz'))
        same = np.array_equal(r['parents'], z['parents']) and np.array_equal(r['outs'], z['outs'])
        check('T5 Engine6 == stored S2.1 tree %s (%d nodes)' % (case, r['nodes']), same)


if __name__ == '__main__':
    which = sys.argv[1:] or ['t1', 't2', 't3', 't4', 't5']
    for w in which:
        globals()[w]()
    print('FAILED:', FAIL if FAIL else 'none', flush=True)
    sys.exit(1 if FAIL else 0)
