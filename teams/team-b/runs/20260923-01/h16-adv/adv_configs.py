"""h16-adv: own exact checker for 16+disk configurations and packings, plus negative controls
and a random exact stress test of Lemmas C, D, E of h16/H16.tex.  Does NOT import producer code.

usage (repository root):
  python teams/team-b/runs/20260923-01/h16-adv/adv_configs.py
Expected last line: ADV CONFIGS PASS
"""
import json
import os
import random
from fractions import Fraction as F

V = F(11689, 2500)
W = F(2289, 2000)
W0 = F(5479, 5000)
HALF, QUARTER = F(1, 2), F(1, 4)
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))


def rot(h):
    d = 1 + h * h
    return (1 - h * h) / d, 2 * h / d


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    sq = []
    for e in d['squares']:
        x = F(e.get('x', e.get('cx')))
        y = F(e.get('y', e.get('cy')))
        if 'tau' in e or 'half_angle_tangent' in e:
            c, s = rot(F(e.get('tau', e.get('half_angle_tangent'))))
        else:
            c, s = F(e['cos']), F(e['sin'])
        sq.append((x, y, c, s))
    disk = (F(d['disk']['x']), F(d['disk']['y'])) if 'disk' in d else None
    return F(d.get('L', d.get('V'))), sq, disk


def verts(q):
    x, y, c, s = q
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def width(q):
    return abs(q[2]) + abs(q[3])


def interiors_disjoint(p, q):
    vp, vq = verts(p), verts(q)
    for (_, _, c, s) in (p, q):
        for n in ((c, s), (-s, c)):
            a = [v[0] * n[0] + v[1] * n[1] for v in vp]
            b = [v[0] * n[0] + v[1] * n[1] for v in vq]
            if max(a) <= min(b) or max(b) <= min(a):
                return True
    return False


def dist2_point_square(p, q):
    x, y, c, s = q
    rx, ry = p[0] - x, p[1] - y
    a = abs(rx * c + ry * s) - HALF
    b = abs(-rx * s + ry * c) - HALF
    return max(a, 0) ** 2 + max(b, 0) ** 2


def in_closed(p, q):
    x, y, c, s = q
    rx, ry = p[0] - x, p[1] - y
    return abs(rx * c + ry * s) <= HALF and abs(-rx * s + ry * c) <= HALF


def in_open(p, q):
    x, y, c, s = q
    rx, ry = p[0] - x, p[1] - y
    return abs(rx * c + ry * s) < HALF and abs(-rx * s + ry * c) < HALF


def valid(L, sq, disk=None):
    """exact: unit squares, containment, pairwise disjoint interiors, disk inside and free"""
    for q in sq:
        assert q[2] ** 2 + q[3] ** 2 == 1, 'not a rotation'
        for v in verts(q):
            if not (0 <= v[0] <= L and 0 <= v[1] <= L):
                return False, 'containment'
    for i in range(len(sq)):
        for j in range(i + 1, len(sq)):
            if not interiors_disjoint(sq[i], sq[j]):
                return False, 'overlap %d %d' % (i, j)
    if disk is not None:
        if not (HALF <= disk[0] <= L - HALF and HALF <= disk[1] <= L - HALF):
            return False, 'disk containment'
        m = min(dist2_point_square(disk, q) for q in sq)
        if m < QUARTER:
            return False, 'disk not free'
    return True, 'ok'


# ------------------------------------------------------------------ lemma machinery (own)
def sets(w, L):
    A = w - (w * w - 1) / 2
    l = 1 + w - w * w
    T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in (1, 2, 3, 4)]
    A0 = [(L - 5 + k, F(k)) for k in (1, 2, 3, 4)]
    return A, l, T, A0


def octv(T, A0, k, j):
    (a, b), (al, be) = T[k], A0[k]
    (c, d), (ga, de) = T[j], A0[j]
    return sorted({(x, y) for x in (a, b) for y in (ga, de)} | {(x, y) for x in (al, be) for y in (c, d)})


def lemma_E_points(P, Pp, q):
    _, _, c, s = q
    pu = P[0] * c + P[1] * s
    pv = -Pp[0] * s + Pp[1] * c
    return (pu * c - pv * s, pu * s + pv * c)


