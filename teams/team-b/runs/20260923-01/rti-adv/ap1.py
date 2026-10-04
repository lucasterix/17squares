"""ap1.py -- rti-adv: independent exact tests of Theorem RTI (P1) and its corollary.

Everything in fractions.Fraction (exact rational rotations) or in K (E1); own kernel acap.py.
  T1  Lemma A in the frame: |M_X| = l(w_X) exactly, w_X = |u.d| + |u.n|, for random squares/frames.
  T2  E1 (in K, L = U), E1V and E1R (L = V): axis family, 50.195-degree family, vertical /
      horizontal / family / slightly rotated frames; fault split band/above at the bottom-row top.
  T3  random admissible mixed packings built by exact slide-to-contact moves; random families
      (including near-common orientations and tilted families), random frames, random ranges,
      random admissible cuts (cut lines touching F vertices allowed), and the tilt-eps corollary.
  T4  negative controls (hypotheses violated) must be able to violate the inequality.
Replay: python teams/team-b/runs/20260923-01/rti-adv/ap1.py [seed]   (last line AP1: PASS)
"""
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ak import KE, need, sign, bsign, CertFail  # noqa: E402
from acap import capacity, _chord_fns, _wext, _uniq_sorted  # noqa: E402

RUNS = os.path.join(HERE, '..', '..', '20260922-01')


# ----------------------------------------------------------------------------- geometry
def rot(m):
    """exact rational unit vector from the half-angle tangent m."""
    m = Fr(m)
    return ((1 - m * m) / (1 + m * m), 2 * m / (1 + m * m))


def sq_verts(cx, cy, c, s):
    ux, uy = c / 2, s / 2
    vx, vy = -s / 2, c / 2
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def frame_pts(P, d, n):
    return [(d[0] * x + d[1] * y, n[0] * x + n[1] * y) for (x, y) in P]


def width_rel(c, s, d, n):
    a = c * d[0] + s * d[1]
    b = c * n[0] + s * n[1]
    return abs_(a) + abs_(b)


def abs_(x):
    return x if bsign(x) >= 0 else -x


def ell(w):
    return 1 + w - w * w


def chord_ge1(poly, w_range=None):
    """exact measure of {w (in w_range) : open chord of the convex polygon (t,w coords) >= 1}."""
    lo, hi = _wext(poly)
    a0, b0 = lo, hi
    if w_range is not None:
        if bsign(w_range[0] - a0) > 0:
            a0 = w_range[0]
        if bsign(w_range[1] - b0) < 0:
            b0 = w_range[1]
    if bsign(b0 - a0) <= 0:
        return 0
    lv = [a0, b0] + [p[1] for p in poly if bsign(p[1] - a0) > 0 and bsign(b0 - p[1]) > 0]
    lv = _uniq_sorted(lv)
    tot = 0
    for u0, u1 in zip(lv, lv[1:]):
        wm = (u0 + u1) / 2
        (a1, c1), (a2, c2) = _chord_fns(poly, wm)
        g0 = (a2 * u0 + c2) - (a1 * u0 + c1)
        g1 = (a2 * u1 + c2) - (a1 * u1 + c1)
        # measure of {g >= 1} on [u0,u1], g affine
        s0, s1 = bsign(g0 - 1), bsign(g1 - 1)
        if s0 >= 0 and s1 >= 0:
            tot += u1 - u0
        elif s0 < 0 and s1 < 0:
            continue
        else:
            wc = u0 + (1 - g0) * (u1 - u0) / (g1 - g0)
            tot += (u1 - wc) if s1 >= 0 else (wc - u0)
    return tot


def interiors_overlap(P, Q):
    """exact: do the open interiors of two convex polygons meet? (SAT with edge normals)"""
    for R in (P, Q):
        m = len(R)
        for k in range(m):
            a, b = R[k], R[(k + 1) % m]
            nx, ny = b[1] - a[1], a[0] - b[0]
            p = [nx * x + ny * y for (x, y) in P]
            q = [nx * x + ny * y for (x, y) in Q]
            if bsign(min_(q) - max_(p)) >= 0 or bsign(min_(p) - max_(q)) >= 0:
                return False
    return True


