#!/usr/bin/env python3
"""Resolver check for objection O1 on TEAM-A-R02-C14-FOOT (FOURTEEN.tex thm:demand (ii)).

Exact arithmetic only (fractions.Fraction).  Standard library only.
Replay (from the worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
    teams/team-a/runs/20260923-01/resolve/xaudit-fourteen-core-f0/check_demand_ii.py
Expected last line:  DEMAND_II RESOLUTION CHECKS: ALL PASS

Parts
  A  the auditor's demand-level counter-configuration, made exact;
  B  a realisation of the same pattern by three actual unit squares (rational
     rotations), with the chord intervals A_i certified exactly;
  C  a complete enumeration of the combinatorial core of (ii) over all weak
     orders of the phase endpoints (this is a proof of the repaired
     combinatorial step, not a sample);
  D  a random exact sanity sample (discovery only, not a proof).
Nothing here imports the producer's or the auditor's code.
"""
from fractions import Fraction as F
from itertools import product
import json
import os
import random

V = F(11689, 2500)
s = F(3937, 4000)
d = V - 4 * s            # 3693/5000
g = V - 4                # gamma = 1689/2500
h = s - d                # 4913/20000
D = s + d                # 34457/20000
assert d == F(3693, 5000) and g == F(1689, 2500)
assert h == F(4913, 20000) and D == F(34457, 20000)

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
    return bool(cond)


def f_of_w(w):
    return w - g * (w * w - 1)


def f_in_range(f):
    """f is a value of f(w) for some w in [1, sqrt2] iff sqrt2-gamma <= f <= 1
    (f is continuous and decreasing on [1, sqrt2], Lemma lem:f)."""
    return f <= 1 and f + g > 0 and (f + g) ** 2 >= 2


def band_of(x):
    """Return ('C',k) if x in open band C_k=(ks+d,(k+1)s), ('G',k) if x in gap
    G_k=[ks,ks+d] (k=0..4)."""
    for k in range(5):
        if k * s <= x <= k * s + d:
            return ('G', k)
    for k in range(4):
        if k * s + d < x < (k + 1) * s:
            return ('C', k)
    raise ValueError(x)


def footprint_type(lo, hi):
    """Classify the open interval A=(lo,hi) (hi-lo>d) by the bands it meets.
    Returns (type, bands, phase-set description)."""
    met = [k for k in range(4) if max(lo, k * s + d) < min(hi, (k + 1) * s)]
    if len(met) == 1:
        k = met[0]
        if lo <= k * s + d and hi >= (k + 1) * s:
            return ('W', k, ('I',))
        if lo <= k * s + d:              # left end in G_k, right end in C_k
            return ('L', k, ('beta', hi - k * s))
        return ('R', k, ('alpha', lo - k * s))   # left end in C_k
    if len(met) == 2 and met[1] == met[0] + 1:
        k = met[0]
        return ('S', k, ('alpha', lo - k * s, 'beta', hi - (k + 1) * s))
    raise ValueError('footprint meets non-consecutive bands')


def phase_interval(ftype):
    t = ftype[2]
    if t[0] == 'I':
        return (d, s)
    if t[0] == 'beta':
        return (d, t[1])
    if t[0] == 'alpha' and len(t) == 2:
        return (t[1], s)
    raise ValueError


def max_labels_per_phase(demands):
    """demands: list of (label, lo, hi) open phase intervals in I=(d,s).
    Return the maximum number of distinct labels demanded on an elementary open
    sub-interval (exact sweep; every nonempty open elementary interval contains
    generic phases, so this is the count at generic phases)."""
    pts = sorted(set([d, s] + [lo for _, lo, _ in demands] + [hi for _, _, hi in demands]))
    pts = [p for p in pts if d <= p <= s]
    best = 0
    detail = []
    for a, b in zip(pts, pts[1:]):
        if a == b:
            continue
        m = (a + b) / 2
        labs = sorted(set(lab for lab, lo, hi in demands if lo < m < hi))
        detail.append((a, b, labs))
        best = max(best, len(labs))
    return best, detail