def structure(L, sq, w0, A0shift=F(0)):
    """returns the label map (k,j)->square index if Lemma D's conclusion holds, else None"""
    A, l, T, A0 = sets(w0, L)
    if not all(a < b for a, b in T):
        return 'NA'
    A0 = [(a - A0shift, b + A0shift) for a, b in A0]
    lab = {}
    for k in range(4):
        for j in range(4):
            O = octv(T, A0, k, j)
            hits = [n for n, q in enumerate(sq) if all(in_closed(v, q) for v in O)]
            if len(hits) != 1:
                return None
            lab[(k, j)] = hits[0]
            for P in O:
                for Pp in O:
                    if not in_closed(lemma_E_points(P, Pp, sq[hits[0]]), sq[hits[0]]):
                        return None
    if len(set(lab.values())) != 16:
        return None
    return lab


def rand_quad(rng, A, l, L):
    """random rational quadruple x1<..<x4 with x1 < A, x4 > L-A, all gaps < l (a tight quadruple;
    A = l = 1 gives a loose one); every such quadruple has positive probability"""
    def u():
        return F(rng.randrange(1, 10 ** 6), 10 ** 6)
    lo = max(L - A - 3 * l, F(0))
    x1 = lo + (A - lo) * u()
    R = L - A - x1
    g1 = max(F(0), R - 2 * l)
    g1 = g1 + (l - g1) * u()
    g2 = max(F(0), R - g1 - l)
    g2 = g2 + (l - g2) * u()
    g3 = max(F(0), R - g1 - g2)
    g3 = g3 + (l - g3) * u()
    xs = [x1, x1 + g1, x1 + g1 + g2, x1 + g1 + g2 + g3]
    assert xs[0] < A and xs[3] > L - A and all(0 < b - a < l for a, b in zip(xs, xs[1:]))
    return xs


def lemma_C(L, sq, w0, rng, trials):
    A, l, T, A0 = sets(w0, L)
    for _ in range(trials):
        tight = rand_quad(rng, A, l, L)
        loose = rand_quad(rng, F(1), F(1), L)
        for xs, ys in ((tight, loose), (loose, tight)):
            cnt = [0] * len(sq)
            for x in xs:
                for y in ys:
                    h = [n for n, q in enumerate(sq) if in_open((x, y), q)]
                    if len(h) != 1:
                        return False
                    cnt[h[0]] += 1
            if any(c != 1 for c in cnt):
                return False
    return True


# ------------------------------------------------------------------ random valid configurations
def rand_tilt(rng, he):
    D = 10 ** 5
    while True:
        h = F(rng.randrange(-int(he * D), int(he * D) + 1), D)
        if rng.random() < 0.25:
            h = F(0)
        c, s = rot(h)
        if abs(c) + abs(s) <= W0:
            return c, s


def place_row(rng, xlo, xhi, ylo, yhi, tilts):
    """4 squares with disjoint bounding boxes in [xlo,xhi]x[ylo,yhi], left to right, random gaps (often 0)"""
    ws = [abs(c) + abs(s) for c, s in tilts]
    free = (xhi - xlo) - sum(ws)
    assert free >= 0
    cuts = sorted(F(rng.randrange(0, 1001), 1000) * free if rng.random() < 0.7 else (F(0) if rng.random() < 0.5 else free)
                  for _ in range(len(ws)))
    out, x = [], xlo
    prev = F(0)
    for (c, s), w, cu in zip(tilts, ws, cuts):
        x += cu - prev
        prev = cu
        assert yhi - ylo >= w
        r = rng.random()
        yoff = F(0) if r < 0.3 else ((yhi - ylo) - w if r < 0.6 else F(rng.randrange(0, 1001), 1000) * ((yhi - ylo) - w))
        out.append((x + w / 2, ylo + yoff + w / 2, c, s))
        x += w
    return out


