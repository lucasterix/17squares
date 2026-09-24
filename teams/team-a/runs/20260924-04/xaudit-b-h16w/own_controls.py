"""Team A (xaudit-b-h16w) controls for H16W(21/20) and Corollary M3 (own code, exact).

[A] actual packings (M3 needs >= 3 widths > 21/20 whenever L <= V; H16W/H16-1 needs a free disk
    with >= 15 narrow squares):
    E1 legacy (archive/legacy_workspace/candidate_data.json, 60-digit decimals, L = U < V);
    E1V (Team B exact, git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json);
    FCUB best_forced (teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json, L > V);
    FCUB P_h / the cross (analytic, L = 4 + 1/sqrt2 > V);
    the nine master-verified 16-square packings
    (git show 180c04d:research/master/update-review-20260924/inputs/pack16/*.json).
[B] random exact configurations of fifteen narrow squares (width <= 21/20) plus one square Z of
    arbitrary orientation at L = V (no disk needed): Lemmas P, W, FL, CL, FLL and EN are tested
    exactly on the certificate's sample grids (NS = 16, NL = 64).  A mutation (loose sets widened)
    must be detected.

usage (repository root or anywhere; needs git for the pinned inputs):
    python3 own_controls.py [NCONF]        expected last line: OWN CONTROLS PASS
"""
import json
import os
import random
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import combinations

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '../../../../..'))
V = Fr(11689, 2500)
W1 = Fr(21, 20)
H1 = Fr(25677, 1000000)


def req(c, m):
    if not c:
        raise SystemExit('CONTROL FAIL: ' + m)


def gshow(spec):
    return subprocess.run([GIT, '-C', ROOT, 'show', spec], check=True, capture_output=True).stdout


class Sq:
    __slots__ = ('x', 'y', 'c', 's')

    def __init__(self, x, y, c, s):
        self.x, self.y, self.c, self.s = x, y, c, s

    @property
    def w(self):
        return abs(self.c) + abs(self.s)

    def normals(self):
        return ((self.c, self.s), (-self.s, self.c))

    def rad(self, n):
        return (abs(n[0] * self.c + n[1] * self.s) + abs(-n[0] * self.s + n[1] * self.c)) / 2

    def contains_closed(self, z):
        dx, dy = z[0] - self.x, z[1] - self.y
        return abs(dx * self.c + dy * self.s) <= Fr(1, 2) and abs(-dx * self.s + dy * self.c) <= Fr(1, 2)

    def contains_open(self, z):
        dx, dy = z[0] - self.x, z[1] - self.y
        return abs(dx * self.c + dy * self.s) < Fr(1, 2) and abs(-dx * self.s + dy * self.c) < Fr(1, 2)

    def vchord(self, xi):
        """open vertical chord {y : (xi, y) in int Q} as (lo, hi) or None."""
        lo, hi = None, None
        for (nx, ny) in self.normals():
            # |(xi - x) nx + (y - y0) ny| < 1/2
            a = (xi - self.x) * nx
            if ny == 0:
                if not (abs(a) < Fr(1, 2)):
                    return None
                continue
            e1 = (Fr(-1, 2) - a) / ny + self.y
            e2 = (Fr(1, 2) - a) / ny + self.y
            l, h = min(e1, e2), max(e1, e2)
            lo = l if lo is None else max(lo, l)
            hi = h if hi is None else min(hi, h)
        if lo is None:
            return None
        return (lo, hi) if lo < hi else None


def unit_from_m(m):
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def disjoint_interiors(a, b):
    d = (a.x - b.x, a.y - b.y)
    for n in a.normals() + b.normals():
        if abs(d[0] * n[0] + d[1] * n[1]) >= a.rad(n) + b.rad(n):
            return True
    return False


def admissible(sqs, L):
    for q in sqs:
        req(q.c * q.c + q.s * q.s == 1, 'exact unit frame')
        h = q.w / 2
        if not (q.x - h >= 0 and q.x + h <= L and q.y - h >= 0 and q.y + h <= L):
            return False
    for a, b in combinations(sqs, 2):
        if not disjoint_interiors(a, b):
            return False
    return True


