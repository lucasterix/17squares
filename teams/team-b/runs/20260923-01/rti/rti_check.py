"""rti_check.py -- exact checker for Theorem RTI (robust transversal integrality), worker rti.

Replay (repository root; Python 3.12 standard library; never with -O):
    python teams/team-b/runs/20260923-01/rti/rti_check.py
Last line: RTI CHECK: ALL PASS   (about 1-2 minutes)

What is checked (exact Fraction arithmetic; these are TESTS of a proved theorem, not proofs):
  C1  Lemma A in the frame: for every tested square X and frame d, the exact measure of
      {w : open chord of X on l_w has length >= 1} is >= l(w_X) (in fact equal), w_X = |u.d|+|u.n|.
  C2  RTI inequality  sum_{X in F, X not in H} mu_X  <=  cap_d(L, H, P minus F)  on E1V and E1R
      (axis family in the exact frame and in the tilted frame d = (0,1); the 50.195 deg family;
      the fault-line split), with the RTI left side  sum l(w_X)  and the sharper  sum mu_X.
  C3  >= 40 random admissible mixed packings (exact rational rotations; slide-to-contact
      compaction), random families F (including nearly common orientation within eps of a random
      rational frame), random admissible cuts (cut lines meeting no F interior) and w-ranges:
      the inequality holds; pointwise at sample lines every F-chord lies in one component and the
      number of F-chords of length >= 1 in a component is <= floor|sigma|.
  C4  negative controls (must VIOLATE the inequality): overlapping F squares, an F square
      overlapping a non-F obstacle, a cut through F interiors, an F square outside the container.
"""
import hashlib
import json
import os
import random
import sys
import time
from fractions import Fraction as Fr

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cap_kernel import verts, capacity, chord_ge1_measure, admissible, dot, sep_margin  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
RUN1 = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01')
V = Fr(11689, 2500)
SHA_E1V = 'e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb'
SHA_E1R = '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70'
FAILS = []
AXIS = [1, 2, 6, 9, 10, 11, 12, 14, 15, 16]
PHI = [0, 3, 4, 5, 8, 13]


def ok(cond, msg):
    if not cond:
        FAILS.append(msg)
        print('  FAILED:', msg)
    return cond


def lfun(w):
    return 1 + w - w * w


def unit_from_r(r):
    r = Fr(r)
    return ((1 - r * r) / (1 + r * r), 2 * r / (1 + r * r))


def frame(d):
    """(d, n) orthonormal; n = (d_y, -d_x)."""
    return d, (d[1], -d[0])


def width_rel(q, d, n):
    u = (q[2], q[3])
    return abs(dot(u, d)) + abs(dot(u, n))


def load(rel, sha):
    raw = open(os.path.join(RUN1, rel), 'rb').read()
    ok(hashlib.sha256(raw).hexdigest() == sha, f'sha256 of {rel}')
    return json.loads(raw.decode('utf-8'))


def load_e1v():
    D = load('struct-extremal/e1v_certificate.json', SHA_E1V)
    assert Fr(D['V']) == V
    out = []
    for q in D['squares_E1V']:
        r = Fr(q['half_angle_tangent'])
        c, s = unit_from_r(r)
        out.append((Fr(q['cx']), Fr(q['cy']), c, s))
    return out


def load_e1r():
    D = load('lp-branch/e1_rational_at_V.json', SHA_E1R)
    assert Fr(D['L']) == V
    return [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in D['squares']]


def side_of_cut(P, d, h):
    """+1 if P subset {d.z >= h}, -1 if subset {d.z <= h}, 0 if the line d.z = h meets int P."""
    ts = [dot(d, v) for v in P]
    if min(ts) >= h:
        return 1
    if max(ts) <= h:
        return -1
    return 0