def rand_config(rng, he, L):
    kind = rng.choice(['rows', 'cols', 'blocks'])
    sq = []
    if kind in ('rows', 'cols'):
        # band heights >= 1.0958; random band placement
        tilts = [[rand_tilt(rng, he) for _ in range(4)] for _ in range(4)]
        hs = [max(abs(c) + abs(s) for c, s in row) for row in tilts]
        free = L - sum(hs)
        cuts = sorted(F(rng.randrange(0, 1001), 1000) * free for _ in range(4))
        y, prev = F(0), F(0)
        for row, h, cu in zip(tilts, hs, cuts):
            y += cu - prev
            prev = cu
            sq += place_row(rng, F(0), L, y, y + h, row)
            y += h
        if kind == 'cols':
            sq = [(y, x, c, -s) for x, y, c, s in sq]  # reflect in x = y (rotation (c,s) -> (c,-s))
    else:
        H = L / 2
        for bx in (0, 1):
            for by in (0, 1):
                tilts = [[rand_tilt(rng, he) for _ in range(2)] for _ in range(2)]
                hs = [max(abs(c) + abs(s) for c, s in row) for row in tilts]
                free = H - sum(hs)
                g = F(rng.randrange(0, 1001), 1000) * free
                part = []
                part += place_row(rng, F(0), H, g, g + hs[0], tilts[0])
                part += place_row(rng, F(0), H, g + hs[0] + F(rng.randrange(0, 1001), 1000) * (free - g),
                                  g + hs[0] + (free - g) + hs[1], tilts[1])
                if rng.random() < 0.5:
                    part = [(y, x, c, -s) for x, y, c, s in part]
                sq += [(x + bx * H, y + by * H, c, s) for x, y, c, s in part]
    return kind, sq


def chord(h, v):
    """exact length of {y : (v, y) in Q} for the unit square Q centred at 0 with half-angle tangent h"""
    c, s = rot(h)
    lo, hi = None, None
    # |v c + y s| <= 1/2 and |-v s + y c| <= 1/2 (c > 0)
    ivs = [((-HALF + v * s) / c, (HALF + v * s) / c)]
    if s != 0:
        a, b = (-HALF - v * c) / s, (HALF - v * c) / s
        ivs.append((min(a, b), max(a, b)))
    lo = max(i[0] for i in ivs)
    hi = min(i[1] for i in ivs)
    return max(hi - lo, F(0))


def chord_test(rng, n):
    """Lemma A (chord): for |v| < l(w)/2 the chord is >= 1; at |v| = l(w)/2 (tilt != 0) it is exactly 1"""
    for _ in range(n):
        h = F(rng.randrange(-414, 415), 1000)
        c, s = rot(h)
        w = abs(c) + abs(s)
        l = 1 + w - w * w
        v = (l / 2) * F(rng.randrange(-1000, 1001), 1000)
        if abs(v) < l / 2 and chord(h, v) < 1:
            return False
        if h != 0 and chord(h, l / 2) != 1:
            return False
        vv = (l / 2) + F(rng.randrange(1, 1000), 10 ** 6)
        if h != 0 and chord(h, vv) >= 1:   # sharpness: just outside, the chord is < 1
            return False
    return True