# ------------------------------------------------------------------ [A]
def part_a():
    print('[A] actual packings')
    extra = []
    # E1 legacy decimals at U
    d = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    L = Fr(d['L'])
    req(L < V, 'E1: U < V')
    ws, nd = [], Fr(0)
    for e in d['squares']:
        c, s = Fr(e['cos']), Fr(e['sin'])
        nd = max(nd, abs(c * c + s * s - 1))
        ws.append(abs(c) + abs(s))
    gap = min(abs(w - W1) for w in ws)
    nw = sum(1 for w in ws if w > W1)
    req(nd < Fr(1, 10 ** 50) and gap > Fr(1, 100), 'E1 widths robust')
    req(nw >= 3, 'E1 must have >= 3 widths > 21/20 (M3)')
    print('  E1 (legacy, L = U < V): %d of 17 widths > 21/20 (min |w - 21/20| = %.4f, unit defect < 1e-50);'
          ' M3 consistent; H16W/H16-1 vacuous (never 15 narrow)' % (nw, float(gap)))
    # E1V exact at V
    raw = gshow('49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')
    d = json.loads(raw)
    L = Fr(d['L'])
    sq = [Sq(Fr(e['x']), Fr(e['y']), Fr(e['cos']), Fr(e['sin'])) for e in d['squares']]
    req(L == V and len(sq) == 17 and admissible(sq, L), 'E1V admissible at V')
    nw = sum(1 for q in sq if q.w > W1)
    req(nw >= 3, 'E1V >= 3 wide')
    print('  E1V (Team B exact, 49d4f23): admissible at L = V (own exact SAT, 136 pairs); %d widths > 21/20;'
          ' M3 consistent' % nw)
    # FCUB best_forced (exact, L > V)
    d = json.load(open(os.path.join(ROOT, 'teams/team-a/runs/20260923-01/fifteen-core-sanity/exact_out/best_forced.json')))
    L = Fr(d['L'])
    sq = [Sq(Fr(e['x']), Fr(e['y']), Fr(e['cos']), Fr(e['sin'])) for e in d['squares']]
    req(len(sq) == 17 and admissible(sq, L) and L > V, 'best_forced admissible, L > V')
    nw = sum(1 for q in sq if q.w > W1)
    print('  FCUB best_forced (exact): admissible at L = V + %.7f > V; %d widths > 21/20 '
          '(M3 not applicable: L > V)' % (float(L - V), nw))
    if nw <= 2:
        print('    -> the conclusion of M3 FAILS at this L > V; the hypothesis L <= V is essential and, IF M3 holds,'
              ' the least L admitting a packing with <= 2 widths > 21/20 lies in (V, %.7f]' % float(L))
    # P_h / cross (analytic)
    req(2 * (V - 4) ** 2 < 1, '4 + 1/sqrt2 > V')
    req(2 * 985 ** 2 > 1393 ** 2, '985/1393 > 1/sqrt2')
    print('  FCUB P_h (16 axis squares in four 2x2 corner blocks + one 45-deg square, L = 4 + 1/sqrt2 > V):'
          ' exactly 1 width > 21/20; removing one axis square gives an ACTUAL H16W configuration'
          ' (15 narrow + Z + inscribed disk) at L = 4 + 1/sqrt2 > V: H16W claims nothing there (consistent);'
          ' so the H16W threshold is <= 4 + 1/sqrt2')
    # pack16
    names = subprocess.run([GIT, '-C', ROOT, 'ls-tree', '--name-only', '180c04d',
                            'research/master/update-review-20260924/inputs/pack16/'],
                           check=True, capture_output=True, text=True).stdout.split()
    req(len(names) == 9, 'nine pack16 files')
    for nm in names:
        d = json.loads(gshow('180c04d:' + nm))
        sq = []
        for row in d['A'].values():
            c, s = unit_from_m(Fr(row[2]))
            sq.append(Sq(Fr(row[0]), Fr(row[1]), c, s))
        for z, m, sg in zip(d['T'], d['m'], d['signs']):
            c, s = unit_from_m(sg * Fr(m))
            sq.append(Sq(Fr(z[0]), Fr(z[1]), c, s))
        req(len(sq) == 16 and admissible(sq, V), 'pack16 admissible at V: ' + nm)
        nw = sum(1 for q in sq if q.w > W1)
        nn = 16 - nw
        dup = list(sq)
        dup[-1] = dup[0]
        req(not admissible(dup, V), 'duplicate control')
        nbox = no_free_disk_certificate(sq, V)
        applies = nw <= 1
        if applies:
            zi = max(range(16), key=lambda i: sq[i].w)
            extra.append(([q for i, q in enumerate(sq) if i != zi], sq[zi]))
        print('  pack16 %-26s admissible at V (own SAT, 120 pairs; duplicate rejected); widths > 21/20: %d,'
              ' narrow: %d; EXACT: no free open disk of radius 1/2 (%d boxes) -> %s'
              % (os.path.basename(nm), nw, nn, nbox,
                 'H16-1/H16W APPLY and their conclusion is CONFIRMED exactly' if applies
                 else 'H16-1/H16W do not apply (>= 2 wide); consistent'))
    return extra


