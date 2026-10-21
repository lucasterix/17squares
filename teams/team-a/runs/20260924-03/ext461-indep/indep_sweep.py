#!/usr/bin/env python3
"""ext461-indep: independently written exact check of the EXT461 core-charge minimum.

Team A, run 20260924-03, worker ext461-indep.  Python standard library only;
all pass/fail decisions use exact integers (Fractions only for rare rational
points).  No code of the producer (Kleddamag 17-squares-certified-bound,
a499e2c7) is imported; only the certificate JSON is read.

Object checked, for one catalogue row k = (a, b, t, B):
    m_k = min over centres c in the closed legal-centre square D_k of C_k(c),
where C_k(c) is the LOGICAL charge of the closed core of side B, orientation
theta = 2 atan t, centred at c: point weights of captured sites plus the weight
of every triple with at least two captured sites.  The minimum over the closed
square equals the minimum over the open arrangement cells meeting int(D_k)
(charge is upper semicontinuous and piecewise constant; see REPORT.md), and
that is what is computed here.

Algorithm (deliberately different from the producer's):
  * frame: core axes e1 = (cos th, sin th), e2 = (-sin th, cos th); scaled
    integer coordinates alpha', beta';
  * sweep along e2 (beta'): slabs are open beta'-strips, the column is the
    list of open alpha'-cells;   [producer: sweep along e1]
  * two-of-three charge: on each slab the triple contributes its weight on the
    UNION of the alpha'-intervals of its active pairs, recomputed whenever one
    of its sites changes activity (positive disjoint intervals; no signed
    inclusion-exclusion);   [producer: signed rectangles ij+ik+jk-2ijk]
  * domain: exact projection of int(D) cut by the open slab, from floor/ceil of
    the piecewise-linear boundary at the (clipped) slab ends and at the two
    boundary kinks; only cells meeting int(D) are queried;
    [producer: bounding box of the polygon section in each slab]
  * range add / range min: square-root block decomposition;
    [producer: recursive lazy segment tree]
  * witnesses: the argmin cell and random cells are re-evaluated from scratch
    in the PHYSICAL frame by logical membership of ALL sites and triples.

Usage:
  python3 indep_sweep.py CERT --rows 0,6237,... --out OUT.jsonl [--spot 8] [--seed 1]
  python3 indep_sweep.py CERT --range 0 7853 --out OUT.jsonl   (resumable)
"""
import argparse
import hashlib
import json
import random
import time
from bisect import bisect_left, bisect_right
from fractions import Fraction as Fr
from math import ceil, lcm
from operator import add


def need(ok, msg):
    if not ok:
        raise SystemExit('FAIL: ' + msg)


# ----------------------------------------------------------------- certificate
def d4(x, y, N):
    """The eight symmetries of [0,N]^2, in a fixed order."""
    return [(x, y), (N - x, y), (x, N - y), (N - x, N - y),
            (y, x), (N - y, x), (y, N - x), (N - y, N - x)]


def load_cert(path):
    raw = open(path, 'rb').read()
    c = json.loads(raw)
    D = c['coordinate_denominator']
    L = Fr(c['L'])
    A = Fr(c['A'])
    need(type(D) is int and D > 0, 'coordinate denominator')
    N = L * D
    need(N.denominator == 1, 'L*D integral')
    N = int(N)
    sites, w = [], []
    for x, y, wt in c['point_orbits']:
        need(all(type(z) is int for z in (x, y, wt)) and wt >= 0
             and 0 <= x <= N and 0 <= y <= N, 'point orbit')
        orb = sorted(set(d4(x, y, N)))  # indexing convention of the format
        sites.extend(orb)
        w.extend([wt] * len(orb))
    need(len(set(sites)) == len(sites), 'duplicate sites')
    index = {p: i for i, p in enumerate(sites)}
    triples, tw = [], []
    for ent in c['threshold_orbits']:
        grp = [tuple(g) for g in ent['triples']]
        wt = ent['weight']
        need(type(wt) is int and wt >= 0, 'triple weight')
        for g in grp:
            need(len(g) == 3 and len(set(g)) == 3 and
                 all(type(i) is int and 0 <= i < len(sites) for i in g), 'triple')
        orbit = set()
        for k in range(8):
            orbit.add(tuple(sorted(index[d4(*sites[i], N)[k]] for i in grp[0])))
        listed = set(tuple(sorted(g)) for g in grp)
        need(orbit == listed and len(listed) == len(grp), 'triple D4 orbit')
        triples.extend(grp)
        tw.extend([wt] * len(grp))
    budget = sum(w) + sum(tw)
    need(budget == c['budget_units'], 'budget')
    need(17 * c['minimum_units'] > budget, '17*Gamma > M')
    need(Fr(c['bound']) == L / A, 'bound = L/A')
    return raw, c, D, N, L, A, sites, w, triples, tw