def main():
    assert chord_test(random.Random(7), 3000)
    print('Lemma A (chord) exact random test: 3000 rational tilts in (-45, 45) deg: bound holds and is sharp')
    # 1. producer's exported 16+disk controls: valid? L > V? widths <= W?
    cdir = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'h16', 'controls')
    for name in sorted(os.listdir(cdir)):
        if not name.endswith('.json'):
            continue
        L, sq, disk = load(os.path.join(cdir, name))
        ok, why = valid(L, sq, disk)
        mw = max(width(q) for q in sq)
        lab = structure(L, sq, mw)
        dm = min(dist2_point_square(disk, q) for q in sq)
        print('%-32s valid=%s (%s) L=%.8f L>V:%s maxwidth=%.5f <=W:%s  LemmaD/E at own (L,maxwidth): %s  min dist2 disk=%.6f'
              % (name, ok, why, float(L), L > V, float(mw), mw <= W, lab is not None and lab != 'NA', float(dm)))
        assert ok and L > V and mw <= W and lab not in (None, 'NA')
    # 2. cross 16+disk at 4 + 985/1393 and the cross packing (centre square at 45 deg)
    g = F(985, 1393)
    Lc = 4 + g
    sq = [(ox + i + HALF, oy + j + HALF, F(1), F(0)) for ox in (F(0), 2 + g) for oy in (F(0), 2 + g)
          for i in (0, 1) for j in (0, 1)]
    disk = (Lc / 2, Lc / 2)
    ok, why = valid(Lc, sq, disk)
    lab = structure(Lc, sq, F(1))
    print('cross 16+disk at 4+985/1393: valid=%s; Lemma D/E at w0=1: %s; 2g^2-1 = %s > 0' % (ok, lab not in (None, 'NA'), 2 * g * g - 1))
    assert ok and lab not in (None, 'NA')
    # Lemma F: disk centre coordinates avoid every loose set (L-5+k, k)
    assert all(not (Lc - 5 + k < Lc / 2 < k) for k in (1, 2, 3, 4))
    # the cross packing: the same sixteen squares plus a centre square of half-angle tangent 12/29
    c12, s12 = rot(F(12, 29))
    pk = sq + [(Lc / 2, Lc / 2, c12, s12)]
    okp, whyp = valid(Lc, pk)
    print('cross packing (17 squares, centre tau = 12/29) at 4+985/1393: valid=%s (%s); L > V: %s; '
          'squares of width > w0: %d (Corollary M needs L <= V, so no conflict)'
          % (okp, whyp, Lc > V, sum(width(q) > W0 for q in pk)))
    assert okp and Lc > V
    # 3. E1 negative controls: number of squares of width > w0 and > W
    e1 = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json'), encoding='utf-8'))
    ws = sorted((abs(F(q['cos'])) + abs(F(q['sin']))) for q in e1['squares'])
    print('E1 (60-digit data, L=%.9f): widths > w0: %d, > W: %d; smallest width above W: %.6f'
          % (float(F(e1['L'])), sum(w > W0 for w in ws), sum(w > W for w in ws), float(min(w for w in ws if w > W))))
    assert sum(w > W0 for w in ws) >= 2
    print('   E1 widths of the other ten squares: max %.12f' % float(max(w for w in ws if w <= W)))
    for rel in (('teams', 'team-b', 'runs', '20260922-01', 'lp-branch', 'e1_rational_at_V.json'),):
        L, sq, _ = load(os.path.join(ROOT, *rel))
        ok, why = valid(L, sq)
        n0 = sum(width(q) > W0 for q in sq)
        nW = sum(width(q) > W for q in sq)
        print('E1V exact (%s): L=V:%s valid=%s; widths > w0: %d, > W: %d' % (rel[-1], L == V, ok, n0, nW))
        assert ok and L == V and n0 >= 2
    e1v = json.load(open(os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260922-01', 'struct-extremal',
                                      'e1v_certificate.json'), encoding='utf-8'))
    sqv = []
    for e in e1v['squares_E1V']:
        c, s = rot(F(e['half_angle_tangent']))
        sqv.append((F(e['cx']), F(e['cy']), c, s))
    ok, why = valid(V, sqv)
    print('E1V exact (e1v_certificate.json): valid=%s; widths > w0: %d, > W: %d'
          % (ok, sum(width(q) > W0 for q in sqv), sum(width(q) > W for q in sqv)))
    assert ok and sum(width(q) > W0 for q in sqv) >= 2
    # 4. random exact stress test of Lemmas C, D, E at L = V, w0 = 5479/5000 (widths <= w0)
    rng = random.Random(20260923)
    he = F(50581, 1000000)
    kinds = {}
    ntest = 60
    mut_caught = 0
    for t in range(ntest):
        kind, sq = rand_config(rng, he, V)
        ok, why = valid(V, sq)
        assert ok, (kind, why)
        assert all(width(q) <= W0 for q in sq)
        lab = structure(V, sq, W0)
        assert lab not in (None, 'NA'), ('Lemma D/E violated', kind, t)
        assert lemma_C(V, sq, W0, rng, 3), ('Lemma C violated', kind, t)
        if structure(V, sq, W0, A0shift=F(3, 100)) is None:
            mut_caught += 1
        kinds[kind] = kinds.get(kind, 0) + 1
    print('random exact configurations at L=V (widths <= w0, many wall/contact touches): %d %s; Lemmas C, D, E hold on all;'
          ' mutation (loose sets +-0.03) detected in %d/%d' % (ntest, kinds, mut_caught, ntest))
    assert mut_caught > 0
    print('ADV CONFIGS PASS')


if __name__ == '__main__':
    main()