def dist2_sq(q, p):
    """exact squared distance from point p to the closed square q."""
    dx, dy = p[0] - q.x, p[1] - q.y
    a = abs(dx * q.c + dy * q.s) - Fr(1, 2)
    b = abs(-dx * q.s + dy * q.c) - Fr(1, 2)
    a = a if a > 0 else Fr(0)
    b = b if b > 0 else Fr(0)
    return a * a + b * b


def no_free_disk_certificate(sqs, L, maxdepth=14):
    """exact: every p in [1/2, L-1/2]^2 has distance < 1/2 to some square, so no open disk of radius
    1/2 inside [0,L]^2 misses all squares.  A box is closed by one square q with dist(corner, q)^2 < 1/4
    at its four corners (distance to a convex set is convex, so max over the box is at a corner).
    Returns the number of closed boxes; raises if some box cannot be closed at maxdepth."""
    import math
    fl = [(float(q.x), float(q.y), float(q.c), float(q.s)) for q in sqs]

    def fdist(px, py, f):
        x, y, c, s = f
        a = abs((px - x) * c + (py - y) * s) - 0.5
        b = abs(-(px - x) * s + (py - y) * c) - 0.5
        return math.hypot(max(a, 0), max(b, 0))
    stack = [(Fr(1, 2), L - Fr(1, 2), Fr(1, 2), L - Fr(1, 2), 0)]
    nbox = 0
    while stack:
        x0, x1, y0, y1, dep = stack.pop()
        cx, cy = float(x0 + x1) / 2, float(y0 + y1) / 2
        order = sorted(range(len(sqs)), key=lambda i: fdist(cx, cy, fl[i]))[:3]
        done = False
        for i in order:
            q = sqs[i]
            if all(dist2_sq(q, (a, b)) < Fr(1, 4) for a in (x0, x1) for b in (y0, y1)):
                done = True
                break
        if done:
            nbox += 1
            continue
        req(dep < maxdepth, 'no-free-disk certificate failed near (%.4f, %.4f)' % (cx, cy))
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        stack += [(x0, xm, y0, ym, dep + 1), (xm, x1, y0, ym, dep + 1),
                  (x0, xm, ym, y1, dep + 1), (xm, x1, ym, y1, dep + 1)]
    return nbox


# ------------------------------------------------------------------ [B] random 15 narrow + Z
class Grid:
    def __init__(self, L, w1, widen=Fr(0)):
        self.L = L
        self.A = w1 - (w1 * w1 - 1) / 2
        self.ell = 1 + w1 - w1 * w1
        self.T = [(L - self.A - (3 - k) * self.ell, self.A + k * self.ell) for k in range(4)]
        self.Al = [(L - 4 + k - widen, Fr(k + 1) + widen) for k in range(4)]
        self.delta = 2 * self.A + 3 * self.ell - L
        a1 = self.T[0][0]
        NS, NL = 16, 64
        self.sT = [a1 + Fr(2 * i + 1, 2 * NS) * self.delta for i in range(NS)]
        lo, hi = self.Al[0]
        self.sA = [lo + Fr(2 * j + 1, 2 * NS) * (hi - lo) for j in range(NS)]
        self.sL = [a1 + Fr(2 * i + 1, 2 * NL) * self.delta for i in range(NL)]
        self.Orng = {'T': self.T[0], 'A': self.Al[0]}