# ------------------------------------------------------------- row geometry
def row_params(row, L, A):
    a, b, t, B = map(Fr, row)
    need(0 <= t < 1 and B > 0 and 0 <= a < b, 'row values')
    p, q = t.numerator, t.denominator
    C, S, R = q * q - p * p, 2 * p * q, q * q + p * p     # cos,sin = C/R,S/R
    f = lambda u: (1 + 2 * u - u * u) / (1 + u * u)      # cos phi + sin phi
    r = A * min(f(a), f(b)) / 2
    H = L / 2 - r
    need(H > 0, 'empty domain')
    return a, b, t, B, C, S, R, H


def containment_ok(a, b, B, C, S, R, A):
    """Strict closed-core-in-open-parent for every parent half-angle u in [a,b]:
    A(1+u^2)R - B*(e1*((1-u^2)C+2uS) + e2*(2uC-(1-u^2)S)) > 0 for all signs.
    Returns the minimum of these quadratics over [a,b] (must be > 0)."""
    best = None
    for e1 in (1, -1):
        for e2 in (1, -1):
            k0 = A * R - B * (e1 * C - e2 * S)
            k1 = -B * (2 * e1 * S + 2 * e2 * C)
            k2 = A * R + B * (e1 * C - e2 * S)
            cand = [a, b]
            if k2 > 0:
                v = -k1 / (2 * k2)
                if a < v < b:
                    cand.append(v)
            m = min(k0 + k1 * u + k2 * u * u for u in cand)
            best = m if best is None else min(best, m)
    return best


