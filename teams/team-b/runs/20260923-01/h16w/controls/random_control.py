"""Seeded random EXACT 15-narrow + Z configurations at L = V: every lemma of H16W.tex holds
(Team B worker h16w, run 20260923-01; own code, exact Fractions, explicit raises).

For each seeded configuration (15 unit squares of width <= w1 with rational half-angle
tangents, one square Z of arbitrary rational orientation, laid out in four rows or four
columns with random gaps and offsets; verified exactly by h16w_exact.check_config) the script
checks exactly, on random rational tight/loose quadruples:
  Lemma P  : every narrow interior contains a point of the grid (both families);
  Lemma G  : int Z contains at most one point of each grid (no free disk is present);
  Lemma A  : for x in the window J_N of a narrow square the vertical chord has length >= 1;
  Lemma W  : n(x_a) <= 4 and sum_a n(x_a) >= 15 for tight quadruples (both orientations);
  Lemma FL : on full lines the four long chords contain A0_1..A0_4, free length <= L - 4;
  Rules V1/V2 and H1/H2 for Z alone (chord of Z <= L-3 on tight lines; lines forced non-full
             by Z pairwise incompatible);
  H16W conclusion: no centre of a 41 x 41 grid in [1/2, L-1/2]^2 gives a free disk.
Mutation test: with the loose sets enlarged by 3/100 the Lemma-FL / Lemma-P checks must fail
on some configuration (sensitivity).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/controls/random_control.py [w1num w1den] [nconf]
expected last line: RANDOM CONTROL PASS
"""
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import h16w_exact as X  # own exact checker (same worker directory)

V = F(11689, 2500)
HALF = F(1, 2)


class ControlError(Exception):
    pass


def need(c, msg):
    if not c:
        raise ControlError(msg)


def width_tau(t):
    c, s = X.cs_of_tau(t)
    return abs(c) + abs(s)


def tau_max(w1):
    # largest tau = k/2000 with width <= w1 (width increasing in |tau| on [0, sqrt2-1])
    k = 0
    while k < 828 and width_tau(F(k + 1, 2000)) <= w1:
        k += 1
    return F(k, 2000)


def make_config(rng, w1, L):
    tm = tau_max(w1)
    objs = []
    for i in range(15):
        t = F(rng.randint(-int(tm * 2000), int(tm * 2000)), 2000)
        objs.append(('N', t))
    tz = F(rng.randint(-828, 828), 2000)
    objs.append(('Z', tz))
    rng.shuffle(objs)
    # rows: sizes 4,4,4,4
    rows = [objs[4 * r:4 * r + 4] for r in range(4)]
    heights = [max(width_tau(t) for _, t in row) for row in rows]
    slack_y = L - sum(heights)
    need(slack_y >= 0, 'rows do not fit')
    gy = [F(rng.randint(0, 1000), 1000) for _ in range(5)]
    sgy = sum(gy)
    gy = [g * slack_y / sgy for g in gy] if sgy else [F(0)] * 5
    squares, roles = [], []
    y = gy[0]
    for r, row in enumerate(rows):
        ws = [width_tau(t) for _, t in row]
        slack_x = L - sum(ws)
        need(slack_x >= 0, 'row does not fit')
        gx = [F(rng.randint(0, 1000), 1000) for _ in range(5)]
        sgx = sum(gx)
        gx = [g * slack_x / sgx for g in gx] if sgx else [F(0)] * 5
        x = gx[0]
        for (role, t), w, g in zip(row, ws, gx[1:]):
            yoff = F(rng.randint(0, 1000), 1000) * (heights[r] - w)
            c, s = X.cs_of_tau(t)
            squares.append((x + w / 2, y + yoff + w / 2, c, s))
            roles.append(role)
            x += w + g
        y += heights[r] + gy[r + 1]
    if rng.random() < 0.5:   # columns instead of rows
        squares = [(q[1], q[0], q[2], -q[3]) for q in squares]
    return squares, roles


class Sets:
    def __init__(self, w1, L, grow=F(0)):
        self.L = L
        self.A = w1 - (w1 * w1 - 1) / 2
        self.l = 1 + w1 - w1 * w1
        self.T = [(L - self.A - (3 - k) * self.l, self.A + k * self.l) for k in range(4)]
        self.A0 = [(L - 4 + k - grow, F(k + 1) + grow) for k in range(4)]
        self.delta = 2 * self.A + 3 * self.l - L


def rand_dec(rng, lo, hi, n):
    """n strictly decreasing rationals in (lo, hi)"""
    vals = sorted(set(F(rng.randint(1, 10 ** 6 - 1), 10 ** 6) for _ in range(n)), reverse=True)
    while len(vals) < n:
        vals = sorted(set(vals + [F(rng.randint(1, 10 ** 6 - 1), 10 ** 6)]), reverse=True)
    return [lo + v * (hi - lo) for v in vals[:n]]


def tight_quad(rng, S):
    s = rand_dec(rng, S.T[0][0], S.T[0][1], 4)
    return [s[k] + k * S.l for k in range(4)]


def loose_quad(rng, S):
    r = rand_dec(rng, S.L - 4, F(1), 4)
    return [r[k] + k for k in range(4)]


def in_int(q, sq):
    x, y, c, s = sq
    rx, ry = q[0] - x, q[1] - y
    return abs(rx * c + ry * s) < HALF and abs(-rx * s + ry * c) < HALF


