"""EXACT checker for VOID_BUDGET.tex (Team B, struct-void, round 20260922-01).

Replay (any working directory):
    python teams/team-b/runs/20260922-01/struct-void/check_void_budget.py
Expected last line: VERDICT: PASS          (about 15 s, Python 3.12 stdlib only)

Every decision uses fractions.Fraction; floats are printed for the eye only.

 C1  exact algebra of Corollary 5: tan tau = 1/64, tan t0 = 3/4, v0, psi(V,h*), thresholds m_k;
     exact identity |Delta^-| = (sin2t - sin2tau)/(4 cos2tau) on 40 Pythagorean squares.
 C2  Lemma 1 (exact corner triangle): sharpness example (equality |Delta|/2) and a seeded randomized
     exact TEST (axis squares against tilted squares): K cap Delta is the corner rectangle, area <= |Delta|/2,
     and no two admissible axis squares both meet int Delta.  A test, not part of the proof.
 C3  Lemma 2 (robust, tilt <= tau): seeded randomized exact TEST of |K cap Delta^-| <= beta and uniqueness.
 C4  Lemma 3 (mixed wall, MW): seeded randomized exact TEST on random dropped packings: void(T_b) >= MW.
 C5  Theorem 4 on E1V (exact rational packing at V): all terms, total lower bound, margin to V^2-17,
     exact region decomposition (the obstruction table).
 C6  the same for E1R (lp-branch exact rational packing at V).
 C7  negative control of Corollary 5 on E1V and E1R: (k, m) and the exact margins.
"""
from fractions import Fraction as F
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vb_geom import (V, pyth, load_e1v, load_e1r, verts, SC, tan_tilt, interiors_disjoint, admissible,  # noqa
                     area, clip, inter_area, corner_triangles, shrunk, beta_bound, uniqueness_ok,
                     trapezoid, mw_bound, actual_void, check_unit, to_bottom)

TAN_TAU = F(1, 64)
HSTAR = F(6686, 10000)
OK = True


def fail(msg):
    global OK
    OK = False
    print('   FAIL:', msg)


def psi(L, h):
    return L * L * h / (2 * (L + 2 * h))


# ============================================================================ C1
def C1():
    print('C1 exact algebra')
    r = TAN_TAU
    s2u = 2 * r / (1 + r * r)
    c2u = (1 - r * r) / (1 + r * r)
    assert s2u == F(128, 4097) and c2u == F(4095, 4097)
    # t0 with tan t0 = 3/4
    S0, C0 = F(3, 5), F(4, 5)
    s2t0 = 2 * S0 * C0
    assert s2t0 == F(24, 25)
    # uniqueness condition cos t + 4 sin tau < 1 for all t >= t0 (cos t <= 4/5)
    assert 16 * r * r / (1 + r * r) < (1 - C0) ** 2
    # v0 = (sin2t0 - sin2tau)/4 - 1/8  (lower bound of |Delta^-| - beta for t in [t0, pi/4])
    v0 = (s2t0 - s2u) / 4 - F(1, 8)
    ve = (s2t0 - s2u) / 4          # lower bound of |Delta^-| (empty triangle)
    print(f'   v0 = {v0} ~ {float(v0):.6f};  v_empty = {ve} ~ {float(ve):.6f}')
    # identity |Delta^-| = (sin2t - sin2tau)/(4cos2tau) on Pythagorean squares, all four corners
    rnd = random.Random(1)
    n = 0
    for _ in range(40):
        rr = F(rnd.randint(30, 414), 1000)          # tilt ~ 3.4 .. 44.9 deg
        c, s = pyth(rr)
        q = dict(i=0, cx=F(rnd.randint(0, 100), 7), cy=F(rnd.randint(0, 100), 11), c=c, s=s)
        if tan_tilt(q) <= r:
            continue
        S, C = SC(q)
        formula = (2 * S * C - s2u) / (4 * c2u)
        for name, (O, A, B) in corner_triangles(q).items():
            T = shrunk(O, A, B, r)
            assert area(T) == formula, (rr, name)
            # Delta^- inside Delta
            assert inter_area(T, [O, A, B]) == area(T)
            n += 1
    print(f'   |Delta^-| formula verified exactly on {n} triangles')
    # psi and thresholds
    ps = psi(V, HSTAR)
    budget = V * V - 17
    print(f'   V^2-17 = {float(budget):.6f}, psi(V,h*) = {float(ps):.6f}, 4psi-budget = {float(4 * ps - budget):.3e}')
    assert 4 * ps > budget
    thr = {}
    for k in range(5):
        need = budget - k * ps
        if need < 0:
            thr[k] = 0
        else:
            m = need // v0 + 1                         # smallest integer m with m v0 > need
            assert m * v0 > need and (m - 1) * v0 <= need
            thr[k] = int(m)
    print('   Corollary 5 thresholds (all-apex walls k -> clean triangles m needed):', thr)
    # monotonicity of L^2 - k psi(L,h) in L (derivative >= 2L - k h/2 > 0): exact spot check of the
    # inequality (L^2+4hL) <= (L+2h)^2 used in the tex, on a grid
    for Ln in range(40, 48):
        L = F(Ln, 10)
        for k in range(5):
            dpsi = HSTAR * (L * L + 4 * HSTAR * L) / (2 * (L + 2 * HSTAR) ** 2)
            assert 2 * L - k * dpsi > 0
    return dict(v0=v0, ve=ve, thr=thr, psi=ps)