class Blocks:
    """Square-root decomposition: range add, range min, point read."""

    def __init__(self, n):
        bs = 16
        while bs * bs < n // 2:
            bs *= 2
        self.bs, self.n = bs, n
        self.nb = (n + bs - 1) // bs
        self.v = [0] * n
        self.lz = [0] * self.nb
        self.bm = [0] * self.nb

    def add(self, l, r, w):
        if l >= r or w == 0:
            return
        bs, v, n = self.bs, self.v, self.n
        bl, br = l // bs, (r - 1) // bs
        if bl == br:
            s, e = bl * bs, min(bl * bs + bs, n)
            if l == s and r == e:
                self.lz[bl] += w
            else:
                v[l:r] = [x + w for x in v[l:r]]
                self.bm[bl] = min(v[s:e])
            return
        s = bl * bs
        e = s + bs
        if l == s:
            self.lz[bl] += w
        else:
            v[l:e] = [x + w for x in v[l:e]]
            self.bm[bl] = min(v[s:e])
        s = br * bs
        e = min(s + bs, n)
        if r == e:
            self.lz[br] += w
        else:
            v[s:r] = [x + w for x in v[s:r]]
            self.bm[br] = min(v[s:e])
        if br > bl + 1:
            lz = self.lz
            lz[bl + 1:br] = [x + w for x in lz[bl + 1:br]]

    def rmin(self, l, r):
        bs, v = self.bs, self.v
        bl, br = l // bs, (r - 1) // bs
        if bl == br:
            return min(v[l:r]) + self.lz[bl]
        m1 = min(v[l:(bl + 1) * bs]) + self.lz[bl]
        m2 = min(v[br * bs:r]) + self.lz[br]
        m = m1 if m1 < m2 else m2
        if br > bl + 1:
            m3 = min(map(add, self.bm[bl + 1:br], self.lz[bl + 1:br]))
            if m3 < m:
                m = m3
        return m

    def get(self, i):
        return self.v[i] + self.lz[i // self.bs]


def fl(n, d):
    return n // d


def ce(n, d):
    return -((-n) // d)


def check_row(k, cert, rng, nspot=8):
    raw, c, D, N, L, A, sites, w, triples, tw = cert
    row = c['entries'][k]
    a, b, t, B, C, S, R, H = row_params(row, L, A)
    t0 = time.monotonic()
    cmin = containment_ok(a, b, B, C, S, R, A)
    need(cmin > 0, 'containment row %d' % k)
    # scaled frame: alpha' = M*alpha, M = R*2D*dB
    hh0 = B * R * D                      # (B/2) * (R*2D)
    dB = hh0.denominator
    hh = hh0.numerator
    M = R * 2 * D * dB
    G = H * M * R                        # |C a' - S b'| <= G, |S a' + C b'| <= G
    Gn, Gd = G.numerator, G.denominator
    R2 = R * R
    ext = G * (S + C) / R2               # D is inside |alpha'|,|beta'| <= ext
    CA = ceil(ext)
    active_site = [False] * len(sites)
    use = [wt > 0 for wt in w]
    tri_of = {}
    for ti, (g, wt) in enumerate(zip(triples, tw)):
        if wt > 0:
            for i in g:
                use[i] = True
    al, be = {}, {}
    rel = []
    for i, (x, y) in enumerate(sites):
        if not use[i]:
            continue
        X2, Y2 = 2 * x - N, 2 * y - N
        ap = (C * X2 + S * Y2) * dB
        bp = (-S * X2 + C * Y2) * dB
        if ap - hh <= CA and ap + hh >= -CA and bp - hh <= CA and bp + hh >= -CA:
            al[i], be[i] = ap, bp
            rel.append(i)
    relset = set(rel)
    for ti, (g, wt) in enumerate(zip(triples, tw)):
        if wt > 0:
            for i in g:
                if i in relset:
                    tri_of.setdefault(i, []).append(ti)
    xs = sorted({al[i] + s for i in rel for s in (-hh, hh)} | {-CA - 1, CA + 1})
    ys = sorted({be[i] + s for i in rel for s in (-hh, hh)} | {-CA - 1, CA + 1})
    xi = {v: j for j, v in enumerate(xs)}
    yi = {v: j for j, v in enumerate(ys)}
    ncell = len(xs) - 1
    starts = [[] for _ in ys]
    ends = [[] for _ in ys]
    for i in rel:
        starts[yi[be[i] - hh]].append(i)
        ends[yi[be[i] + hh]].append(i)
    xr = {i: (xi[al[i] - hh], xi[al[i] + hh]) for i in rel}
    T = Blocks(ncell)
    tri_cur = {}

    def tri_intervals(ti):
        g = triples[ti]
        act = [i for i in g if active_site[i]]
        if len(act) < 2:
            return ()
        iv = []
        for u in range(len(act)):
            for v2 in range(u + 1, len(act)):
                p1, p2 = al[act[u]], al[act[v2]]
                lo = (p1 if p1 > p2 else p2) - hh
                hi = (p1 if p1 < p2 else p2) + hh
                if lo < hi:
                    iv.append((xi[lo], xi[hi]))
        if not iv:
            return ()
        iv.sort()
        out = [list(iv[0])]
        for l2, r2 in iv[1:]:
            if l2 <= out[-1][1]:
                if r2 > out[-1][1]:
                    out[-1][1] = r2
            else:
                out.append([l2, r2])
        return tuple((l2, r2) for l2, r2 in out)

    # domain helpers ---------------------------------------------------------
    def lohi(bn, bd):
        """floor(lo(beta)), ceil(hi(beta)) at beta' = bn/bd (bd>0) inside ext."""
        if S == 0:
            return fl(-Gn, C * Gd), ce(Gn, C * Gd)
        l1 = fl(S * bn * Gd - Gn * bd, C * Gd * bd)
        l2 = fl(-Gn * bd - C * bn * Gd, S * Gd * bd)
        h1 = ce(S * bn * Gd + Gn * bd, C * Gd * bd)
        h2 = ce(Gn * bd - C * bn * Gd, S * Gd * bd)
        return (l1 if l1 > l2 else l2), (h1 if h1 < h2 else h2)

    bmin_n, bmax_n, b_d = -Gn * (S + C), Gn * (S + C), Gd * R2   # beta extent
    kinks = [] if S == 0 else [(Gn * (S - C), Gd * R2), (Gn * (C - S), Gd * R2)]
    best = None
    bestloc = None
    ncq = 0
    nsl = 0
    nslabs = len(ys) - 1
    spot_slabs = set()
    spots = []
    touched = set()
    cache = {}
    for j in range(nslabs):
        touched.clear()
        for i in ends[j]:
            active_site[i] = False
            wt = w[i]
            if wt:
                l2, r2 = xr[i]
                T.add(l2, r2, -wt)
            for ti in tri_of.get(i, ()):
                touched.add(ti)
        for i in starts[j]:
            active_site[i] = True
            wt = w[i]
            if wt:
                l2, r2 = xr[i]
                T.add(l2, r2, wt)
            for ti in tri_of.get(i, ()):
                touched.add(ti)
        for ti in touched:
            old = tri_cur.get(ti, ())
            new = tri_intervals(ti)
            if old != new:
                wt = tw[ti]
                for l2, r2 in old:
                    T.add(l2, r2, -wt)
                for l2, r2 in new:
                    T.add(l2, r2, wt)
                tri_cur[ti] = new
        y0, y1 = ys[j], ys[j + 1]
        # open slab meets the open beta-extent of D ?
        if not (y1 * b_d > bmin_n and y0 * b_d < bmax_n):
            continue
        cands = []
        cands.append((bmin_n, b_d) if y0 * b_d < bmin_n else (y0, 1))
        cands.append((bmax_n, b_d) if y1 * b_d > bmax_n else (y1, 1))
        for kn, kd in kinks:
            # kink strictly inside the clipped slab
            if cands[0][0] * kd < kn * cands[0][1] and kn * cands[1][1] < cands[1][0] * kd:
                cands.append((kn, kd))
        FL = None
        CH = None
        for bn, bd in cands:
            if bd == 1:
                lh = cache.get(bn)
                if lh is None:
                    lh = cache[bn] = lohi(bn, 1)
                lf, hc = lh
            else:
                lf, hc = lohi(bn, bd)
            FL = lf if FL is None or lf < FL else FL
            CH = hc if CH is None or hc > CH else CH
        ilo = bisect_right(xs, FL) - 1
        ihi = bisect_left(xs, CH)
        need(0 <= ilo < ihi <= ncell, 'cell range row %d slab %d' % (k, j))
        nsl += 1
        ncq += ihi - ilo
        m = T.rmin(ilo, ihi)
        if best is None or m < best:
            best = m
            for i in range(ilo, ihi):
                if T.get(i) == m:
                    bestloc = (j, i)
                    break
        if rng.random() < nspot * 4.0 / max(1, nslabs):
            if len(spots) < nspot:
                i = rng.randrange(ilo, ihi)
                spots.append((j, i, T.get(i)))
    sweep_s = time.monotonic() - t0
    # witnesses ---------------------------------------------------------------
    ctx = (a, b, t, B, C, S, R, H, M, Gn, Gd, xs, ys, kinks, b_d, bmin_n, bmax_n)
    wres = []
    for tag, (j, i, val) in [('argmin', (bestloc[0], bestloc[1], best))] + \
            [('spot', s) for s in spots]:
        pt = interior_point(ctx, j, i)
        if pt is None:
            wres.append({'tag': tag, 'slab': j, 'cell': i, 'sweep': val, 'direct': None})
            continue
        X, Y = pt
        val2 = direct_charge(X, Y, B, C, S, R, D, N, sites, w, triples, tw)
        wres.append({'tag': tag, 'slab': j, 'cell': i, 'sweep': val, 'direct': val2,
                     'centre_approx': [round(float(X + L / 2), 6), round(float(Y + L / 2), 6)],
                     'dist_to_domain_edge_approx': round(float(H - max(abs(X), abs(Y))), 6)})
    ok_w = all(r2['direct'] == r2['sweep'] for r2 in wres if r2['direct'] is not None)
    found_argmin = wres[0]['direct'] is not None
    return {'row': k, 'min_units': best, 'argmin_verified': found_argmin and wres[0]['direct'] == best,
            'witness_agree': ok_w, 'witnesses': len([r2 for r2 in wres if r2['direct'] is not None]),
            'witness_fail_locate': len([r2 for r2 in wres if r2['direct'] is None]),
            'argmin_centre_approx': wres[0].get('centre_approx'),
            'argmin_dist_to_domain_edge_approx': wres[0].get('dist_to_domain_edge_approx'),
            'H_approx': round(float(H), 6),
            'slabs_meeting_D': nsl, 'cells_queried': ncq, 'alpha_cells': ncell,
            'relevant_sites': len(rel), 'containment_min_quadratic_positive': True,
            'sweep_seconds': round(sweep_s, 2), 'seconds': round(time.monotonic() - t0, 2)}


def interior_point(ctx, j, i):
    """Exact rational (X,Y) in int(D) with (alpha',beta') in the open cell (j,i).

    g(beta) = min(x1 - lo, hi - x0, hi - lo) is a minimum of linear functions
    (concave); the cell meets int(D) on the open slab iff sup g > 0 there.  The
    maximum is found exactly among the clipped slab ends and pairwise crossings;
    an end maximiser is moved inside by concavity.  Returns None iff sup g <= 0,
    i.e. iff the queried cell does NOT meet int(D) (would be a selection bug)."""
    a, b, t, B, C, S, R, H, M, Gn, Gd, xs, ys, kinks, b_d, bmin_n, bmax_n = ctx
    G = Fr(Gn, Gd)
    b0 = max(Fr(ys[j]), Fr(bmin_n, b_d))
    b1 = min(Fr(ys[j + 1]), Fr(bmax_n, b_d))
    if not b0 < b1:
        return None
    x0, x1 = Fr(xs[i]), Fr(xs[i + 1])
    ls = [(Fr(S, C), -G / C)]
    hs = [(Fr(S, C), G / C)]
    if S:
        ls.append((Fr(-C, S), -G / S))
        hs.append((Fr(-C, S), G / S))
    F = [(-m, x1 - q) for m, q in ls] + [(m, q - x0) for m, q in hs] + \
        [(mh - ml, qh - ql) for mh, qh in hs for ml, ql in ls]

    def g(beta):
        return min(m * beta + q for m, q in F)
    cands = [b0, b1]
    for u in range(len(F)):
        for v in range(u + 1, len(F)):
            (m1, q1), (m2, q2) = F[u], F[v]
            if m1 != m2:
                z = (q2 - q1) / (m1 - m2)
                if b0 < z < b1:
                    cands.append(z)
    bs = max(cands, key=g)
    gs = g(bs)
    if gs <= 0:
        return None
    if not b0 < bs < b1:
        bm = (b0 + b1) / 2
        gm = g(bm)
        if gm > 0:
            bs = bm
        else:
            lam = gs / (2 * (gs - gm))
            bs = bs + lam * (bm - bs)
    beta = bs
    need(g(beta) > 0, 'interior point construction')
    lo = max(m * beta + q for m, q in ls)
    hi = min(m * beta + q for m, q in hs)
    l2, h2 = max(lo, x0), min(hi, x1)
    need(l2 < h2, 'interior alpha')
    alpha = (l2 + h2) / 2
    X = (C * alpha - S * beta) / (R * M)
    Y = (S * alpha + C * beta) / (R * M)
    need(abs(X) < H and abs(Y) < H, 'witness not interior')
    return X, Y


def direct_charge(X, Y, B, C, S, R, D, N, sites, w, triples, tw):
    """Logical charge of the closed core (side B, cos/sin = C/R,S/R) centred at
    container-centred physical point (X,Y); all sites and triples."""
    K = lcm(2 * D, X.denominator, Y.denominator)
    xc, yc = int(X * K), int(Y * K)
    f = K // (2 * D)
    lim = K * R * B.numerator          # capture iff 2*den(B)*|v| <= lim
    dd = 2 * B.denominator
    cap = []
    for x, y in sites:
        dx = (2 * x - N) * f - xc
        dy = (2 * y - N) * f - yc
        u = C * dx + S * dy
        v = -S * dx + C * dy
        cap.append(dd * abs(u) <= lim and dd * abs(v) <= lim)
    tot = sum(wt for wt, cp in zip(w, cap) if cp)
    for g, wt in zip(triples, tw):
        if cap[g[0]] + cap[g[1]] + cap[g[2]] >= 2:
            tot += wt
    return tot


def catalogue_ok(c):
    """Rows chain exactly from 0 and pass sqrt(2)-1 (b^2+2b>1)."""
    cur = Fr(0)
    for row in c['entries']:
        a, b = Fr(row[0]), Fr(row[1])
        need(a == cur and a < b, 'catalogue chain')
        cur = b
    need(cur * cur + 2 * cur > 1, 'catalogue end beyond sqrt(2)-1')
    return len(c['entries'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('certificate')
    ap.add_argument('--rows', default=None)
    ap.add_argument('--range', nargs=2, type=int, default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--spot', type=int, default=8)
    ap.add_argument('--seed', type=int, default=20260924)
    args = ap.parse_args()
    cert = load_cert(args.certificate)
    catalogue_ok(cert[1])
    sha = hashlib.sha256(cert[0]).hexdigest()
    if args.rows:
        rows = [int(z) for z in args.rows.split(',')]
    else:
        rows = list(range(*args.range))
    done = set()
    try:
        with open(args.out) as fh:
            for line in fh:
                done.add(json.loads(line)['row'])
    except FileNotFoundError:
        pass
    with open(args.out, 'a') as fh:
        for k in rows:
            if k in done:
                continue
            rng = random.Random(args.seed * 100003 + k)
            res = check_row(k, cert, rng, args.spot)
            res['sha256'] = sha[:16]
            fh.write(json.dumps(res) + '\n')
            fh.flush()
            print(k, res['min_units'], res['argmin_verified'], res['witness_agree'],
                  res['seconds'], flush=True)


if __name__ == '__main__':
    main()
