#!/usr/bin/env python3
"""ext461-indep item 2: adversarial degeneracy tests for EXT461 (exact, stdlib).

All charges are LOGICAL charges of closed cores evaluated directly in the
physical frame over all 8,988 sites and 2,008 triples (indep_sweep.direct_charge,
this worker's code).  Tests:

 T1 domain boundary: corners, edge midpoints, random edge points and exact
    crossings of domain edges with capture-square edge lines;
 T2 sites exactly on core edges and core corners;
 T3 argmin-cell closure: its corners/edge midpoints (arrangement vertices) and
    pair-rectangle corners of triples (two triple sites on the core boundary);
 T4 orientation folding end to end: rational parent orientations over the whole
    circle (0, pi/2, pi, 3pi/2, near pi/4 both sides, catalogue boundaries,
    random), parent centres on the legal boundary (touching one or two walls)
    and random; fold by the explicit D4 map, pick the row(s), unfold, and check
    strict core-in-parent, folded centre in D_k, D4 charge invariance, >= Gamma;
 T5 touching parents: edge-to-edge and vertex-to-edge contacts; closed cores
    strictly separated (exact separating axis);
 T6 checker sensitivity (mutation): lowering one site-orbit weight or one
    triple-orbit weight captured at the row-6237 argmin cell must lower the
    computed minimum below Gamma by at least the predicted amount.
 USC: at every degenerate point c we also check captured(c) contains
    captured(c + eps d) for 8 directions d (eps below the least nonzero slack),
    and charge(c) >= charge(c + eps d) >= row minimum when c+eps d is in int D.
"""
import argparse
import json
import random
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import indep_sweep as IS  # noqa: E402  (this worker's own code)

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def captured_set(X, Y, B, C, S, R, D, N, sites):
    """Exact closed capture set, least nonzero slack (physical units) and the
    number of sites exactly on the core boundary.  Integer arithmetic:
    K = lcm(2D, den X, den Y); m = K*R*max(|u|,|v|); captured iff
    2*den(B)*m <= K*R*num(B); slack = (K R num(B) - 2 den(B) m)/(2 den(B) K R)."""
    from math import lcm
    K = lcm(2 * D, X.denominator, Y.denominator)
    xc, yc = X.numerator * (K // X.denominator), Y.numerator * (K // Y.denominator)
    f = K // (2 * D)
    lim = K * R * B.numerator
    dd = 2 * B.denominator
    out = set()
    least = None
    onb = 0
    for idx, (x, y) in enumerate(sites):
        dx = (2 * x - N) * f - xc
        dy = (2 * y - N) * f - yc
        u = abs(C * dx + S * dy)
        v = abs(-S * dx + C * dy)
        num = lim - dd * (u if u > v else v)
        if num >= 0:
            out.add(idx)
        if num == 0:
            onb += 1
        else:
            a = -num if num < 0 else num
            if least is None or a < least:
                least = a
    slack = Fr(least, dd * K * R) if least is not None else None
    return out, slack, onb


def charge_of(capset, w, triples, tw):
    tot = sum(w[i] for i in capset)
    for g, wt in zip(triples, tw):
        if (g[0] in capset) + (g[1] in capset) + (g[2] in capset) >= 2:
            tot += wt
    return tot


class Ctx:
    def __init__(self, cert):
        (self.raw, self.c, self.D, self.N, self.L, self.A, self.sites, self.w,
         self.triples, self.tw) = cert
        self.Gamma = self.c['minimum_units']

    def charge(self, X, Y, B, C, S, R):
        return IS.direct_charge(X, Y, B, C, S, R, self.D, self.N, self.sites,
                                self.w, self.triples, self.tw)


def usc_test(ctx, k, X, Y, rowmin, stats, label):
    """Degenerate point (X,Y) in closed D_k: charge >= Gamma and the USC relation."""
    a, b, t, B, C, S, R, H = IS.row_params(ctx.c['entries'][k], ctx.L, ctx.A)
    assert abs(X) <= H and abs(Y) <= H, label
    cap, slack, onb = captured_set(X, Y, B, C, S, R, ctx.D, ctx.N, ctx.sites)
    ch = charge_of(cap, ctx.w, ctx.triples, ctx.tw)
    stats['points'] += 1
    stats['boundary_contacts'] += onb
    if ch < ctx.Gamma:
        stats['fail'].append((label, k, 'charge<Gamma', ch))
    if ch < rowmin:
        stats['fail'].append((label, k, 'charge<rowmin', ch))
    stats['min_charge'] = min(stats.get('min_charge', ch), ch)
    eps = slack / 4 if slack else Fr(1, 10 ** 30)
    for dx, dy in DIRS:
        X2, Y2 = X + eps * dx, Y + eps * dy
        cap2, _, _ = captured_set(X2, Y2, B, C, S, R, ctx.D, ctx.N, ctx.sites)
        stats['neighbours'] += 1
        if not cap2 <= cap:
            stats['fail'].append((label, k, 'USC set inclusion', (dx, dy)))
        ch2 = charge_of(cap2, ctx.w, ctx.triples, ctx.tw)
        if ch2 > ch:
            stats['fail'].append((label, k, 'USC charge', (dx, dy)))
        if abs(X2) < H and abs(Y2) < H and ch2 < rowmin:
            stats['fail'].append((label, k, 'interior nbr < rowmin', ch2))
    return ch


def site_frame(ctx, i, C, S, R):
    x, y = ctx.sites[i]
    X = Fr(2 * x - ctx.N, 2 * ctx.D)
    Y = Fr(2 * y - ctx.N, 2 * ctx.D)
    return (C * X + S * Y) / R, (-S * X + C * Y) / R


def to_phys(al, be, C, S, R):
    return (C * al - S * be) / R, (S * al + C * be) / R


def argmin_cell(ctx, k):
    """Re-run the frozen sweep for row k and capture the exact argmin cell."""
    rec = []
    orig = IS.interior_point

    def spy(c2, j, i):
        rec.append((c2, j, i))
        return orig(c2, j, i)
    IS.interior_point = spy
    try:
        res = IS.check_row(k, (ctx.raw, ctx.c, ctx.D, ctx.N, ctx.L, ctx.A, ctx.sites,
                               ctx.w, ctx.triples, ctx.tw), random.Random(1), 0)
    finally:
        IS.interior_point = orig
    c2, j, i = rec[0]
    xs, ys, M = c2[11], c2[12], c2[8]
    return res, (Fr(xs[i], M), Fr(xs[i + 1], M), Fr(ys[j], M), Fr(ys[j + 1], M))


def T1_T2_T3(ctx, rows, rng, stats, per_edge=12):
    for k in rows:
        res, cell = argmin_cell(ctx, k)
        rowmin = res['min_units']
        a, b, t, B, C, S, R, H = IS.row_params(ctx.c['entries'][k], ctx.L, ctx.A)
        pts = []
        # T1 domain boundary
        for X in (-H, 0, H):
            for Y in (-H, 0, H):
                if abs(X) == H or abs(Y) == H:
                    pts.append(('T1-corner/mid', X, Y))
        for _ in range(per_edge):
            z = Fr(rng.randrange(-10 ** 9, 10 ** 9), 10 ** 9) * H
            side = rng.choice([(H, None), (-H, None), (None, H), (None, -H)])
            pts.append(('T1-edge', side[0] if side[0] is not None else z,
                        side[1] if side[1] is not None else z))
        # exact crossings of domain edges with capture-edge lines of random sites
        n_cross = 0
        while n_cross < per_edge:
            i = rng.randrange(len(ctx.sites))
            al, be = site_frame(ctx, i, C, S, R)
            sgn = rng.choice((-1, 1))
            X0 = rng.choice((H, -H))
            # line alpha_c = al + sgn*B/2  with X = X0:  alpha = (C X + S Y)/R
            if S == 0:
                break
            Y0 = ((al + sgn * B / 2) * R - C * X0) / S
            if abs(Y0) <= H:
                pts.append(('T1-edge-x-event', X0, Y0))
                n_cross += 1
        # T2 sites on core corners / edges (near the argmin cell and random)
        al0 = (cell[0] + cell[1]) / 2
        be0 = (cell[2] + cell[3]) / 2
        near = []
        for i in range(len(ctx.sites)):
            al, be = site_frame(ctx, i, C, S, R)
            if abs(abs(al - al0) - B / 2) < Fr(1, 50) and abs(be - be0) <= B / 2 + Fr(1, 50):
                near.append(i)
            elif abs(abs(be - be0) - B / 2) < Fr(1, 50) and abs(al - al0) <= B / 2 + Fr(1, 50):
                near.append(i)
        rng.shuffle(near)
        cnt = 0
        for i in near + [rng.randrange(len(ctx.sites)) for _ in range(40)]:
            if cnt >= 2 * per_edge:
                break
            al, be = site_frame(ctx, i, C, S, R)
            e1, e2 = rng.choice((-1, 1)), rng.choice((-1, 1))
            if rng.random() < 0.5:     # site at a core corner
                ca, cb = al - e1 * B / 2, be - e2 * B / 2
                tag = 'T2-site-at-corner'
            else:                      # site on a core edge
                ca, cb = al - e1 * B / 2, be - Fr(rng.randrange(-999, 1000), 2000) * B
                tag = 'T2-site-on-edge'
            X, Y = to_phys(ca, cb, C, S, R)
            if abs(X) <= H and abs(Y) <= H:
                pts.append((tag, X, Y))
                cnt += 1
        # T3 argmin-cell closure: corners and edge midpoints (if in closed D)
        a0, a1, b0, b1 = cell
        for ca in (a0, (a0 + a1) / 2, a1):
            for cb in (b0, (b0 + b1) / 2, b1):
                if ca == (a0 + a1) / 2 and cb == (b0 + b1) / 2:
                    continue
                X, Y = to_phys(ca, cb, C, S, R)
                if abs(X) <= H and abs(Y) <= H:
                    pts.append(('T3-argmin-closure', X, Y))
        # T3 triple pair-rectangle corners (two triple sites on the boundary)
        cnt = 0
        order = list(range(len(ctx.triples)))
        rng.shuffle(order)
        for ti in order:
            if cnt >= per_edge:
                break
            g = ctx.triples[ti]
            p1, p2 = rng.sample(list(g), 2)
            a1_, b1_ = site_frame(ctx, p1, C, S, R)
            a2_, b2_ = site_frame(ctx, p2, C, S, R)
            lo_a, hi_a = max(a1_, a2_) - B / 2, min(a1_, a2_) + B / 2
            lo_b, hi_b = max(b1_, b2_) - B / 2, min(b1_, b2_) + B / 2
            if lo_a <= hi_a and lo_b <= hi_b:
                ca = rng.choice((lo_a, hi_a))
                cb = rng.choice((lo_b, hi_b))
                X, Y = to_phys(ca, cb, C, S, R)
                if abs(X) <= H and abs(Y) <= H:
                    pts.append(('T3-triple-pair-corner', X, Y))
                    cnt += 1
        for tag, X, Y in pts:
            stats['by_tag'][tag] = stats['by_tag'].get(tag, 0) + 1
            usc_test(ctx, k, Fr(X), Fr(Y), rowmin, stats, tag)
        stats['rows'].append({'row': k, 'rowmin': rowmin, 'points': len(pts)})
        print('row', k, 'points', len(pts), 'fails', len(stats['fail']), flush=True)


# ------------------------------------------------------------- T4 folding
def rows_for(ctx, u):
    out = []
    for k, row in enumerate(ctx.c['entries']):
        a, b = Fr(row[0]), Fr(row[1])
        if a <= u <= b:
            out.append(k)
        elif a > u:
            break
    return out


def fold(e):
    """Parent edge direction e=(ex,ey) (rational unit).  Returns (swap, d', u')
    where d' is the folded representative direction with angle in [0,pi/4]."""
    ex, ey = e
    reps = [(ex, ey), (-ey, ex), (-ex, -ey), (ey, -ex)]
    d = [r for r in reps if r[0] > 0 and r[1] >= 0]
    assert len(d) == 1
    dx, dy = d[0]
    swap = dy > dx
    if swap:
        dx, dy = dy, dx
    assert dx > dy >= 0
    return swap, (dx, dy), dy / (1 + dx)


def inside_strict(v, c, e, A):
    ex, ey = e
    px, py = v[0] - c[0], v[1] - c[1]
    return abs(ex * px + ey * py) < A / 2 and abs(-ey * px + ex * py) < A / 2


def core_for_parent(ctx, cx, cy, e):
    """Catalogue core(s) for a parent (centre (cx,cy) container-centred, direction e).
    Returns list of (row, core centre, core direction, B, folded data)."""
    swap, dprime, u = fold(e)
    out = []
    for k in rows_for(ctx, u):
        a, b, t, B, C, S, R, H = IS.row_params(ctx.c['entries'][k], ctx.L, ctx.A)
        fx, fy = (cy, cx) if swap else (cx, cy)
        g = (Fr(S, R), Fr(C, R)) if swap else (Fr(C, R), Fr(S, R))
        out.append((k, (cx, cy), g, B, (fx, fy, C, S, R, H, swap)))
    return out


def T4(ctx, rng, stats, n_orient=40, n_pos=3):
    A, L = ctx.A, ctx.L
    taus = [Fr(0), Fr(1, 10 ** 12), Fr(-1, 10 ** 12), Fr(1), Fr(-1), Fr(10 ** 12), Fr(-10 ** 12)]
    s2 = Fr(141421356237309504880168872420969807856967187537694, 10 ** 50)  # ~sqrt2
    for d in (10 ** 6, 10 ** 12, 10 ** 30):
        taus += [(s2 - 1).limit_denominator(d), (s2 + 1).limit_denominator(d),
                 -(s2 - 1).limit_denominator(d), -(s2 + 1).limit_denominator(d)]
    for k in (1, 2, 1000, 3926, 6237, 7843, 7852):
        taus.append(Fr(ctx.c['entries'][k][0]))            # exact row boundary
    taus += [Fr(rng.randrange(-4 * 10 ** 6, 4 * 10 ** 6), 10 ** 6) for _ in range(n_orient)]
    dirs = [((1 - x * x) / (1 + x * x), 2 * x / (1 + x * x)) for x in taus] + [(Fr(-1), Fr(0))]
    for e in dirs:
        w = abs(e[0]) + abs(e[1])
        lo, hi = A * w / 2 - L / 2, L / 2 - A * w / 2   # container-centred legal box
        cands = [(lo, lo), (hi, hi), (lo, hi), (hi, lo), (lo, Fr(0)), (Fr(0), hi)]
        for _ in range(n_pos):
            cands.append((lo + (hi - lo) * Fr(rng.randrange(0, 10 ** 6), 10 ** 6),
                          lo + (hi - lo) * Fr(rng.randrange(0, 10 ** 6), 10 ** 6)))
        for cx, cy in cands:
            cores = core_for_parent(ctx, cx, cy, e)
            if not cores:
                stats['fail'].append(('T4', 'no row', str(e)))
                continue
            for k, cc, g, B, (fx, fy, C, S, R, H, swap) in cores:
                stats['t4_cases'] += 1
                verts = [(cc[0] + s1 * B / 2 * g[0] - s2_ * B / 2 * g[1],
                          cc[1] + s1 * B / 2 * g[1] + s2_ * B / 2 * g[0])
                         for s1 in (-1, 1) for s2_ in (-1, 1)]
                if not all(inside_strict(v, cc, e, A) for v in verts):
                    stats['fail'].append(('T4', k, 'core not strictly inside parent'))
                if not (abs(fx) <= H and abs(fy) <= H):
                    stats['fail'].append(('T4', k, 'folded centre outside D_k'))
                ch_orig = ctx.charge(Fr(cx), Fr(cy), B, int(g[0] * R), int(g[1] * R), R)
                ch_fold = ctx.charge(Fr(fx), Fr(fy), B, C, S, R)
                if ch_orig != ch_fold:
                    stats['fail'].append(('T4', k, 'D4 invariance', ch_orig, ch_fold))
                if ch_orig < ctx.Gamma:
                    stats['fail'].append(('T4', k, 'charge < Gamma', ch_orig))
                stats['t4_min'] = min(stats.get('t4_min', ch_orig), ch_orig)
                stats['t4_swaps'] += int(swap)
                if len(cores) > 1:
                    stats['t4_row_boundary_cases'] += 1


# ------------------------------------------------------------- T5 contacts
def square(c, e, s):
    ex, ey = e
    return [(c[0] + a * s / 2 * ex - b * s / 2 * ey, c[1] + a * s / 2 * ey + b * s / 2 * ex)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def separated(P, Q, strict):
    for poly in (P, Q):
        for m in range(4):
            x1, y1 = poly[m]
            x2, y2 = poly[(m + 1) % 4]
            n = (y2 - y1, x1 - x2)
            pa = [n[0] * x + n[1] * y for x, y in P]
            pb = [n[0] * x + n[1] * y for x, y in Q]
            if strict and (max(pa) < min(pb) or max(pb) < min(pa)):
                return True
            if not strict and (max(pa) <= min(pb) or max(pb) <= min(pa)):
                return True
    return False


def T5(ctx, rng, stats, n=30):
    A = ctx.A
    for _ in range(n):
        x1, x2 = Fr(rng.randrange(-10 ** 6, 10 ** 6), 10 ** 6), Fr(rng.randrange(-10 ** 6, 10 ** 6), 10 ** 6)
        e1 = ((1 - x1 * x1) / (1 + x1 * x1), 2 * x1 / (1 + x1 * x1))
        e2 = ((1 - x2 * x2) / (1 + x2 * x2), 2 * x2 / (1 + x2 * x2))
        c1 = (Fr(0), Fr(0))
        # edge-to-edge: same orientation, translated by A*e1
        cases = [(e1, (c1[0] + A * e1[0], c1[1] + A * e1[1]))]
        # vertex of P2 at the midpoint of P1's edge x' = A/2 (outer side)
        n1 = e1
        mid = (c1[0] + A / 2 * n1[0], c1[1] + A / 2 * n1[1])
        P2 = square((Fr(0), Fr(0)), e2, A)
        vmin = min(P2, key=lambda v: n1[0] * v[0] + n1[1] * v[1])
        cases.append((e2, (mid[0] - vmin[0], mid[1] - vmin[1])))
        for e, c2 in cases:
            P = square(c1, e1, A)
            Q = square(c2, e, A)
            if not separated(P, Q, strict=False):
                stats['fail'].append(('T5', 'parents overlap (construction)'))
                continue
            k1 = core_for_parent(ctx, c1[0], c1[1], e1)[0]
            k2 = core_for_parent(ctx, c2[0], c2[1], e)[0]
            K1 = square(c1, k1[2], k1[3])
            K2 = square(c2, k2[2], k2[3])
            stats['t5_cases'] += 1
            if not separated(K1, K2, strict=True):
                stats['fail'].append(('T5', 'closed cores not strictly separated'))


# ------------------------------------------------------------- T6 mutation
SCRATCH = Path('/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/'
               '28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-indep')


def load_cert_from(c, tag):
    p = SCRATCH / ('mutated_%s.json' % tag)
    p.write_text(json.dumps(c))
    return IS.load_cert(str(p))


def T6(ctx, stats):
    k = 6237
    res, cell = argmin_cell(ctx, k)
    a, b, t, B, C, S, R, H = IS.row_params(ctx.c['entries'][k], ctx.L, ctx.A)
    al0, be0 = (cell[0] + cell[1]) / 2, (cell[2] + cell[3]) / 2
    X, Y = to_phys(al0, be0, C, S, R)       # cell centre (generic: interior of the cell)
    cap, _, _ = captured_set(X, Y, B, C, S, R, ctx.D, ctx.N, ctx.sites)
    base = charge_of(cap, ctx.w, ctx.triples, ctx.tw)
    out = {'row': k, 'base_min': res['min_units'], 'cell_centre_charge': base}
    # M1: lower the weight of one positive orbit with a captured site by delta
    delta = 1000
    orbit_start = 0
    target = None
    for oi, (x, y, wt) in enumerate(ctx.c['point_orbits']):
        size = len(set(IS.d4(x, y, ctx.N)))
        if wt > delta and any(i in cap for i in range(orbit_start, orbit_start + size)):
            target = (oi, orbit_start, size)
            break
        orbit_start += size
    oi, st, size = target
    ncap = sum(1 for i in range(st, st + size) if i in cap)
    c2 = json.loads(ctx.raw)
    c2['point_orbits'][oi][2] -= delta
    c2['budget_units'] -= delta * size
    cert2 = load_cert_from(c2, 'm1')
    r2 = IS.check_row(k, cert2, random.Random(1), 2)
    out['M1'] = {'orbit': oi, 'sites_captured_in_argmin_cell': ncap, 'delta': delta,
                 'predicted_upper': res['min_units'] - delta * ncap, 'computed_min': r2['min_units'],
                 'detected_below_Gamma': r2['min_units'] < ctx.Gamma,
                 'consistent': r2['min_units'] <= res['min_units'] - delta * ncap}
    # M2: lower the weight of one triple orbit counted at the argmin cell
    trow = None
    pos = 0
    for oi2, ent in enumerate(ctx.c['threshold_orbits']):
        grp = ent['triples']
        cnt = sum(1 for g in grp if sum(i in cap for i in g) >= 2)
        if cnt and ent['weight'] > delta:
            trow = (oi2, cnt, len(grp))
            break
        pos += len(grp)
    oi2, cnt, size2 = trow
    c3 = json.loads(ctx.raw)
    c3['threshold_orbits'][oi2]['weight'] -= delta
    c3['budget_units'] -= delta * size2
    cert3 = load_cert_from(c3, 'm2')
    r3 = IS.check_row(k, cert3, random.Random(1), 2)
    out['M2'] = {'triple_orbit': oi2, 'triples_counted_in_argmin_cell': cnt, 'delta': delta,
                 'predicted_upper': res['min_units'] - delta * cnt, 'computed_min': r3['min_units'],
                 'detected_below_Gamma': r3['min_units'] < ctx.Gamma,
                 'consistent': r3['min_units'] <= res['min_units'] - delta * cnt}
    stats['T6'] = out
    for key in ('M1', 'M2'):
        if not (out[key]['detected_below_Gamma'] and out[key]['consistent']):
            stats['fail'].append(('T6', key, 'mutation not detected'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('certificate')
    ap.add_argument('--out', required=True)
    ap.add_argument('--rows', default='0,7852,7843,6237,6512,2474,4305,4581')
    ap.add_argument('--seed', type=int, default=24092026)
    ap.add_argument('--only', default='T1,T4,T5,T6')
    args = ap.parse_args()
    t0 = time.monotonic()
    ctx = Ctx(IS.load_cert(args.certificate))
    rng = random.Random(args.seed)
    stats = {'points': 0, 'neighbours': 0, 'boundary_contacts': 0, 'fail': [], 'rows': [],
             'by_tag': {}, 't4_cases': 0, 't4_swaps': 0, 't4_row_boundary_cases': 0, 't5_cases': 0}
    only = args.only.split(',')
    if 'T1' in only:
        T1_T2_T3(ctx, [int(z) for z in args.rows.split(',')], rng, stats)
    if 'T4' in only:
        T4(ctx, rng, stats)
        print('T4 cases', stats['t4_cases'], 'fails', len(stats['fail']), flush=True)
    if 'T5' in only:
        T5(ctx, rng, stats)
        print('T5 cases', stats['t5_cases'], 'fails', len(stats['fail']), flush=True)
    if 'T6' in only:
        T6(ctx, stats)
        print('T6', stats['T6'], flush=True)
    stats['seconds'] = round(time.monotonic() - t0, 1)
    stats['status'] = 'PASS' if not stats['fail'] else 'FAIL'
    stats['fail'] = [list(map(str, f)) for f in stats['fail']][:50]
    Path(args.out).write_text(json.dumps(stats, indent=1, default=str) + '\n')
    print(stats['status'], 'points', stats['points'], 'neighbours', stats['neighbours'],
          'seconds', stats['seconds'])


if __name__ == '__main__':
    main()