def rand_config(rng, L):
    """four rows (or columns) of four squares, each row an independent 1-D packing; one square Z
    of arbitrary orientation, fifteen narrow squares with |m| <= 0.99 h1 (width <= 21/20)."""
    def rm(lo, hi, den=10 ** 5):
        return Fr(rng.randint(int(lo * den), int(hi * den)), den)
    zrow, zcol = rng.randrange(4), rng.randrange(4)
    mz = rm(-0.414, 0.414)
    ms = [[rm(-0.99 * float(H1), 0.99 * float(H1)) for _ in range(4)] for _ in range(4)]
    ms[zrow][zcol] = mz
    frames = [[unit_from_m(m) for m in row] for row in ms]
    widths = [[abs(c) + abs(s) for (c, s) in row] for row in frames]
    rowh = [max(r) for r in widths]
    slack = L - sum(rowh)
    req(slack >= 0, 'row heights')
    # random vertical gaps
    cuts = sorted(rm(0, float(slack)) for _ in range(4))
    gaps = [cuts[0]] + [cuts[i + 1] - cuts[i] for i in range(3)]
    sqs, y0 = [], Fr(0)
    Z = None
    for r in range(4):
        y0 += gaps[r]
        sl = L - sum(widths[r])
        req(sl >= 0, 'row width')
        cx = sorted(rm(0, float(sl)) for _ in range(4))
        xg = [cx[0]] + [cx[i + 1] - cx[i] for i in range(3)]
        x0 = Fr(0)
        for k in range(4):
            x0 += xg[k]
            w = widths[r][k]
            yc = y0 + rowh[r] / 2 + rm(-float(rowh[r] - w) / 2, float(rowh[r] - w) / 2)
            q = Sq(x0 + w / 2, yc, *frames[r][k])
            x0 += w
            if (r, k) == (zrow, zcol):
                Z = q
            else:
                sqs.append(q)
        y0 += rowh[r]
    if rng.random() < 0.5:  # transpose: columns instead of rows (reflection x <-> y)
        sqs = [Sq(q.y, q.x, q.c, -q.s) for q in sqs]
        Z = Sq(Z.y, Z.x, Z.c, -Z.s)
    return sqs, Z


