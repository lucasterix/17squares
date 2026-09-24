#!/usr/bin/env python3
"""xaudit-ext461-indep: own exact per-row minimum of the EXT461 core charge.

Own code of the adversary (standard library only; exact integers; Fractions
only for witnesses).  Nothing imported from the producer or from ext461-indep.

For row k = (a, b, t, B) computes
    m_k = min over c in the closed square D_k = [-H_k, H_k]^2 of Ch_k(c),
Ch_k(c) = logical charge of the closed core (side B, angle 2 atan t, centre c).
By Lemma U (REPORT.txt, own proof) m_k = min over the open arrangement cells
meeting int(D_k).  Algorithm (differs from ext461-indep in axis, data
structure, triple rule and witness construction):
  * sweep along e1 (alpha'): slabs are open alpha'-strips, cells are open
    beta'-intervals;
  * iterative lazy segment tree (range add, range min, argmin descent);
  * triple: on each slab its weight is added on the cells covered by >= 2 of
    its active sites' beta-intervals, computed by an endpoint-count sweep;
  * domain: for each open slab, the beta-projection of int(D) on it is
    (inf lo, sup hi) over the clipped closed slab (ends + kinks); a cell is
    queried iff it meets that open interval (exact integer floor/ceil);
  * witnesses: exact rational point in (open cell) x (int D) by clipping the
    closed cell rectangle with the four half-planes of D (Fractions) and taking
    the vertex average; the charge there is re-evaluated from scratch
    (xcommon.direct_charge, physical frame, all sites and triples).
Usage: xsweep.py CERT OUT.jsonl ROWSPEC [--spots n]
   ROWSPEC: comma list, or a:b (range), or @file (comma list in file)
"""
import json
import random
import sys
import time
from bisect import bisect_left, bisect_right
from fractions import Fraction as Fr
from math import ceil

sys.path.insert(0, __import__('os').path.dirname(__file__))
from xcommon import load, need, row_of, half_domain, direct_charge  # noqa: E402

INF = 1 << 62


class SegTree:
    def __init__(self, n):
        size = 1
        while size < n:
            size *= 2
        self.size = size
        self.h = size.bit_length()
        self.t = [0] * n + [INF] * (size - n)
        self.t = [0] * size + self.t          # leaves at [size, 2 size)
        for p in range(size - 1, 0, -1):
            self.t[p] = min(self.t[2 * p], self.t[2 * p + 1])
        self.d = [0] * size

    def _build(self, p):
        t, d = self.t, self.d
        while p > 1:
            p >>= 1
            a, b = t[2 * p], t[2 * p + 1]
            t[p] = (a if a < b else b) + d[p]

    def _push(self, p):
        t, d, size = self.t, self.d, self.size
        for s in range(self.h, 0, -1):
            i = p >> s
            if i and d[i]:
                v = d[i]
                for ch in (2 * i, 2 * i + 1):
                    t[ch] += v
                    if ch < size:
                        d[ch] += v
                d[i] = 0

    def add(self, l, r, v):
        if l >= r or not v:
            return
        t, d, size = self.t, self.d, self.size
        l += size
        r += size
        l0, r0 = l, r
        while l < r:
            if l & 1:
                t[l] += v
                if l < size:
                    d[l] += v
                l += 1
            if r & 1:
                r -= 1
                t[r] += v
                if r < size:
                    d[r] += v
            l >>= 1
            r >>= 1
        self._build(l0)
        self._build(r0 - 1)

    def qmin(self, l, r):
        """(min, leftmost argmin) over [l, r)."""
        t, d, size = self.t, self.d, self.size
        l += size
        r += size
        self._push(l)
        self._push(r - 1)
        left, right = [], []
        while l < r:
            if l & 1:
                left.append(l)
                l += 1
            if r & 1:
                r -= 1
                right.append(r)
            l >>= 1
            r >>= 1
        nodes = left + right[::-1]
        best = min(t[p] for p in nodes)
        return best, nodes

    def locate(self, nodes, best):
        t, d, size = self.t, self.d, self.size
        p = next(p for p in nodes if t[p] == best)
        while p < size:
            if d[p]:
                v = d[p]
                for ch in (2 * p, 2 * p + 1):
                    t[ch] += v
                    if ch < size:
                        d[ch] += v
                d[p] = 0
            p = 2 * p if t[2 * p] == best else 2 * p + 1
            need(t[p] == best, 'locate')
        return p - size


def fl(n, d):
    return n // d