# ---------------------------------------------------------------- Part A
def part_A():
    out = {}
    b1, b2 = d + F(1, 20), d + F(1, 5)      # L on band 1, L on band 3
    aR = s - F(3, 20)                        # R on band 2
    fL1, fL2, fR = d + F(1, 20), d + F(1, 5), d + F(3, 20)   # minimal f compatible
    for nm, f in (('fL1', fL1), ('fL2', fL2), ('fR', fR)):
        check(f_in_range(f), 'A: %s not a value of f on [1,sqrt2]' % nm)
    # phase measure >= f - d (equality here), and the phase intervals are proper
    check(b1 - d >= fL1 - d and b2 - d >= fL2 - d and s - aR >= fR - d, 'A: measures')
    check(d < b1 < s and d < b2 < s and d < aR < s, 'A: phase endpoints in I')
    # an interval realisation of the three footprints A_i (open intervals)
    A_L1 = (s + b1 - fL1, s + b1)            # left end = s  (in G_1)
    A_L2 = (3 * s + b2 - fL2, 3 * s + b2)    # left end = 3s (in G_3)
    A_R = (2 * s + aR, 2 * s + aR + fR)      # right end = 3s + d (in G_3)
    ty = [footprint_type(*A_L1), footprint_type(*A_L2), footprint_type(*A_R)]
    check([t[0] for t in ty] == ['L', 'L', 'R'], 'A: types %s' % ty)
    check([t[1] for t in ty] == [1, 3, 2], 'A: bands')
    check(phase_interval(ty[0]) == (d, b1) and phase_interval(ty[1]) == (d, b2)
          and phase_interval(ty[2]) == (aR, s), 'A: phase sets')
    # wall lemma consequences (sup A >= 1, inf A <= V-1) hold
    check(all(hi >= 1 and lo <= V - 1 for lo, hi in (A_L1, A_L2, A_R)), 'A: walls')
    dem = [(1, d, b1), (3, d, b2), (2, aR, s)]
    mx, det = max_labels_per_phase(dem)
    check(mx == 2, 'A: at most two labels per phase (got %d)' % mx)
    # a monotone K realising the demands: {1,3} on (d,b1], {2,3} after
    def K(a):
        return (1, 3) if a <= b1 else (2, 3)
    ok = True
    for lo, hi, labs in det:
        m = (lo + hi) / 2
        ok &= set(labs) <= set(K(m))
    check(ok, 'A: demanded labels lie in K(a)')
    # kappa1, kappa2 nondecreasing: K is piecewise constant with one switch at b1
    k_before, k_after = K(b1), K(b1 + F(1, 10**6))
    check(k_before[0] <= k_after[0] and k_before[1] <= k_after[1],
          'A: K monotone (kappa1 1->2, kappa2 3)')
    # the written step fails; the repaired step holds
    written_disjoint_both = aR >= max(b1, b2)
    check(not written_disjoint_both, 'A: R should overlap the larger L phase set')
    check(fR + max(fL1, fL2) > D, 'A: f_R + max f_L > D expected')
    bstar = min(b1, b2)
    fstar = fL1 if b1 <= b2 else fL2
    check(aR >= bstar, 'A: repaired disjointness alpha_R >= beta_*')
    check(fR + fstar <= D, 'A: repaired inequality f_R + f_L* <= D')
    check(sum(min(h, f - d) for f in (fL1, fL2, fR)) <= 2 * h, 'A: (i) consistent')
    out['phases'] = {'L1_band1': [str(d), str(b1)], 'L2_band3': [str(d), str(b2)],
                     'R_band2': [str(aR), str(s)]}
    out['sweep'] = [[str(a), str(b), labs] for a, b, labs in det]
    out['fR_plus_maxfL_minus_D'] = str(fR + max(fL1, fL2) - D)
    out['fR_plus_fLstar_minus_D'] = str(fR + fstar - D)
    return out


# ---------------------------------------------------------------- Part B
def rot_square(cx, cy, u):
    """Unit square centred at (cx,cy), rotated by t with tan(t/2)=u (rational
    cos, sin).  Returns (vertices, cos, sin, w)."""
    c = (1 - u * u) / (1 + u * u)
    sn = 2 * u / (1 + u * u)
    half = F(1, 2)
    vs = []
    for ex, ey in ((half, half), (-half, half), (-half, -half), (half, -half)):
        vs.append((cx + c * ex - sn * ey, cy + sn * ex + c * ey))
    return vs, c, sn, c + sn


def vchord(vs, x0):
    """Length of the vertical chord of the convex polygon vs on the line x=x0."""
    ys = []
    n = len(vs)
    for i in range(n):
        (x1, y1), (x2, y2) = vs[i], vs[(i + 1) % n]
        if x1 == x2:
            if x1 == x0:
                ys += [y1, y2]
            continue
        lo, hi = min(x1, x2), max(x1, x2)
        if lo <= x0 <= hi:
            ys.append(y1 + (y2 - y1) * (x0 - x1) / (x2 - x1))
    if not ys:
        return F(0)
    return max(ys) - min(ys)