def min_(v):
    m = v[0]
    for x in v[1:]:
        if bsign(x - m) < 0:
            m = x
    return m


def max_(v):
    m = v[0]
    for x in v[1:]:
        if bsign(x - m) > 0:
            m = x
    return m


def admissible(L, sqs):
    Ps = [sq_verts(*q) for q in sqs]
    for P in Ps:
        for (x, y) in P:
            if bsign(x) < 0 or bsign(y) < 0 or bsign(L - x) < 0 or bsign(L - y) < 0:
                return False
    for i in range(len(Ps)):
        for j in range(i + 1, len(Ps)):
            if interiors_overlap(Ps[i], Ps[j]):
                return False
    return True


def slide_limit(L, sqs, i, dv):
    """largest t >= 0 (<= 4) such that square i moved by t*dv keeps interiors disjoint and stays in."""
    P = sq_verts(*sqs[i])
    tmax = Fr(4)
    for (x, y) in P:
        for coord, v, bound in ((x, dv[0], 0), (y, dv[1], 0)):
            if v < 0:
                tmax = min(tmax, (coord - bound) / (-v))
        for coord, v in ((x, dv[0]), (y, dv[1])):
            if v > 0:
                tmax = min(tmax, (L - coord) / v)
    for j, q in enumerate(sqs):
        if j == i:
            continue
        Q = sq_verts(*q)
        lo_t, hi_t = Fr(-10 ** 9), Fr(10 ** 9)
        empty = False
        for R in (P, Q):
            for k in range(4):
                a, b = R[k], R[(k + 1) % 4]
                nx, ny = b[1] - a[1], a[0] - b[0]
                p = [nx * x + ny * y for (x, y) in P]
                qq = [nx * x + ny * y for (x, y) in Q]
                v = nx * dv[0] + ny * dv[1]
                # open overlap: min(p)+t v < max(q) and max(p)+t v > min(q)
                A, B = min(qq) - max(p), max(qq) - min(p)  # need A < t v < B
                if v == 0:
                    if not (A < 0 < B):
                        empty = True
                elif v > 0:
                    lo_t, hi_t = max(lo_t, A / v), min(hi_t, B / v)
                else:
                    lo_t, hi_t = max(lo_t, B / v), min(hi_t, A / v)
        if empty or lo_t >= hi_t:
            continue
        if hi_t <= 0:
            continue
        need(lo_t >= 0, 'already overlapping')
        tmax = min(tmax, lo_t)
    return tmax


def random_packing(rng, n, L, orient_pool):
    sqs = []
    tries = 0
    while len(sqs) < n and tries < 400:
        tries += 1
        c, s = rng.choice(orient_pool)
        cx = Fr(rng.randint(40, int(L * 64) - 40), 64)
        cy = Fr(rng.randint(40, int(L * 64) - 40), 64)
        cand = sqs + [(cx, cy, c, s)]
        if admissible(L, cand):
            sqs = cand
    # exact slide-to-contact moves (create contacts)
    dirs = [(Fr(-1), Fr(0)), (Fr(0), Fr(-1)), (Fr(1), Fr(0)), (Fr(0), Fr(1)), (Fr(-1), Fr(-1)),
            (Fr(-2), Fr(1)), (Fr(1), Fr(-3))]
    for _ in range(3 * len(sqs)):
        i = rng.randrange(len(sqs))
        dv = rng.choice(dirs)
        t = slide_limit(L, sqs, i, dv)
        if t > 0:
            cx, cy, c, s = sqs[i]
            sqs[i] = (cx + t * dv[0], cy + t * dv[1], c, s)
    need(admissible(L, sqs), 'slides broke admissibility')
    return sqs