def part_b(nconf, rng, extra=()):
    L = V
    G = Grid(L, W1)
    stats = dict(conf=0, P=0, W=0, CL=0, FLL=0, EN=0)
    for it in range(nconf + len(extra)):
        N, Z = extra[it] if it < len(extra) else rand_config(rng, L)
        if it < len(extra):
            print('[B] actual pack16 configuration with 15 narrow squares + Z (width %.5f) tested first' % float(Z.w))
        req(admissible(N + [Z], L), 'random config admissible')
        req(all(q.w <= W1 for q in N), 'narrow')
        stats['conf'] += 1
        # Lemma P on random tight/loose quadruples of both families
        for _ in range(4):
            sig = sorted(rng.sample(G.sT, 4), reverse=True)
            rho = sorted(rng.sample(G.sA, 4), reverse=True)
            xs = [sig[k] + k * G.ell for k in range(4)]
            ys = [rho[k] + k for k in range(4)]
            for fam in (0, 1):
                pts = [(x, y) for x in xs for y in ys] if fam == 0 else [(y, x) for x in xs for y in ys]
                for q in N:
                    req(any(q.contains_open(p) for p in pts), 'Lemma P fails')
                stats['P'] += 1
            # Lemma W (ii): each window contains an entry of the tight quadruple
            for q in N:
                l_w = 1 + q.w - q.w * q.w
                req(any(abs(x - q.x) < l_w / 2 for x in xs), 'window')
            stats['W'] += 1
        # CL with O = int Z: boxes of sample offsets, labels lambda, partner mu
        for fam in (0, 1):
            o1 = G.sT if fam == 0 else G.sA
            o2 = G.sA if fam == 0 else G.sT
            u1 = G.ell if fam == 0 else Fr(1)
            u2 = Fr(1) if fam == 0 else G.ell
            r1 = G.Orng['T'] if fam == 0 else G.Orng['A']
            r2 = G.Orng['A'] if fam == 0 else G.Orng['T']
            for k in range(4):
                for m in range(4):
                    for _ in range(6):
                        i0, i1 = sorted(rng.sample(range(16), 2))
                        j0, j1 = sorted(rng.sample(range(16), 2))
                        corners = [(o1[i] + k * u1, o2[j] + m * u2) for i in (i0, i1) for j in (j0, j1)]
                        if not all(Z.contains_open(p) for p in corners):
                            continue
                        for k2 in range(4):
                            for m2 in range(4):
                                if (k2, m2) == (k, m):
                                    continue
                                I1 = (o1[i0], o1[i1]) if k2 == k else ((r1[0], o1[i1]) if k2 > k else (o1[i0], r1[1]))
                                I2 = (o2[j0], o2[j1]) if m2 == m else ((r2[0], o2[j1]) if m2 > m else (o2[j0], r2[1]))
                                rect = (I1[0] + k2 * u1, I1[1] + k2 * u1, I2[0] + m2 * u2, I2[1] + m2 * u2)
                                pts = [(rect[a], rect[2 + b]) for a in (0, 1) for b in (0, 1)]
                                pts.append(((rect[0] + rect[1]) / 2, (rect[2] + rect[3]) / 2))
                                hosts = [q for q in N if all(q.contains_closed(p) for p in pts)]
                                req(len(hosts) == 1, 'Lemma CL fails (%d hosts)' % len(hosts))
                                h = hosts[0]
                                # Lemma EN at the true orientation of the host, all corner pairs
                                for P in pts[:4]:
                                    for Pp in pts[:4]:
                                        a = P[0] * h.c + P[1] * h.s
                                        b = -Pp[0] * h.s + Pp[1] * h.c
                                        qq = (a * h.c - b * h.s, a * h.s + b * h.c)
                                        req(h.contains_closed(qq) and not Z.contains_open(qq), 'Lemma EN')
                                stats['EN'] += 1
                                stats['CL'] += 1
        # FLL with Z's chords (vertical and horizontal tight lines)
        for ori in (0, 1):
            ZZ = Z if ori == 0 else Sq(Z.y, Z.x, Z.c, -Z.s)
            NN = N if ori == 0 else [Sq(q.y, q.x, q.c, -q.s) for q in N]
            for k0 in range(4):
                for i0 in range(0, 64, 3):
                    xi0 = G.sL[i0] + k0 * G.ell
                    ch = ZZ.vchord(xi0)
                    if ch is None:
                        continue
                    forced = (ch[1] - ch[0] > L - 4) or any(ch[0] < b and a < ch[1] for (a, b) in G.Al)
                    if not forced:
                        continue
                    for k in range(4):
                        if k == k0:
                            continue
                        off = (G.T[0][0], G.sL[i0]) if k > k0 else (G.sL[i0], G.T[0][1])
                        I = (off[0] + k * G.ell, off[1] + k * G.ell)
                        for m in range(4):
                            Am = G.Al[m]
                            pts = [(I[a], Am[b]) for a in (0, 1) for b in (0, 1)]
                            pts.append(((I[0] + I[1]) / 2, (Am[0] + Am[1]) / 2))
                            hosts = [q for q in NN if all(q.contains_closed(p) for p in pts)]
                            req(len(hosts) == 1, 'Lemma FLL fails')
                            stats['FLL'] += 1
    print('[B] %d exact 15-narrow + Z configurations at L = V (%d actual pack16 + random): Lemma P %d quadruple checks, W %d,'
          ' CL %d rectangles (each in exactly one narrow square), EN %d, FLL %d rectangles; all hold'
          % (stats['conf'], len(extra), stats['P'], stats['W'], stats['CL'], stats['EN'], stats['FLL']))
    req(stats['CL'] > 0 and stats['FLL'] > 0, 'controls exercised CL and FLL')
    return stats