def sep_axis_disjoint_interiors(P, Q):
    """Interiors of convex polygons P,Q are disjoint iff some edge normal
    separates them weakly (SAT for convex polygons)."""
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
            nx, ny = y2 - y1, x1 - x2
            pp = [nx * x + ny * y for x, y in P]
            qq = [nx * x + ny * y for x, y in Q]
            if max(pp) <= min(qq) or max(qq) <= min(pp):
                return True
    return False


def part_B():
    out = {}
    specs = [('L_band1', F(1, 4)), ('L_band3', F(3, 40)), ('R_band2', F(1, 8))]
    ws = {}
    fs = {}
    for nm, u in specs:
        c = (1 - u * u) / (1 + u * u)
        sn = 2 * u / (1 + u * u)
        ws[nm] = c + sn
        fs[nm] = f_of_w(c + sn)
    # horizontal placement: A_L1=(s,s+f), A_L2=(3s,3s+f), A_R=(3s+d-f,3s+d)
    cxs = {'L_band1': s + fs['L_band1'] / 2,
           'L_band3': 3 * s + fs['L_band3'] / 2,
           'R_band2': 3 * s + d - fs['R_band2'] / 2}
    # vertical stacking (disjoint y-projections)
    y0 = F(0)
    sq = {}
    for nm, u in specs:
        w = ws[nm]
        vs, c, sn, w2 = rot_square(cxs[nm], y0 + w / 2, u)
        assert w2 == w
        sq[nm] = (vs, c, sn, w, u)
        y0 += w
    check(y0 <= V, 'B: stack height <= V')
    # containment in [0,V]^2 (also in [0,L]^2 for any L >= the max coordinate)
    allc = [co for nm in sq for v in sq[nm][0] for co in v]
    check(min(allc) >= 0 and max(allc) <= V, 'B: containment in [0,V]^2')
    names = [nm for nm, _ in specs]
    for i in range(3):
        for j in range(i + 1, 3):
            check(sep_axis_disjoint_interiors(sq[names[i]][0], sq[names[j]][0]),
                  'B: interiors disjoint %s %s' % (names[i], names[j]))
    # tilt bounds: tan t = 2u/(1-u^2).  tan is convex on [0,pi/4] so tan x <= 4x/pi.
    # t > 1/64 rad  <=  tan t >= 1/48 > 4/(64 pi) >= tan(1/64)  (pi > 3)
    # t > 8.03 deg  <=  tan t > 8.03/45 >= tan(8.03 deg)
    tilts = {}
    for nm in names:
        vs, c, sn, w, u = sq[nm]
        tn = sn / c
        check(0 < tn < 1, 'B: tilt in (0,pi/4) %s' % nm)
        check(tn >= F(1, 48), 'B: tilt > 1/64 rad %s' % nm)
        tilts[nm] = tn
    check(max(tilts.values()) > F(803, 4500), 'B: largest tilt > 8.03 deg')
    # certify A_i = {x : vertical chord > gamma} exactly: chord is concave on the
    # projection; chord = gamma at both proposed endpoints and > gamma at the centre
    As = {}
    for nm in names:
        vs, c, sn, w, u = sq[nm]
        cx = cxs[nm]
        f = fs[nm]
        lo, hi = cx - f / 2, cx + f / 2
        check(vchord(vs, lo) == g and vchord(vs, hi) == g, 'B: chord = gamma at ends %s' % nm)
        check(vchord(vs, cx) > g, 'B: chord > gamma at centre %s' % nm)
        check(f_in_range(f) and f > d, 'B: f range %s' % nm)
        As[nm] = (lo, hi)
    ty = {nm: footprint_type(*As[nm]) for nm in names}
    check([ty[nm][0] for nm in names] == ['L', 'L', 'R'], 'B: types %s' % ty)
    check([ty[nm][1] for nm in names] == [1, 3, 2], 'B: bands')
    b1 = phase_interval(ty['L_band1'])[1]
    b2 = phase_interval(ty['L_band3'])[1]
    aR = phase_interval(ty['R_band2'])[0]
    check(b1 - d >= fs['L_band1'] - d and b2 - d >= fs['L_band3'] - d
          and s - aR >= fs['R_band2'] - d, 'B: measures >= f-d')
    check(all(hi >= 1 and lo <= V - 1 for lo, hi in As.values()), 'B: walls')
    dem = [(1, d, b1), (3, d, b2), (2, aR, s)]
    mx, det = max_labels_per_phase(dem)
    check(mx == 2, 'B: at most two labels per phase')
    check(not (aR >= max(b1, b2)), 'B: R overlaps the larger L (written step false)')
    check(fs['R_band2'] + max(fs['L_band1'], fs['L_band3']) > D, 'B: f_R + max f_L > D')
    bstar = min(b1, b2)
    fstar = fs['L_band1'] if b1 <= b2 else fs['L_band3']
    check(aR >= bstar and fs['R_band2'] + fstar <= D, 'B: repaired inequality holds')
    out['u_tan_half'] = {nm: str(u) for nm, u in specs}
    out['w'] = {nm: str(ws[nm]) for nm in names}
    out['f'] = {nm: str(fs[nm]) for nm in names}
    out['A'] = {nm: [str(As[nm][0]), str(As[nm][1])] for nm in names}
    out['phases'] = {'beta_L1': str(b1), 'beta_L2': str(b2), 'alpha_R': str(aR)}
    out['fR_plus_maxfL_minus_D'] = str(fs['R_band2'] + max(fs['L_band1'], fs['L_band3']) - D)
    out['fR_plus_fLstar_minus_D'] = str(fs['R_band2'] + fstar - D)
    out['float_labelled_discovery_only'] = {
        'fR+maxfL-D': float(fs['R_band2'] + max(fs['L_band1'], fs['L_band3']) - D),
        'fR+fL*-D': float(fs['R_band2'] + fstar - D)}
    return out