# ============================================================================ C2
def C2(trials=600, seed=20260923):
    print('C2 Lemma 1 (exact corner triangle): sharpness + randomized exact test')
    rnd = random.Random(seed)
    # sharpness: axis square with its far corner at the hypotenuse midpoint
    c, s = pyth(F(1, 3))                    # 3-4-5 rotation: tilt arctan(3/4)
    q = dict(i=0, cx=F(0), cy=F(0), c=c, s=s)
    P = verts(q)
    for name, (O, A, B) in corner_triangles(q).items():
        M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        dx = -1 if O[0] < M[0] else 1       # K extends from M towards O's side
        dy = -1 if O[1] < M[1] else 1
        K = [M, (M[0] + dx, M[1]), (M[0] + dx, M[1] + dy), (M[0], M[1] + dy)]
        assert interiors_disjoint(K, P)
        D = [O, A, B]
        assert inter_area(K, D) * 2 == area(D), name
    print('   sharpness: area(K cap Delta) = |Delta|/2 exactly for the midpoint corner (4 corners)')
    worst = F(0)
    met = 0
    pairs = 0
    for _ in range(trials):
        rr = F(rnd.randint(20, 414), 1000)
        c, s = pyth(rr)
        if rnd.random() < 0.5:
            c, s = -s, c                    # other orientation class
        q = dict(i=0, cx=F(0), cy=F(0), c=c, s=s)
        P = verts(q)
        name, (O, A, B) = rnd.choice(sorted(corner_triangles(q).items()))
        D = [O, A, B]
        sx = 1 if A[0] > O[0] or B[0] > O[0] else -1    # direction from O into the triangle
        sy = 1 if A[1] > O[1] or B[1] > O[1] else -1
        a = max(abs(A[0] - O[0]), abs(B[0] - O[0]))
        b = max(abs(A[1] - O[1]), abs(B[1] - O[1]))
        Ks = []
        for _k in range(10):
            if _k % 2 == 0:   # far-corner sampling (many hits)
                X = O[0] + sx * F(rnd.randint(-300, 1300), 1000) * a
                Y = O[1] + sy * F(rnd.randint(-300, 1300), 1000) * b
                cx, cy = X - sx * F(1, 2), Y - sy * F(1, 2)
            else:             # unbiased centre sampling around the triangle
                cx = O[0] + sx * F(rnd.randint(-1500, 2500), 1000)
                cy = O[1] + sy * F(rnd.randint(-1500, 2500), 1000)
            K = [(cx - F(1, 2), cy - F(1, 2)), (cx + F(1, 2), cy - F(1, 2)), (cx + F(1, 2), cy + F(1, 2)),
                 (cx - F(1, 2), cy + F(1, 2))]
            if not interiors_disjoint(K, P):
                continue
            ar = inter_area(K, D)
            if ar > 0:
                met += 1
                X, Y = cx + sx * F(1, 2), cy + sy * F(1, 2)     # the vertex of K in direction (sx, sy)
                lx, ly = sx * (X - O[0]), sy * (Y - O[1])
                if not (lx >= 0 and ly >= 0 and lx / a + ly / b <= 1):
                    fail('corner not in Delta')
                if ar != lx * ly:
                    fail('K cap Delta is not the corner rectangle')
                if 2 * ar > area(D):
                    fail('coverage exceeds half')
                worst = max(worst, ar / area(D))
                Ks.append(K)
        for i in range(len(Ks)):
            for j in range(i + 1, len(Ks)):
                pairs += 1
                if interiors_disjoint(Ks[i], Ks[j]):
                    fail('two disjoint axis squares both meet int Delta')
    print(f'   {met} admissible axis squares met int Delta; worst ratio {float(worst):.4f} (<= 1/2); '
          f'{pairs} such pairs all overlapped (uniqueness)')