def rti_sides(sq, L, F, d, n, cut_lo=None, cut_hi=None, w_range=None):
    """returns (sum mu_X, sum l(w_X) * [range fraction], cap, count) for the family F.
    H = {d.z <= cut_lo} union {d.z >= cut_hi}; hypothesis: the cut lines meet no F interior."""
    obs = [verts(sq[i]) for i in range(len(sq)) if i not in F]
    cap = capacity(L, obs, d, n, w_range=w_range, cut_lo=cut_lo, cut_hi=cut_hi)
    mu_sum = Fr(0)
    l_sum = Fr(0)
    cnt = 0
    for i in F:
        P = verts(sq[i])
        inH = False
        if cut_lo is not None:
            s = side_of_cut(P, d, cut_lo)
            assert s != 0, 'cut hypothesis violated (lower cut line meets an F interior)'
            inH = inH or s < 0
        if cut_hi is not None:
            s = side_of_cut(P, d, cut_hi)
            assert s != 0, 'cut hypothesis violated (upper cut line meets an F interior)'
            inH = inH or s > 0
        if inH:
            continue
        cnt += 1
        wX = width_rel(sq[i], d, n)
        mu = chord_ge1_measure(P, d, n, w_range=w_range)
        mu_full = chord_ge1_measure(P, d, n)
        ok(mu_full >= lfun(wX), f'Lemma A in frame: mu {float(mu_full)} >= l {float(lfun(wX))}')
        ok(mu_full == lfun(wX), f'Lemma A equality: mu {float(mu_full)} == l {float(lfun(wX))}')
        mu_sum += mu
        if w_range is None:
            l_sum += lfun(wX)
        else:
            # centred set |w - n.c| < l/2 intersected with the range
            cw = dot(n, (sq[i][0], sq[i][1]))
            a, b = cw - lfun(wX) / 2, cw + lfun(wX) / 2
            a, b = max(a, w_range[0]), min(b, w_range[1])
            l_sum += max(Fr(0), b - a)
    return mu_sum, l_sum, cap, cnt


# ----------------------------------------------------------------------------- pointwise test
def pointwise(sq, L, F, d, n, w, cut_lo=None, cut_hi=None):
    """at one line l_w (w not a vertex level): components; F-chords inside one component;
    #F-chords of length >= 1 per component <= floor|sigma|."""
    def chord(P):
        m = len(P)
        pts = []
        for k in range(m):
            A, B = P[k], P[(k + 1) % m]
            wA, wB = dot(n, A), dot(n, B)
            if wA == wB:
                continue
            if min(wA, wB) < w < max(wA, wB):
                lam = (w - wA) / (wB - wA)
                pts.append(dot(d, A) + lam * (dot(d, B) - dot(d, A)))
        if len(pts) < 2:
            return None
        return (min(pts), max(pts))
    box = [(0, 0), (L, 0), (L, L), (0, L)]
    cb = chord(box)
    if cb is None:
        return True
    lo, hi = cb
    if cut_lo is not None:
        lo = max(lo, cut_lo)
    if cut_hi is not None:
        hi = min(hi, cut_hi)
    if lo >= hi:
        comps = []
    else:
        ivs = []
        for i in range(len(sq)):
            if i in F:
                continue
            c = chord(verts(sq[i]))
            if c:
                ivs.append(c)
        ivs.sort()
        comps = []
        cur = lo
        for (a, b) in ivs:
            if a > cur and cur < hi:
                comps.append((cur, min(a, hi)))
            cur = max(cur, b)
        if cur < hi:
            comps.append((cur, hi))
    good = True
    count = [0] * len(comps)
    for i in F:
        c = chord(verts(sq[i]))
        if c is None:
            continue
        a, b = c
        home = [k for k, (p, q) in enumerate(comps) if p <= a and b <= q]
        if cut_lo is not None and b <= cut_lo:
            continue
        if cut_hi is not None and a >= cut_hi:
            continue
        if len(home) != 1:
            good = False
            continue
        if b - a >= 1:
            count[home[0]] += 1
    for k, (p, q) in enumerate(comps):
        if count[k] > (q - p).__floor__():
            good = False
    return good