def part_b_mutation(nconf, rng):
    """widen the loose sets by 3/100: Lemma P / CL / FLL checks must fail on some configuration."""
    L = V
    G = Grid(L, W1, widen=Fr(3, 100))
    det = 0
    for it in range(nconf):
        N, Z = rand_config(rng, L)
        bad = False
        for _ in range(20):
            sig = sorted(rng.sample(G.sT, 4), reverse=True)
            rho = sorted(rng.sample(G.sA, 4), reverse=True)
            xs = [sig[k] + k * G.ell for k in range(4)]
            ys = [rho[k] + k for k in range(4)]
            # widened loose samples may be non-increasing gaps > 1 (not loose); Lemma P may fail
            for fam in (0, 1):
                pts = [(x, y) for x in xs for y in ys] if fam == 0 else [(y, x) for x in xs for y in ys]
                if not all(any(q.contains_open(p) for p in pts) for q in N):
                    bad = True
        # FLL with widened A_m
        for k0 in range(4):
            for i0 in range(0, 64, 3):
                xi0 = G.sL[i0] + k0 * G.ell
                ch = Z.vchord(xi0)
                if ch is None:
                    continue
                if not ((ch[1] - ch[0] > L - 4) or any(ch[0] < b and a < ch[1] for (a, b) in G.Al)):
                    continue
                for k in range(4):
                    if k == k0:
                        continue
                    off = (G.T[0][0], G.sL[i0]) if k > k0 else (G.sL[i0], G.T[0][1])
                    I = (off[0] + k * G.ell, off[1] + k * G.ell)
                    for m in range(4):
                        pts = [(I[a], G.Al[m][b]) for a in (0, 1) for b in (0, 1)]
                        if not any(all(q.contains_closed(p) for p in pts) for q in N):
                            bad = True
        det += bad
    print('[B-mutation] loose sets widened by 3/100: violation detected in %d of %d configurations' % (det, nconf))
    req(det >= 1, 'mutation not detected')


def part_c():
    """method-limit relaxation witness (A) of H16W_results.tex, re-derived exactly with own code:
    15 axis squares + TWO disjoint free open disks of radius 1/2 at L = 467/100 < U < V."""
    L = Fr(467, 100)
    g = Fr(67, 100)
    iv = [Fr(0), Fr(1), 2 + g, 3 + g]
    sq = [Sq(a + Fr(1, 2), b + Fr(1, 2), Fr(1), Fr(0)) for a in iv for b in iv if not (a == 1 and b == 1)]
    req(len(sq) == 15 and admissible(sq, L), 'witness A squares')
    d1 = (Fr(3, 2), Fr(3, 2))
    d2 = (2 + Fr(259, 1250), 2 + Fr(259, 1250))
    for d in (d1, d2):
        req(Fr(1, 2) <= d[0] <= L - Fr(1, 2) and Fr(1, 2) <= d[1] <= L - Fr(1, 2), 'disk in container')
        req(all(dist2_sq(q, d) >= Fr(1, 4) for q in sq), 'disk free')
    req((d1[0] - d2[0]) ** 2 + (d1[1] - d2[1]) ** 2 >= 1, 'disks disjoint')
    m = min(dist2_sq(q, d2) for q in sq)
    print('[C] method-limit witness (A), exact: 15 axis squares + 2 disjoint free open unit-diameter disks at'
          ' L = 467/100 < U (min dist^2 of disk 2 to a square = %s >= 1/4). RELAXATION, not a packing:'
          ' replacing Z by its inscribed disk cannot prove H16W, so the certificate must use Z\'s full body'
          ' (it does: Zs tests, OQ, K).' % m)


def main():
    nconf = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    extra = part_a()
    rng = random.Random(24092026)
    part_b(nconf, rng, extra)
    part_b_mutation(10, rng)
    part_c()
    print('OWN CONTROLS PASS')


if __name__ == '__main__':
    main()