# ============================================================================ C3
def rand_near_axis(rnd):
    num = rnd.randint(-100, 100)
    rr = F(num, 13000)                      # |r| <= 1/130 -> tan(tilt) = 2|r|/(1-r^2) < 1/64
    c, s = pyth(rr)
    k = rnd.randint(0, 3)
    for _ in range(k):
        c, s = -s, c
    return c, s


def C3(trials=500, seed=7):
    print('C3 Lemma 2 (robust corner triangle, tilt <= tau): randomized exact test')
    rnd = random.Random(seed)
    worst = F(0)
    met = 0
    pairs = 0
    for _ in range(trials):
        rr = F(rnd.randint(170, 414), 1000)          # owner tilt ~ 19.3 .. 44.9 deg
        c, s = pyth(rr)
        q = dict(i=0, cx=F(0), cy=F(0), c=c, s=s)
        if not uniqueness_ok(q, TAN_TAU):
            continue
        P = verts(q)
        name, (O, A, B) = rnd.choice(sorted(corner_triangles(q).items()))
        Dm = shrunk(O, A, B, TAN_TAU)
        beta = beta_bound(q, TAN_TAU)
        sx = 1 if A[0] > O[0] or B[0] > O[0] else -1
        sy = 1 if A[1] > O[1] or B[1] > O[1] else -1
        a = max(abs(A[0] - O[0]), abs(B[0] - O[0]))
        b = max(abs(A[1] - O[1]), abs(B[1] - O[1]))
        Ks = []
        for _k in range(10):
            kc, ks = rand_near_axis(rnd)
            assert tan_tilt(dict(c=kc, s=ks)) <= TAN_TAU
            if _k % 2 == 0:
                X = O[0] + sx * F(rnd.randint(-300, 1300), 1000) * a
                Y = O[1] + sy * F(rnd.randint(-300, 1300), 1000) * b
                cx, cy = X - sx * F(1, 2), Y - sy * F(1, 2)
            else:
                cx = O[0] + sx * F(rnd.randint(-1500, 2500), 1000)
                cy = O[1] + sy * F(rnd.randint(-1500, 2500), 1000)
            K = verts(dict(i=1, cx=cx, cy=cy, c=kc, s=ks))
            if not interiors_disjoint(K, P):
                continue
            ar = inter_area(K, Dm)
            if ar > 0:
                met += 1
                if ar > beta:
                    fail('robust coverage exceeds beta')
                worst = max(worst, ar / beta)
                Ks.append(K)
        for i in range(len(Ks)):
            for j in range(i + 1, len(Ks)):
                pairs += 1
                if interiors_disjoint(Ks[i], Ks[j]):
                    fail('two disjoint near-axis squares both meet int Delta^-')
    print(f'   {met} admissible near-axis squares met int Delta^-; worst coverage/beta {float(worst):.4f} (<= 1); '
          f'{pairs} pairs overlapped (uniqueness)')