# ----------------------------------------------------------------------------- the inequality
def rti_instance(L, sqs, fam, d, n, w_range=None, cut_lo=None, cut_hi=None, check_C=True):
    """returns (lhs, cap, sum_l, hyp_ok). lhs = sum_{X in F, X not in H} |M_X n range|."""
    box = frame_pts([(0, 0), (L, 0), (L, L), (0, L)], d, n)
    obs = [frame_pts(sq_verts(*sqs[j]), d, n) for j in range(len(sqs)) if j not in fam]
    lhs = 0
    sum_l = 0
    hyp = True
    for j in fam:
        P = frame_pts(sq_verts(*sqs[j]), d, n)
        tlo = min_([p[0] for p in P])
        thi = max_([p[0] for p in P])
        for h in (cut_lo, cut_hi):
            if h is not None and bsign(h - tlo) > 0 and bsign(thi - h) > 0:
                hyp = False
        inH = (cut_lo is not None and bsign(cut_lo - thi) >= 0) or \
              (cut_hi is not None and bsign(tlo - cut_hi) >= 0)
        if inH:
            continue
        mu = chord_ge1(P, w_range)
        lhs += mu
        c, s = sqs[j][2], sqs[j][3]
        w = width_rel(c, s, d, n)
        full = chord_ge1(P, None)
        need(bsign(full - ell(w)) == 0, f'Lemma A measure identity fails: {float(full)} vs {float(ell(w))}')
        sum_l += ell(w)
    cap = capacity(box, obs, w_range, cut_lo, cut_hi)
    return lhs, cap, sum_l, hyp


def e1_family_tests(L, sqs, label, results):
    axis = [i for i, q in enumerate(sqs) if bsign(q[3]) == 0 or bsign(abs_(q[3]) - Fr(1, 10 ** 6)) < 0]
    phi = [0, 3, 4, 5, 8, 13]
    c0, s0 = sqs[0][2], sqs[0][3]
    frames = {'vertical': ((0, 1), (1, 0)), 'horizontal': ((1, 0), (0, 1)),
              'Phi u': ((c0, s0), (-s0, c0)), 'Phi u_perp': ((-s0, c0), (c0, s0)),
              'rot 1/40': (rot(Fr(1, 80)), None), 'rot -1/25': (rot(Fr(-1, 50)), None)}
    for nm, (d, n) in frames.items():
        if n is None:
            n = (-d[1], d[0])
        for fname, fam in (('axis', axis), ('Phi', phi)):
            lhs, cap, sl, hyp = rti_instance(L, sqs, fam, d, n)
            ok = bsign(cap - lhs) >= 0
            results.append(ok)
            print(f'  {label:5s} F={fname:4s} frame {nm:10s}: sum l = {float(sl):.9f}  lhs = {float(lhs):.9f}'
                  f'  cap = {float(cap):.9f}  {"ok" if ok else "VIOLATED"}')
    # fault split at the bottom-row top (axis family, the four squares in the bottom row)
    bottom = [i for i in axis if bsign(sqs[i][1] - 1) < 0]
    h = max_([max_([p[1] for p in sq_verts(*sqs[i])]) for i in bottom])
    lhs_b, cap_b, _, _ = rti_instance(L, sqs, bottom, (1, 0), (0, 1), (0, h))
    above = [i for i in axis if i not in bottom]
    lhs_a, cap_a, _, hyp = rti_instance(L, sqs, axis, (0, 1), (1, 0), None, h)
    need(hyp, 'cut hypothesis')
    ok = bsign(cap_b - lhs_b) >= 0 and bsign(cap_a - lhs_a) >= 0
    results.append(ok)
    print(f'  {label:5s} fault h = {float(h):.9f} (k = {len(bottom)}): band lhs {float(lhs_b):.7f} <= '
          f'{float(cap_b):.7f};  above lhs {float(lhs_a):.7f} <= {float(cap_a):.7f}  {"ok" if ok else "VIOLATED"}')


def load_e1v():
    b = json.load(open(os.path.join(RUNS, 'struct-extremal', 'e1v_certificate.json'), encoding='utf-8'))
    L = Fr(b['V'])
    sqs = []
    for q in b['squares_E1V']:
        h = Fr(q['half_angle_tangent'])
        c, s = rot(h)
        sqs.append((Fr(q['cx']), Fr(q['cy']), c, s))
    return L, sqs