# ----------------------------------------------------------------------------- random packings
def slide_limit(P, e, Q):
    """largest lam >= 0 (or None = unbounded) with int(P + lam e) and int Q disjoint for all
    lam' in [0, lam]; P, Q convex, currently interior-disjoint."""
    lows, ups = [], []
    for R in (P, Q):
        m = len(R)
        for k in range(m):
            a, b = R[k], R[(k + 1) % m]
            nrm = (b[1] - a[1], a[0] - b[0])
            pm = [dot(nrm, v) for v in P]
            qm = [dot(nrm, v) for v in Q]
            s = dot(nrm, e)
            # max(pm) + lam s <= min(qm)
            # max(qm) <= min(pm) + lam s
            for lhs, rhs, sg in ((max(pm), min(qm), s), (-min(pm), -max(qm), -s)):
                # lhs + lam*sg <= rhs
                if sg == 0:
                    if lhs <= rhs:
                        return None
                    continue
                r = (rhs - lhs) / sg
                if sg > 0:
                    ups.append(r)     # lam <= r
                else:
                    lows.append(r)    # lam >= r
    if any(l <= 0 for l in lows):
        return None
    good_ups = [u for u in ups if u >= 0]
    if not good_ups:
        return Fr(0)
    m = max(good_ups)
    if lows and min(lows) <= m:
        return None
    return m


def wall_limit(P, e, L):
    lam = None
    for (x, y) in P:
        for coord, comp in ((x, e[0]), (y, e[1])):
            if comp < 0:
                r = coord / (-comp)
            elif comp > 0:
                r = (L - coord) / comp
            else:
                continue
            lam = r if lam is None else min(lam, r)
    return lam


def random_packing(rng, L, n, rot_prob, frame_r=None, eps_r=None):
    """random admissible packing of n unit squares in [0,L]^2 by random insertion then
    slide-to-contact in -x, -y (exact)."""
    sq = []
    tries = 0
    while len(sq) < n and tries < 4000:
        tries += 1
        if frame_r is not None and rng.random() < 0.6:
            r = frame_r + Fr(rng.randint(-1000, 1000), 1000) * eps_r
        elif rng.random() < rot_prob:
            r = Fr(rng.randint(1, 999), 1000)
        else:
            r = Fr(0)
        c, s = unit_from_r(r)
        w = abs(c) + abs(s)
        cx = Fr(rng.randint(0, 10 ** 6), 10 ** 6) * (L - w) + w / 2
        cy = Fr(rng.randint(0, 10 ** 6), 10 ** 6) * (L - w) + w / 2
        q = (cx, cy, c, s)
        P = verts(q)
        if not all(0 <= x <= L and 0 <= y <= L for (x, y) in P):
            continue
        if all(sep_margin(P, verts(o)) for o in sq):
            sq.append(q)
    # compaction: slide each square in -x then -y
    for _ in range(2):
        for i in range(len(sq)):
            for e in ((-1, 0), (0, -1)):
                P = verts(sq[i])
                lam = wall_limit(P, e, L)
                for j in range(len(sq)):
                    if j == i:
                        continue
                    r = slide_limit(P, e, verts(sq[j]))
                    if r is not None:
                        lam = min(lam, r)
                cx, cy, c, s = sq[i]
                sq[i] = (cx + lam * e[0], cy + lam * e[1], c, s)
    assert admissible(sq, L, check_unit=True), 'random packing not admissible'
    return sq