# ============================================================================ C4
def C4(trials=25, seed=11):
    print('C4 Lemma 3 (mixed wall MW): randomized exact test on dropped random packings')
    rnd = random.Random(seed)
    L = F(4)
    worst = None
    nsq = 0
    for tr in range(trials):
        h = rnd.choice([F(3, 5), F(2, 3), F(7, 10)])
        placed = []
        for _k in range(40):
            mode = rnd.random()
            if mode < 0.35:
                c, s = F(1), F(0)
            elif mode < 0.55:
                c, s = rand_near_axis(rnd)
            else:
                c, s = pyth(F(rnd.randint(-414, 414), 1000))
            q = dict(i=len(placed), cx=F(0), cy=F(0), c=c, s=s)
            S, C = SC(q)
            w = (S + C) / 2
            cx = w + F(rnd.randint(0, 1000), 1000) * (L - 2 * w)
            hi = w + F(3, 2)
            lo = w

            def ok(y):
                qq = dict(q, cx=cx, cy=y)
                P = verts(qq)
                if any(p[0] < 0 or p[0] > L or p[1] < 0 or p[1] > L for p in P):
                    return False
                return all(interiors_disjoint(P, verts(o)) for o in placed)
            if not ok(hi):
                continue
            if ok(lo):
                y = lo
            else:
                a_, b_ = lo, hi
                for _ in range(14):
                    m = (a_ + b_) / 2
                    if ok(m):
                        b_ = m
                    else:
                        a_ = m
                y = b_
            placed.append(dict(q, cx=cx, cy=y))
        nsq += len(placed)
        assert admissible(placed, L)
        lb, det = mw_bound(placed, 'bottom', L, h)
        act = actual_void(placed, trapezoid('bottom', L, h))
        if lb > act:
            fail(f'MW exceeds actual void (trial {tr})')
        slack = act - lb
        worst = slack if worst is None else min(worst, slack)
    print(f'   {trials} random packings ({nsq} squares); min(actual - MW) = {float(worst):.5f} >= 0')


# ============================================================================ C5/C6
WALLS = ('bottom', 'top', 'left', 'right')