# ---------------------------------------------------------------- Part C
def part_C():
    """Complete enumeration over weak orders.  Each single-band demand is an open
    phase interval: W -> I=(d,s); L -> (d,beta); R -> (alpha,s), with d<beta,alpha<s.
    Labels are pairwise distinct (distinct bands).  Premise P: no phase lies in all
    three intervals (<=2 labels per generic phase).  Both P and the conclusions
    depend only on the weak order of the <=3 endpoints (all intersections are
    (max alpha, min beta)), so a grid of 3 interior points realises every weak
    order; we use 5.  Checked conclusions:
      REP: some pair of non-W demands has disjoint phase sets (=> m_i+m_j<=h =>
           f_i+f_j<=D since m_i>=f_i-d for L and R);
      REP-LLR: in LLR, R is disjoint from the L with the smaller beta;
      REP-LRR: in LRR, L is disjoint from the R with the larger alpha;
      WRITTEN-LLR: in LLR, R disjoint from BOTH L's (the written step).
    """
    grid = [d + h * F(k, 6) for k in range(1, 6)]
    stats = {'patterns': 0, 'feasible': 0, 'REP_fail': 0, 'REPLLR_fail': 0,
             'REPLRR_fail': 0, 'WRITTEN_LLR_fail': 0, 'WRITTEN_LRR_fail': 0,
             'LLR_feasible': 0, 'LRR_feasible': 0, 'feasible_by_types': {}}
    for types in product('WLR', repeat=3):
        for ends in product(grid, repeat=3):
            iv = []
            for t, e in zip(types, ends):
                if t == 'W':
                    iv.append((d, s))
                elif t == 'L':
                    iv.append((d, e))
                else:
                    iv.append((e, s))
            stats['patterns'] += 1
            lo = max(a for a, _ in iv)
            hi = min(b for _, b in iv)
            if lo < hi:        # a triple overlap: three labels at generic phases
                continue
            stats['feasible'] += 1
            key = ''.join(sorted(types))
            stats['feasible_by_types'][key] = stats['feasible_by_types'].get(key, 0) + 1

            def disjoint(i, j):
                return max(iv[i][0], iv[j][0]) >= min(iv[i][1], iv[j][1])
            nonW = [i for i in range(3) if types[i] != 'W']
            if not any(disjoint(i, j) for i in nonW for j in nonW if i < j):
                stats['REP_fail'] += 1
            if sorted(types) == ['L', 'L', 'R']:
                stats['LLR_feasible'] += 1
                Ls = [i for i in range(3) if types[i] == 'L']
                r = [i for i in range(3) if types[i] == 'R'][0]
                lstar = min(Ls, key=lambda i: iv[i][1])
                if not disjoint(r, lstar):
                    stats['REPLLR_fail'] += 1
                if not all(disjoint(r, i) for i in Ls):
                    stats['WRITTEN_LLR_fail'] += 1
            if sorted(types) == ['L', 'R', 'R']:
                stats['LRR_feasible'] += 1
                Rs = [i for i in range(3) if types[i] == 'R']
                l = [i for i in range(3) if types[i] == 'L'][0]
                rstar = max(Rs, key=lambda i: iv[i][0])
                if not disjoint(l, rstar):
                    stats['REPLRR_fail'] += 1
                if not all(disjoint(l, i) for i in Rs):
                    stats['WRITTEN_LRR_fail'] += 1
    check(stats['REP_fail'] == 0, 'C: repaired conclusion fails somewhere')
    check(stats['REPLLR_fail'] == 0 and stats['REPLRR_fail'] == 0, 'C: repaired LLR/LRR')
    check(stats['WRITTEN_LLR_fail'] > 0 and stats['WRITTEN_LRR_fail'] > 0,
          'C: written step expected to fail on some feasible LLR/LRR pattern')
    # infeasible type multisets: WW*, LLL, RRR, WLL, WRR
    fb = stats['feasible_by_types']
    for k in ('LLL', 'RRR', 'LLW', 'RRW', 'LWW', 'RWW', 'WWW'):
        check(fb.get(k, 0) == 0, 'C: %s should be infeasible' % k)
    return stats