def main():
    t_start = time.time()
    print('C0 kernel sanity')
    ok(capacity(Fr(2), [], (0, 1), (1, 0)) == 4, 'empty 2x2: cap 4')
    ok(capacity(Fr(5, 2), [], (0, 1), (1, 0)) == 5, 'empty 2.5: cap = 2.5*2 = 5')
    # one diamond obstacle at the centre of a 3x3 box
    c, s = unit_from_r(Fr(1, 3))
    cap_d = capacity(Fr(3), [verts((Fr(3, 2), Fr(3, 2), c, s))], (0, 1), (1, 0))
    ok(cap_d < 9, 'obstacle lowers capacity')

    print('C1/C2 E1V and E1R (L = V)')
    for name, sq in (('E1V', load_e1v()), ('E1R', load_e1r())):
        ok(admissible(sq, V), f'{name} admissible')
        # exact family frame of the axis class
        dA = (sq[1][2], sq[1][3])
        for i in AXIS:
            ok((sq[i][2], sq[i][3]) == dA, f'{name}: axis class exact common orientation')
        for lab, d in (('family frame', (-dA[1], dA[0])), ('family frame2', dA),
                       ('vertical', (Fr(0), Fr(1))), ('horizontal', (Fr(1), Fr(0)))):
            d, n = frame(d)
            mu, ls, cap, cnt = rti_sides(sq, V, AXIS, d, n)
            ok(ls <= mu <= cap, f'{name} axis {lab}: l-sum <= mu-sum <= cap')
            print(f'  {name} axis family, lines {lab:12s}: sum l = {float(ls):.9f}  sum mu = '
                  f'{float(mu):.9f}  cap = {float(cap):.6f}  (count {cnt})')
        dP = (sq[0][2], sq[0][3])
        for lab, d in (('Phi frame u', dP), ('Phi frame u_perp', (-dP[1], dP[0])),
                       ('vertical', (Fr(0), Fr(1)))):
            d, n = frame(d)
            mu, ls, cap, cnt = rti_sides(sq, V, PHI, d, n)
            ok(ls <= mu <= cap, f'{name} Phi {lab}')
            print(f'  {name} Phi family,  lines {lab:12s}: sum l = {float(ls):.6f}  cap = {float(cap):.6f}')
        # fault line split in the exact vertical frame
        tops = [sq[i][1] + Fr(1, 2) for i in (2, 9, 11, 12)]
        bots = [sq[i][1] - Fr(1, 2) for i in AXIS if i not in (2, 9, 11, 12)]
        h = (max(tops) + min(bots)) / 2
        dv, nv = frame((Fr(0), Fr(1)))
        dh, nh = frame((Fr(1), Fr(0)))
        # band: horizontal lines l_w = {n.z = w}, n = (0,-1): w = -y, band y in (0,h) <-> w in (-h, 0)
        mu_b, ls_b, cap_b, cnt_b = rti_sides(sq, V, [2, 9, 11, 12], dh, nh, w_range=(-h, Fr(0)))
        mu_a, ls_a, cap_a, cnt_a = rti_sides(sq, V, [i for i in AXIS if i not in (2, 9, 11, 12)],
                                             dv, nv, cut_lo=h)
        ok(ls_b <= mu_b <= cap_b and ls_a <= mu_a <= cap_a, f'{name} fault split')
        print(f'  {name} fault line h = {float(h):.7f}: band {float(ls_b):.7f} <= {float(cap_b):.7f};'
              f' above {float(ls_a):.7f} <= {float(cap_a):.7f}')

    print('C3 random mixed packings')
    rng = random.Random(20260923)
    npk = 0
    npw = 0
    tight = []
    while npk < 44:
        L = Fr(rng.choice([3, 7, 4, 9, 5]), 1) if rng.random() < 0.3 else Fr(rng.randint(250, 520), 100)
        nsq = rng.randint(3, max(3, int(float(L) ** 2 * 0.55)))
        frame_r = Fr(rng.randint(0, 800), 1000)
        eps_r = Fr(rng.choice([0, 1, 5, 20, 60]), 1000)
        sq = random_packing(rng, L, nsq, rot_prob=0.4, frame_r=frame_r, eps_r=eps_r)
        if len(sq) < 3:
            continue
        npk += 1
        d0 = unit_from_r(frame_r)
        frames = [frame(d0), frame((-d0[1], d0[0])), frame((Fr(0), Fr(1))),
                  frame(unit_from_r(Fr(rng.randint(0, 999), 1000)))]
        for (d, n) in frames:
            # families: near-frame squares, random subsets, all squares
            near = [i for i, q in enumerate(sq) if width_rel(q, d, n) <= lfun(Fr(1)) + Fr(1, 10)]
            fams = [near, [i for i in range(len(sq)) if rng.random() < 0.5], list(range(len(sq)))]
            for F in fams:
                if not F:
                    continue
                # admissible cut: a value of d.z in a gap of the union of F t-projections
                proj = sorted((min(dot(d, v) for v in verts(sq[i])), max(dot(d, v) for v in verts(sq[i])))
                              for i in F)
                gaps = []
                cur = proj[0][1]
                for a, b in proj[1:]:
                    if a >= cur:
                        gaps.append((cur, a))
                    cur = max(cur, b)
                gaps.append((cur, cur + 1))
                g = rng.choice(gaps)
                h = g[0] + (g[1] - g[0]) * Fr(rng.randint(0, 100), 100)
                options = [dict(), dict(cut_lo=h), dict(cut_hi=h)]
                wv = sorted(dot(n, v) for v in [(0, 0), (L, 0), (L, L), (0, L)])
                w1 = wv[0] + (wv[3] - wv[0]) * Fr(rng.randint(0, 50), 100)
                options.append(dict(w_range=(w1, w1 + (wv[3] - w1) * Fr(rng.randint(20, 100), 100))))
                for opt in options:
                    mu, ls, cap, cnt = rti_sides(sq, L, F, d, n, **opt)
                    ok(ls <= mu <= cap, f'random packing {npk}: RTI inequality {opt.keys()}')
                    if cap > 0:
                        tight.append(float(mu / cap))
                    # pointwise tests at 5 random rational lines
                    for _ in range(3):
                        w = wv[0] + (wv[3] - wv[0]) * Fr(rng.randint(1, 10 ** 6 - 1), 10 ** 6)
                        ok(pointwise(sq, L, F, d, n, w, opt.get('cut_lo'), opt.get('cut_hi')),
                           f'pointwise packing {npk}')
                        npw += 1
    tight.sort()
    print(f'  {npk} random admissible packings; {len(tight)} inequality instances; '
          f'{npw} pointwise line tests; max mu/cap = {tight[-1]:.4f}; median {tight[len(tight) // 2]:.4f}')

    print('C4 negative controls (must violate)')
    L2 = Fr(2)
    ax = [(Fr(1, 2), Fr(1, 2)), (Fr(3, 2), Fr(1, 2)), (Fr(1, 2), Fr(3, 2)), (Fr(3, 2), Fr(3, 2))]
    base = [(x, y, Fr(1), Fr(0)) for x, y in ax]
    dv, nv = frame((Fr(0), Fr(1)))
    c, s = unit_from_r(Fr(1, 20))
    # N1 overlapping F squares
    sqN1 = base + [(Fr(1), Fr(1), c, s)]
    ok(not admissible(sqN1, L2), 'N1 inadmissible')
    mu, ls, cap, _ = rti_sides(sqN1, L2, list(range(5)), dv, nv)
    ok(ls > cap, f'N1 violates: {float(ls)} > {float(cap)}')
    # N2 an F square overlapping a non-F obstacle
    sqN2 = base + [(Fr(1), Fr(1), c, s)]
    mu, ls, cap, _ = rti_sides(sqN2, L2, list(range(4)), dv, nv)
    ok(ls > cap, f'N2 violates: {float(ls)} > {float(cap)}')
    # N3 cut line through F interiors (hypothesis violated; bypass the assertion)
    obs = []
    cap3 = capacity(L2, obs, dv, nv, cut_lo=Fr(1, 2))
    ok(4 > cap3, f'N3 violates: 4 > {float(cap3)}')
    # N4 an F square partly outside the container
    sqN4 = [(Fr(1, 2), Fr(1, 2), Fr(1), Fr(0)), (Fr(3, 2), Fr(1, 2), Fr(1), Fr(0))]
    ok(not admissible(sqN4, Fr(3, 2)), 'N4 inadmissible')
    mu, ls, cap, _ = rti_sides(sqN4, Fr(3, 2), [0, 1], dv, nv)
    ok(ls > cap, f'N4 violates: {float(ls)} > {float(cap)}')
    # N5 tilted F squares, overlapping pair (widths > 1): still detected
    c2, s2 = unit_from_r(Fr(1, 10))
    cen = [(Fr(6, 10), Fr(6, 10)), (Fr(14, 10), Fr(6, 10)), (Fr(6, 10), Fr(14, 10)),
           (Fr(14, 10), Fr(14, 10)), (Fr(1), Fr(1)), (Fr(1), Fr(6, 10))]
    sqN5 = [(x, y, c2, s2) for x, y in cen]
    ok(not admissible(sqN5, L2), 'N5 inadmissible')
    mu, ls, cap, _ = rti_sides(sqN5, L2, list(range(6)), dv, nv)
    print(f'  N5 (six tilted overlapping F squares, L = 2): sum l = {float(ls):.4f}, cap = {float(cap):.4f}')
    ok(ls > cap, 'N5 violates')
    print(f'  time {time.time() - t_start:.1f} s')
    if FAILS:
        print('RTI CHECK: FAILURES', len(FAILS))
        sys.exit(1)
    print('RTI CHECK: ALL PASS')


if __name__ == '__main__':
    main()