def budget_report(sq, tag, hw, t0_tan=None):
    """Theorem 4 terms on an exact packing sq at L = V with per-wall heights hw."""
    L = V
    print(f'{tag}: Theorem 4 lower bound, heights {dict((w, str(h)) for w, h in hw.items())}')
    assert admissible(sq, L), 'packing not admissible'
    budget = L * L - 17
    Ts = {w: trapezoid(w, L, hw[w]) for w in WALLS}
    frame_lb = F(0)
    frame_act = F(0)
    for w in WALLS:
        lb, det = mw_bound(sq, w, L, hw[w])
        act = actual_void(sq, Ts[w])
        frame_lb += lb
        frame_act += act
        print(f'   wall {w:6s}: MW = {float(lb):.5f}  actual void(T_w) = {float(act):.5f}  '
              f'(g={float(det["g"]):.4f}, sum d={float(det["dsum"]):.4f}, shift err={float(det["err"]):.2e})')
        if lb > act:
            fail('MW above actual')
    tilted = [q for q in sq if tan_tilt(q) > TAN_TAU]
    near = [q for q in sq if tan_tilt(q) <= TAN_TAU]
    tris = []
    for q in tilted:
        assert uniqueness_ok(q, TAN_TAU)
        beta = beta_bound(q, TAN_TAU)
        for name, (O, A, B) in sorted(corner_triangles(q).items()):
            Dm = shrunk(O, A, B, TAN_TAU)
            intr_near = []
            intr_tilt = []
            for o in sq:
                if o is q:
                    continue
                a = inter_area(verts(o), Dm)
                if a > 0:
                    (intr_near if tan_tilt(o) <= TAN_TAU else intr_tilt).append((o['i'], a))
            inT = sum(inter_area(Dm, Ts[w]) for w in WALLS)
            outside = area(Dm) - inT
            act_void = area(Dm) - sum(a for _, a in intr_near + intr_tilt)
            act_void_out = outside - sum(inter_area(verts(o), Dm) - sum(inter_area(clip(verts(o), Dm), Ts[w]) for w in WALLS)
                                          for o in sq if o is not q and inter_area(verts(o), Dm) > 0)
            if len(intr_near) > 1:
                fail('two near-axis squares meet one Delta^- (contradicts Lemma 2)')
            for _, a in intr_near:
                if a > beta:
                    fail('near-axis coverage above beta')
            tris.append(dict(owner=q['i'], name=name, T=Dm, beta=beta, area=area(Dm), outside=outside,
                             near=intr_near, tilt=intr_tilt, clean=not intr_tilt, act=act_void,
                             act_out=act_void_out, t_tan=tan_tilt(q)))
    clean = [t for t in tris if t['clean']]
    # pairwise overlaps among all 28 triangles
    over_all = F(0)
    over_clean = F(0)
    for a in range(len(tris)):
        for b in range(a + 1, len(tris)):
            o = inter_area(tris[a]['T'], tris[b]['T'])
            if o > 0:
                over_all += o
                if tris[a]['clean'] and tris[b]['clean']:
                    over_clean += o
    # forced triangle term: sum over clean triangles of max(0, |Delta^- minus T| - min(beta, .))
    tri_lb = F(0)
    tri_act = F(0)
    for t in clean:
        term = t['outside'] - min(t['beta'], t['outside'])
        tri_lb += term
        tri_act += t['act_out']
    tri_lb -= over_clean   # Bonferroni correction (|U minus T| >= sum - pairwise overlaps)
    total_lb = frame_lb + tri_lb
    print(f'   triangles Delta^- (tan tau = 1/64): {len(tris)} total, {len(clean)} clean; '
          f'pairwise overlap: all {float(over_all):.2e}, clean {float(over_clean):.2e}')
    for t in clean:
        print(f'     clean sq{t["owner"]:2d} {t["name"]}: |D^-|={float(t["area"]):.4f} outside T={float(t["outside"]):.4f} '
              f'beta={float(t["beta"]):.4f} forced={float(t["outside"] - min(t["beta"], t["outside"])):.4f} '
              f'actual void outside T={float(t["act_out"]):.4f} near-axis intruders={[i for i, _ in t["near"]]}')
    print(f'   frame: MW sum {float(frame_lb):.5f} vs actual {float(frame_act):.5f}')
    print(f'   clean triangles outside T: forced {float(tri_lb):.5f} vs actual {float(tri_act):.5f}')
    print(f'   TOTAL certified lower bound {float(total_lb):.5f} <= void {float(budget):.5f}; '
          f'ratio {float(total_lb / budget):.4f}; unexplained {float(budget - total_lb):.5f}')
    if total_lb > budget:
        fail('Theorem 4 lower bound exceeds the actual void (theorem would be false)')
    # exact decomposition of the actual void (obstruction table), inclusion-exclusion over the 28 triangles
    def voidout(poly):
        if area(poly) == 0:
            return F(0)
        inT = sum(inter_area(poly, Ts[w]) for w in WALLS)
        cov = F(0)
        for o in sq:
            op = clip(verts(o), poly)
            if area(op) > 0:
                cov += area(op) - sum(inter_area(op, Ts[w]) for w in WALLS)
        return area(poly) - inT - cov
    polys = [t['T'] for t in tris]
    single = [voidout(P) for P in polys]
    depth = [0]

    def ie(poly, start, k):
        """sum over supersets extending the current chain (full inclusion-exclusion, positive-area DFS)."""
        tot = F(0)
        for c in range(start, len(polys)):
            Pc = clip(poly, polys[c])
            if area(Pc) > 0:
                depth[0] = max(depth[0], k + 1)
                tot += (-1) ** k * voidout(Pc) + ie(Pc, c + 1, k + 1)
        return tot
    union_void = F(0)
    for a in range(len(polys)):
        union_void += single[a] + ie(polys[a], a + 1, 1)
    print(f'   inclusion-exclusion over the 28 triangles: maximal overlap depth {depth[0]}')
    clean_void = sum((v for v, t in zip(single, tris) if t['clean']), F(0))
    rest = budget - frame_act - union_void
    print(f'   exact decomposition of the actual void {float(budget):.5f}: frame trapezoids {float(frame_act):.5f}'
          f' + clean Delta^- outside T {float(clean_void):.5f} + other Delta^- outside T (incl.-excl.) '
          f'{float(union_void - clean_void):.5f} + elsewhere {float(rest):.5f}')
    print(f'   unexplained by Theorem 4 ({float(budget - total_lb):.5f}) = frame shift/deficit loss '
          f'{float(frame_act - frame_lb):.5f} + clean-triangle void above the forced part {float(clean_void - tri_lb):.5f}'
          f' + other triangles {float(union_void - clean_void):.5f} + elsewhere {float(rest):.5f}')
    for t, v in zip(tris, single):
        if not t['clean'] and v > F(1, 1000):
            print(f'     non-clean sq{t["owner"]:2d} {t["name"]}: void outside T {float(v):.4f}; '
                  f'tilted intruders {[(i, round(float(a), 4)) for i, a in t["tilt"]]}, near-axis {[i for i, _ in t["near"]]}')
    return dict(total_lb=total_lb, frame_lb=frame_lb, frame_act=frame_act, tri_lb=tri_lb, tri_act=tri_act,
                tris=tris, clean=clean, budget=budget)