def vchord(sq, x0):
    """open vertical chord of int sq at abscissa x0 (exact) or None"""
    x, y, c, s = sq
    rx = x0 - x
    lo, hi = None, None
    for a, b in ((s, rx * c), (c, -rx * s)):
        if a == 0:
            if abs(b) >= HALF:
                return None
            continue
        t1, t2 = (-HALF - b) / a, (HALF - b) / a
        if t1 > t2:
            t1, t2 = t2, t1
        lo = t1 if lo is None else max(lo, t1)
        hi = t2 if hi is None else min(hi, t2)
    if lo is None or lo >= hi:
        return None
    return (y + lo, y + hi)


def transpose_sq(sq):
    return (sq[1], sq[0], sq[2], -sq[3])


def ell_of(w):
    return 1 + w - w * w


def check_one(rng, S, squares, roles, w1, ngrid=12, nquad=12, strict=True):
    narrow = [q for q, r in zip(squares, roles) if r == 'N']
    Z = [q for q, r in zip(squares, roles) if r == 'Z'][0]
    fails = []
    # Lemma P and G on random grids (both families)
    for _ in range(ngrid):
        xt, yl = tight_quad(rng, S), loose_quad(rng, S)
        xl, yt = loose_quad(rng, S), tight_quad(rng, S)
        for xs, ys in ((xt, yl), (xl, yt)):
            pts = [(a, b) for a in xs for b in ys]
            for N in narrow:
                if not any(in_int(q, N) for q in pts):
                    fails.append('P')
            nz = sum(1 for q in pts if in_int(q, Z))
            if nz > 1:
                fails.append('G')
    # Lemmas A, W, FL and rules V/H for Z, both orientations
    for ori in (0, 1):
        sqs = narrow if ori == 0 else [transpose_sq(q) for q in narrow]
        Zo = Z if ori == 0 else transpose_sq(Z)
        forced = []
        for _ in range(nquad):
            xs = tight_quad(rng, S)
            tot = 0
            for a, x0 in enumerate(xs):
                chords = []
                n = 0
                for N in sqs:
                    w = abs(N[2]) + abs(N[3])
                    if abs(x0 - N[0]) < ell_of(w) / 2:
                        n += 1
                        ch = vchord(N, x0)
                        if ch is None or ch[1] - ch[0] < 1:
                            fails.append('A')
                        else:
                            chords.append(ch)
                if n > 4:
                    fails.append('W4')
                tot += n
                cz = vchord(Zo, x0)
                lz = (cz[1] - cz[0]) if cz else 0
                if n >= 3 and lz > S.L - 3:
                    fails.append('V1')
                if n == 4:
                    chords.sort()
                    for i, (e, f) in enumerate(chords):
                        a0 = S.A0[i]
                        if not (e <= a0[0] and f >= a0[1]):
                            fails.append('FL')
                    free = S.L - sum(f - e for e, f in chords)
                    if free > S.L - 4:
                        fails.append('FLlen')
                    if cz and any(cz[0] < b and cz[1] > a for a, b in S.A0):
                        fails.append('FLZ')
                    if lz > S.L - 4:
                        fails.append('FLZlen')
                f = (lz > S.L - 4) or (cz is not None and any(cz[0] < b and cz[1] > a for a, b in S.A0))
                forced.append((a, x0 - a * S.l, f))
            if tot < 15:
                fails.append('W15')
        # rule V2 for Z alone: forced lines pairwise incompatible
        fl = [(a, s) for a, s, f in forced if f]
        for (a1, s1) in fl:
            for (a2, s2) in fl:
                if a1 < a2 and s1 > s2:
                    fails.append('V2')
    return fails


def free_disk_scan(squares, L, n=41):
    for i in range(n):
        for j in range(n):
            p = (HALF + (L - 1) * F(i, n - 1), HALF + (L - 1) * F(j, n - 1))
            if all(X.point_square_dist2(p, q) >= X.QUARTER for q in squares):
                return p
    return None


def main(argv):
    w1 = F(int(argv[1]), int(argv[2])) if len(argv) >= 3 else F(1029, 1000)
    nconf = int(argv[3]) if len(argv) >= 4 else 30
    L = V
    S = Sets(w1, L)
    need(S.delta > 0, 'T empty')
    rng = random.Random(20260923)
    tot_checks = 0
    for k in range(nconf):
        squares, roles = make_config(rng, w1, L)
        X.check_config(L, squares, [])
        for q, r in zip(squares, roles):
            if r == 'N':
                need(abs(q[2]) + abs(q[3]) <= w1, 'narrow width')
        fails = check_one(rng, S, squares, roles, w1)
        if fails:
            raise ControlError('config %d: lemma failures %s' % (k, sorted(set(fails))))
        p = free_disk_scan(squares, L)
        need(p is None, 'config %d: free disk at %s (would contradict H16W)' % (k, p))
        tot_checks += 1
    print('  %d exact random 15+Z configurations at L = V, w1 = %s: Lemmas P, G, A, W, FL, rules V/H for Z: '
          'all hold; no free disk on the 41x41 centre grid' % (tot_checks, w1))
    # mutation: loose sets enlarged by 3/100 -> some check must fail
    rng = random.Random(7)
    Sm = Sets(w1, L, grow=F(3, 100))
    detected = 0
    for k in range(10):
        squares, roles = make_config(rng, w1, L)
        X.check_config(L, squares, [])
        if check_one(rng, Sm, squares, roles, w1):
            detected += 1
    need(detected > 0, 'mutation not detected')
    print('  mutation (loose sets enlarged by 3/100): detected in %d of 10 configurations' % detected)
    print('RANDOM CONTROL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