def ce(n, d):
    return -((-n) // d)


def check_row(cert, k, rng, nspots):
    T0 = time.monotonic()
    a, b, t, B, C, S, R = row_of(cert, k)
    need(C > 0 and S > 0, 'row %d: C,S > 0 assumed' % k)
    D, N = cert['D'], cert['N']
    H = half_domain(cert, k)
    dB = B.denominator
    hh = B.numerator * R * D          # = M*B/2 with M = 2*D*R*dB
    M = 2 * D * R * dB
    G = H * M * R                     # |C a' - S b'| <= G, |S a' + C b'| <= G
    Gn, Gd = G.numerator, G.denominator
    R2 = R * R
    ext = ceil(G * (C + S) / R2) + 1  # |a'|,|b'| < ext on D
    sites, w, triples, tw = cert['sites'], cert['w'], cert['triples'], cert['tw']
    used = [wt > 0 for wt in w]
    for g, wt in zip(triples, tw):
        if wt > 0:
            for i in g:
                used[i] = True
    idx = [i for i in range(len(sites)) if used[i]]
    al, be = {}, {}
    for i in idx:
        x, y = sites[i]
        X2, Y2 = 2 * x - N, 2 * y - N
        al[i] = (C * X2 + S * Y2) * dB
        be[i] = (C * Y2 - S * X2) * dB
    xs = sorted({al[i] - hh for i in idx} | {al[i] + hh for i in idx} | {-ext, ext})
    ys = sorted({be[i] - hh for i in idx} | {be[i] + hh for i in idx} | {-ext, ext})
    need(xs[0] <= -ext and xs[-1] >= ext and ys[0] <= -ext and ys[-1] >= ext, 'sentinels')
    yi = {v: j for j, v in enumerate(ys)}
    xi = {v: j for j, v in enumerate(xs)}
    ncell = len(ys) - 1
    brng = {i: (yi[be[i] - hh], yi[be[i] + hh]) for i in idx}
    on = [[] for _ in xs]
    off = [[] for _ in xs]
    for i in idx:
        on[xi[al[i] - hh]].append(i)
        off[xi[al[i] + hh]].append(i)
    tris_of = {}
    for ti, (g, wt) in enumerate(zip(triples, tw)):
        if wt > 0:
            for i in set(g):
                tris_of.setdefault(i, []).append(ti)
    active = set()
    cur = {}
    tree = SegTree(ncell)

    def two_cover(ti):
        ev = []
        for i in triples[ti]:
            if i in active:
                l, r = brng[i]
                ev.append((l, 1))
                ev.append((r, -1))
        if len(ev) < 4:
            return ()
        ev.sort()
        out = []
        cnt = 0
        start = None
        j = 0
        while j < len(ev):
            p = ev[j][0]
            while j < len(ev) and ev[j][0] == p:
                cnt += ev[j][1]
                j += 1
            if cnt >= 2 and start is None:
                start = p
            elif cnt < 2 and start is not None:
                if p > start:
                    out.append((start, p))
                start = None
        return tuple(out)

    amin_n, amax_n, a_d = -Gn * (C + S), Gn * (C + S), Gd * R2   # alpha extent of D
    kinks = [(Gn * (C - S), Gd * R2), (Gn * (S - C), Gd * R2)]

    def lo_hi(an, ad):
        # lo(a) = max((C a - G)/S, (-G - S a)/C); hi(a) = min((C a + G)/S, (G - S a)/C)
        l1 = fl(C * an * Gd - Gn * ad, S * Gd * ad)
        l2 = fl(-Gn * ad - S * an * Gd, C * Gd * ad)
        h1 = ce(C * an * Gd + Gn * ad, S * Gd * ad)
        h2 = ce(Gn * ad - S * an * Gd, C * Gd * ad)
        return max(l1, l2), min(h1, h2)

    best = None
    bestloc = None
    nslab = 0
    ncells = 0
    spots = []
    pspot = nspots * 3.0 / max(1, len(xs))
    for i in range(len(xs) - 1):
        touched = set()
        for s in off[i]:
            active.discard(s)
            if w[s]:
                tree.add(brng[s][0], brng[s][1], -w[s])
            touched.update(tris_of.get(s, ()))
        for s in on[i]:
            active.add(s)
            if w[s]:
                tree.add(brng[s][0], brng[s][1], w[s])
            touched.update(tris_of.get(s, ()))
        for ti in touched:
            new = two_cover(ti)
            old = cur.get(ti, ())
            if new != old:
                wt = tw[ti]
                for l, r in old:
                    tree.add(l, r, -wt)
                for l, r in new:
                    tree.add(l, r, wt)
                cur[ti] = new
        x0, x1 = xs[i], xs[i + 1]
        if not (x1 * a_d > amin_n and x0 * a_d < amax_n):
            continue
        pts = [(amin_n, a_d) if x0 * a_d < amin_n else (x0, 1),
               (amax_n, a_d) if x1 * a_d > amax_n else (x1, 1)]
        for kn, kd in kinks:
            if pts[0][0] * kd < kn * pts[0][1] and kn * pts[1][1] < pts[1][0] * kd:
                pts.append((kn, kd))
        LO = HI = None
        for an, ad in pts:
            l, h = lo_hi(an, ad)
            LO = l if LO is None or l < LO else LO
            HI = h if HI is None or h > HI else HI
        jlo = bisect_right(ys, LO) - 1       # first cell with ys[j+1] > LO
        jhi = bisect_left(ys, HI)            # cells j < jhi have ys[j] < HI
        need(0 <= jlo < jhi <= ncell, 'cell range')
        nslab += 1
        ncells += jhi - jlo
        m, nodes = tree.qmin(jlo, jhi)
        if best is None or m < best:
            best = m
            bestloc = (i, tree.locate(nodes, m))
        if len(spots) < nspots and rng.random() < pspot:
            j = rng.randrange(jlo, jhi)
            v, nd = tree.qmin(j, j + 1)
            spots.append((i, j, v))
    tsweep = time.monotonic() - T0
    wit = []
    for tag, (i, j, v) in [('argmin', (bestloc[0], bestloc[1], best))] + [('spot', s) for s in spots]:
        pt = cell_point(xs[i], xs[i + 1], ys[j], ys[j + 1], C, S, G)
        if pt is None:
            wit.append((tag, v, None))
            continue
        al_, be_ = pt
        X = (C * al_ - S * be_) / (R * M)
        Y = (S * al_ + C * be_) / (R * M)
        need(abs(X) < H and abs(Y) < H, 'witness in int D')
        wit.append((tag, v, direct_charge(cert, B, C, S, R, X, Y)))
    return {'row': k, 'min': best, 'argmin_direct': wit[0][2],
            'witness_ok': all(d == v for _, v, d in wit), 'n_witness': len(wit),
            'n_located': sum(1 for _, _, d in wit if d is not None),
            'slabs': nslab, 'cells': ncells, 'sweep_s': round(tsweep, 2),
            's': round(time.monotonic() - T0, 2), 'sha': cert['sha'][:16]}


def cell_point(x0, x1, y0, y1, C, S, G):
    """Exact point in the open rectangle (x0,x1)x(y0,y1) with |C a - S b| < G and
    |S a + C b| < G, or None if their intersection is empty (Sutherland-Hodgman
    clipping of the closed rectangle; the vertex average of a polygon of
    positive area is an interior point)."""
    poly = [(Fr(x0), Fr(y0)), (Fr(x1), Fr(y0)), (Fr(x1), Fr(y1)), (Fr(x0), Fr(y1))]
    for (p, q, r) in ((C, -S, G), (-C, S, G), (S, C, G), (-S, -C, G)):   # p a + q b <= r
        out = []
        n = len(poly)
        for k in range(n):
            P, Q = poly[k], poly[(k + 1) % n]
            fP = p * P[0] + q * P[1] - r
            fQ = p * Q[0] + q * Q[1] - r
            if fP <= 0:
                out.append(P)
            if (fP < 0 < fQ) or (fQ < 0 < fP):
                lam = fP / (fP - fQ)
                out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
        poly = out
        if len(poly) < 3:
            return None
    # positive area?
    area2 = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1]
                for k in range(len(poly)))
    if area2 == 0:
        return None
    n = len(poly)
    return (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)


def parse_rows(spec, n):
    if spec.startswith('@'):
        spec = open(spec[1:]).read().strip()
    if ':' in spec:
        lo, hi = spec.split(':')
        return list(range(int(lo), int(hi)))
    return [int(z) for z in spec.split(',') if z.strip()]


def main():
    cert = load(sys.argv[1])
    out = sys.argv[2]
    rows = parse_rows(sys.argv[3], len(cert['c']['entries']))
    nspots = 2
    if '--spots' in sys.argv:
        nspots = int(sys.argv[sys.argv.index('--spots') + 1])
    done = set()
    try:
        for line in open(out):
            done.add(json.loads(line)['row'])
    except FileNotFoundError:
        pass
    with open(out, 'a') as fh:
        for k in rows:
            if k in done:
                continue
            res = check_row(cert, k, random.Random(7919 * k + 17), nspots)
            fh.write(json.dumps(res) + '\n')
            fh.flush()
            print(k, res['min'], res['argmin_direct'] == res['min'], res['witness_ok'], res['s'], flush=True)


if __name__ == '__main__':
    main()