def load_e1r():
    a = json.load(open(os.path.join(RUNS, 'lp-branch', 'e1_rational_at_V.json'), encoding='utf-8'))
    L = Fr(a['L'])
    sqs = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in a['squares']]
    return L, sqs


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20260924
    rng = random.Random(seed)
    t0 = time.time()
    results = []
    # T1: Lemma A identity on random squares and frames (inside rti_instance too)
    n1 = 0
    for _ in range(200):
        c, s = rot(Fr(rng.randint(-60, 60), 61))
        d = rot(Fr(rng.randint(-60, 60), 67))
        n = (-d[1], d[0])
        P = frame_pts(sq_verts(Fr(0), Fr(0), c, s), d, n)
        w = width_rel(c, s, d, n)
        need(bsign(chord_ge1(P) - ell(w)) == 0, 'Lemma A identity')
        n1 += 1
    print(f'T1 Lemma A in the frame: |M_X| = l(w_X) exactly on {n1} random (square, frame) pairs')
    # T2: E1 copies
    print('T2 E1V, E1R (L = V) and E1 (K, L = U)')
    from ae1 import e1
    for label, (L, sqs) in (('E1V', load_e1v()), ('E1R', load_e1r())):
        need(admissible(L, sqs), f'{label} admissible')
        need(L == Fr(11689, 2500), 'L = V')
        e1_family_tests(L, sqs, label, results)
    E = e1()
    e1_family_tests(E['L'], E['sq'], 'E1', results)
    # T3: random packings
    print('T3 random admissible mixed packings (exact slides to contact)')
    ninst = 0
    npack = 0
    maxratio = Fr(0)
    tight = 0
    for pk in range(90):
        L = Fr(rng.choice([5, 6, 7, 8]), 2)
        base = rot(Fr(rng.randint(-20, 20), 41))
        pool = [(Fr(1), Fr(0))] * 3 + [base] * 3 + [rot(Fr(rng.randint(-40, 40), 41)) for _ in range(3)]
        # near-common orientations: tiny rotations of the base direction
        for k in range(3):
            e = rot(Fr(rng.choice([1, -1]), rng.randint(60, 400)))
            pool.append((base[0] * e[0] - base[1] * e[1], base[0] * e[1] + base[1] * e[0]))
        sqs = random_packing(rng, rng.randint(4, 9), L, pool)
        if len(sqs) < 3:
            continue
        npack += 1
        for _ in range(8):
            fam = [j for j in range(len(sqs)) if rng.random() < 0.6] or [0]
            mode = rng.random()
            if mode < 0.4:
                d = (sqs[fam[0]][2], sqs[fam[0]][3])  # frame of a family square (near-common)
            elif mode < 0.7:
                d = rot(Fr(rng.randint(-30, 30), 31))
            else:
                d = (Fr(0), Fr(1))
            if rng.random() < 0.5:
                d = (-d[1], d[0])
            n = (-d[1], d[0])
            # admissible cuts: choose among t-extent end points of F squares
            ends = []
            for j in fam:
                P = frame_pts(sq_verts(*sqs[j]), d, n)
                ends += [min_([p[0] for p in P]), max_([p[0] for p in P])]
            def admissible_cut(h):
                for j in fam:
                    P = frame_pts(sq_verts(*sqs[j]), d, n)
                    if bsign(h - min_([p[0] for p in P])) > 0 and bsign(max_([p[0] for p in P]) - h) > 0:
                        return False
                return True
            cl = ch = None
            r = rng.random()
            cands = [h for h in ends if admissible_cut(h)]
            if r < 0.35 and cands:
                cl = rng.choice(cands)
            elif r < 0.6 and cands:
                ch = rng.choice(cands)
            elif r < 0.8 and len(cands) >= 2:
                a, b = sorted(rng.sample(cands, 2))
                cl, ch = a, b
            wr = None
            if rng.random() < 0.4:
                box = frame_pts([(0, 0), (L, 0), (L, L), (0, L)], d, n)
                wlo, whi = _wext(box)
                a = wlo + (whi - wlo) * Fr(rng.randint(0, 50), 100)
                b = a + (whi - wlo) * Fr(rng.randint(10, 60), 100)
                wr = (a, b)
            lhs, cap, sl, hyp = rti_instance(L, sqs, fam, d, n, wr, cl, ch)
            need(hyp, 'constructed cut violates (C)')
            ok = bsign(cap - lhs) >= 0
            results.append(ok)
            ninst += 1
            if cap > 0:
                maxratio = max(maxratio, lhs / cap)
            if cap == lhs and lhs > 0:
                tight += 1
            if not ok:
                print(f'  VIOLATION packing {pk}: lhs {float(lhs)} cap {float(cap)} fam {fam} d {d} cuts {cl} {ch} wr {wr}')
            # tilt-eps corollary (no range, no cut): # <= cap / l(w_eps) with w_eps = max w_X
            if wr is None and cl is None and ch is None:
                wmax = max_([width_rel(sqs[j][2], sqs[j][3], d, n) for j in fam])
                okc = bsign(cap - len(fam) * ell(wmax)) >= 0
                results.append(okc)
    print(f'  {npack} packings, {ninst} instances; max lhs/cap = {float(maxratio):.6f}; exactly tight: {tight}')
    # T4: negative controls
    print('T4 negative controls (hypotheses violated; the inequality must be violable)')
    viol = 0
    # (i) two F squares overlapping (not admissible)
    L = Fr(2)
    sqs = [(Fr(1), Fr(1), Fr(1), Fr(0))] * 5
    lhs, cap, _, _ = rti_instance(L, sqs, [0, 1, 2, 3, 4], (0, 1), (1, 0))
    print(f'  N1 five coincident F squares, L=2: lhs {float(lhs)} > cap {float(cap)}: {lhs > cap}')
    viol += lhs > cap
    # (ii) F square overlapping an obstacle
    sqs = [(Fr(1, 2), Fr(1, 2), Fr(1), Fr(0)), (Fr(1, 2), Fr(1, 2), Fr(1), Fr(0))]
    lhs, cap, _, _ = rti_instance(Fr(1), sqs, [0], (0, 1), (1, 0))
    print(f'  N2 F square on top of an obstacle, L=1: lhs {float(lhs)} > cap {float(cap)}: {lhs > cap}')
    viol += lhs > cap
    # (iii) cut through F interiors (hypothesis (C) violated)
    sqs = [(Fr(1, 2), Fr(11, 10), Fr(1), Fr(0)), (Fr(3, 2), Fr(11, 10), Fr(1), Fr(0))]
    lhs, cap, _, hyp = rti_instance(Fr(2), sqs, [0, 1], (0, 1), (1, 0), None, Fr(11, 10))
    print(f'  N3 cut y<=11/10 through F interiors: (C) holds: {hyp}; lhs {float(lhs)} > cap {float(cap)}: {lhs > cap}')
    viol += (lhs > cap) and not hyp
    # (iv) square sticking out of the container
    sqs = [(Fr(1, 2), Fr(1, 2), Fr(1), Fr(0)), (Fr(3, 2), Fr(1, 2), Fr(1), Fr(0))]
    lhs, cap, _, _ = rti_instance(Fr(3, 2), sqs, [0, 1], (1, 0), (0, 1))
    print(f'  N4 square outside the container (L=3/2): lhs {float(lhs)} > cap {float(cap)}: {lhs > cap}')
    viol += lhs > cap
    # (v) seven tilted overlapping squares in a small box
    sqs = [(Fr(1), Fr(1)) + rot(Fr(1, 20 + k)) for k in range(7)]
    lhs, cap, _, _ = rti_instance(Fr(2), sqs, list(range(7)), (0, 1), (1, 0))
    print(f'  N5 seven overlapping near-common tilted squares, L=2: lhs {float(lhs):.4f} > cap {float(cap):.4f}: {lhs > cap}')
    viol += lhs > cap
    need(viol == 5, 'a negative control did not violate')
    need(all(results), 'RTI violated on an admissible instance')
    print(f'time {time.time() - t0:.1f} s')
    print('AP1: PASS')


if __name__ == '__main__':
    main()