# ---------------------------------------------------------------- Part D
def part_D(n=4000, seed=20260923):
    """Random exact LLR/LRR demand configurations satisfying the premises, with
    f_i drawn in [max(sqrt2-gamma lower rational), d+m_i].  Sanity only."""
    rnd = random.Random(seed)
    flo = F(73862, 100000)       # > sqrt2 - gamma: (73862/100000+gamma)^2 >= 2 checked
    check((flo + g) ** 2 >= 2, 'D: flo above sqrt2-gamma')
    cnt = {'samples': 0, 'repaired_fail': 0, 'written_ineq_fail': 0}
    while cnt['samples'] < n:
        b1 = d + h * F(rnd.randint(1, 999), 1000)
        b2 = d + h * F(rnd.randint(1, 999), 1000)
        a = d + h * F(rnd.randint(1, 999), 1000)
        if a < min(b1, b2):
            continue                       # premise violated (triple overlap)
        cnt['samples'] += 1
        fL1 = flo + (b1 - flo) * F(rnd.randint(0, 1000), 1000) if b1 > flo else None
        fL2 = flo + (b2 - flo) * F(rnd.randint(0, 1000), 1000) if b2 > flo else None
        fR = flo + (s - a + d - flo) * F(rnd.randint(0, 1000), 1000) if s - a + d > flo else None
        if None in (fL1, fL2, fR):
            continue
        fstar = fL1 if b1 <= b2 else fL2
        if fR + fstar > D:
            cnt['repaired_fail'] += 1
        if fR + max(fL1, fL2) > D:
            cnt['written_ineq_fail'] += 1
    check(cnt['repaired_fail'] == 0, 'D: repaired inequality failed on a sample')
    return cnt


def part_E():
    """Dependency of Prop. labels (lem:core): ell(t)=cos t+sin t-sin 2t > s for
    0<=t<=1/64.  ell is decreasing (lem:core), and at t=1/64:
    cos t >= 1-t^2/2, sin t >= t-t^3/6, sin 2t <= 2t  (t >= 0), so
    ell(1/64) >= 1 - t - t^2/2 - t^3/6.  Also the count identity
    4 + gamma = V (a chord > gamma forces n <= 3)."""
    t = F(1, 64)
    lower = 1 - t - t * t / 2 - t ** 3 / 6
    check(lower > s, 'E: ell(1/64) > s')
    check(4 + g == V, 'E: 4+gamma = V')
    return {'ell_lower_minus_s': str(lower - s), 'float_discovery': float(lower - s)}


def main():
    res = {'A': part_A(), 'B': part_B(), 'C': part_C(), 'D': part_D(), 'E': part_E()}
    res['fails'] = FAILS
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'check_demand_ii.json'), 'w') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    print('A: auditor configuration exact; f_R+max f_L-D =', res['A']['fR_plus_maxfL_minus_D'],
          '; f_R+f_L*-D =', res['A']['fR_plus_fLstar_minus_D'])
    print('B: three actual unit squares; f_R+max f_L-D =', res['B']['fR_plus_maxfL_minus_D'],
          '; f_R+f_L*-D =', res['B']['fR_plus_fLstar_minus_D'])
    c = res['C']
    print('C: weak-order enumeration: patterns', c['patterns'], 'feasible', c['feasible'],
          'LLR', c['LLR_feasible'], 'LRR', c['LRR_feasible'],
          '| repaired fails', c['REP_fail'], c['REPLLR_fail'], c['REPLRR_fail'],
          '| written-step fails LLR', c['WRITTEN_LLR_fail'], 'LRR', c['WRITTEN_LRR_fail'])
    print('D (sanity only):', res['D'])
    if FAILS:
        for m in FAILS:
            print('FAIL:', m)
        print('DEMAND_II RESOLUTION CHECKS: FAIL')
    else:
        print('DEMAND_II RESOLUTION CHECKS: ALL PASS')


if __name__ == '__main__':
    main()