# ============================================================================ C7
def all_apex_walls(sq, L, h):
    """walls at which every square meeting the open strip of width h has sin(tilt) >= h."""
    out = []
    for w in WALLS:
        good = True
        for q in sq:
            P = verts(q)
            b = min(to_bottom(p, w, L)[1] for p in P)
            if b < h and SC(q)[0] < h:
                good = False
                break
        if good:
            out.append(w)
    return out


def C7(rep, sq, tag, c1):
    print(f'C7 negative control of Corollary 5 on {tag}')
    L = V
    k = len(all_apex_walls(sq, L, HSTAR))
    # qualifying clean triangles: owner tan tilt >= 3/4, clean; with k = 0, T = empty in the corollary
    qual = [t for t in rep['clean'] if t['t_tan'] >= F(3, 4)]
    empty = [t for t in qual if not t['near']]
    m = len(qual)
    val = (m - len(empty)) * c1['v0'] + len(empty) * c1['ve']
    need = rep['budget'] - k * c1['psi']
    print(f'   all-apex walls at h* = {k}; qualifying clean triangles m = {m} ({len(empty)} empty); '
          f'corollary sum {float(val):.4f} vs required > {float(need):.4f}; threshold m_k = {c1["thr"][k]}')
    if val > need:
        fail('negative control lies in the excluded domain')
    print(f'   margin: needs {c1["thr"][k] - m} more clean triangles (value short by {float(need - val):.4f}); '
          f'needs {3 - k} more all-apex walls for the k=3 branch')


def main():
    c1 = C1()
    C2()
    C3()
    C4()
    # heights: chosen per wall (discovery scan, floats) -- any choice gives a valid bound
    hw = {'bottom': F(7, 10), 'top': F(6686, 10000), 'left': F(3, 4), 'right': F(6686, 10000)}
    e1v = load_e1v()
    print('C5')
    rep5 = budget_report(e1v, 'E1V', hw)
    e1r = load_e1r()
    print('C6')
    rep6 = budget_report(e1r, 'E1R', hw)
    C7(rep5, e1v, 'E1V', c1)
    C7(rep6, e1r, 'E1R', c1)
    print('VERDICT:', 'PASS' if OK else 'FAIL')


if __name__ == '__main__':
    main()
