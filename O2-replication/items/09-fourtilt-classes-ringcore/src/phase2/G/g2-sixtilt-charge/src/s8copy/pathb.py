# pathb.py -- PATH B (slow, different code path) for the S8 re-check of Kleddamag v1.1.0.
# Data: Kleddamag v1.1.0 certificate (MIT, Copyright (c) 2026 Kleddamag and contributors).
#
# Differences from path A (src/cert_a.py + src/engine_a.py), by design:
#  * separate parser (written independently, no shared code);
#  * exact geometry in FLINT rationals (python-flint fmpq) with cos/sin of the half-angle
#    parametrisation, instead of scaled Python integers;
#  * NO Moebius expansion: every rule image is evaluated DIRECTLY from its definition
#    (coefficient sum >= k, or "contains a listed winning subset") via a truth table over the
#    capture state of its sites;
#  * NO range data structure: for every x-slab of the FINE arrangement (all site-capture-square
#    edges) the y-direction is swept event by event, maintaining per-image capture states
#    incrementally; the charge is evaluated on every run of constant capture set;
#  * the envelope is handled by its half-plane description |cos u - sin v| <= h,
#    |sin u + cos v| <= h (polygon vertices are NOT grid lines; kinks handled explicitly),
#    and unbounded outer cells are treated explicitly (charge 0 there).
# Output: exact minimum of the charge over the closed centre envelope, per interval.
import sys, os, json, time, hashlib, bisect, random
import numpy as np
from numba import njit
from flint import fmpq

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def Q(s):
    if isinstance(s, int):
        return fmpq(s)
    if '/' in s:
        n, d = s.split('/')
        return fmpq(int(n), int(d))
    return fmpq(int(s))


class Bad(Exception):
    pass


def chk(c, m):
    if not c:
        raise Bad(m)


# ------------------------------------------------------------------ parser (independent)
SYM = [(1, 0, 0, 1, 0, 0), (-1, 0, 0, 1, 1, 0), (1, 0, 0, -1, 0, 1), (-1, 0, 0, -1, 1, 1),
       (0, 1, 1, 0, 0, 0), (0, -1, 1, 0, 1, 0), (0, 1, -1, 0, 0, 1), (0, -1, -1, 0, 1, 1)]
# (p,q,r,s,e,f): (x,y) -> (p*x+q*y + e*N, r*x+s*y + f*N) with N = L*D; these are the 8 isometries
# of [0,N]^2 (a signed permutation matrix plus the translation that keeps the square fixed).


def parse(cert):
    D = cert['coordinate_denominator']
    Lq = Q(cert['L'])
    N = Lq * D
    chk(N.q == 1, 'L*D')
    N = int(N.p)
    sites = []
    for x, y, w in cert['point_orbits']:
        chk(w == 0 or w > 0, 'w')
        imgs = set()
        for (p, q, r, s, e, f) in SYM:
            imgs.add((p * x + q * y + e * N, r * x + s * y + f * N))
        for im in sorted(imgs):
            sites.append((im, w))
    index = {}
    for i, (pt, w) in enumerate(sites):
        chk(pt not in index, 'dup')
        index[pt] = i
    rules = []  # (sites tuple, table list of 0/1 over 2^n states, weight, budget, orbit)
    for oi, e in enumerate(cert['threshold_orbits']):
        w = e['weight']
        k = e['threshold']
        for img in e['sets']:
            n = len(img)
            if 'winning_masks' in e:
                wins = list(e['winning_masks'])
                table = [1 if any((st & m) == m for m in wins) else 0 for st in range(1 << n)]
                bud = 1
                # pairwise intersection of the winning SITE sets
                for m1 in wins:
                    for m2 in wins:
                        s1 = {img[j] for j in range(n) if m1 >> j & 1}
                        s2 = {img[j] for j in range(n) if m2 >> j & 1}
                        chk(len(s1 & s2) > 0, 'disjoint winning subsets in orbit %d' % oi)
            else:
                a = e.get('coefficients', [1] * n)
                table = [1 if sum(a[j] for j in range(n) if st >> j & 1) >= k else 0 for st in range(1 << n)]
                bud = sum(a) // k
            chk(len(set(img)) == n and all(0 <= s < len(sites) for s in img), 'img sites')
            rules.append((tuple(img), table, w, bud, oi))
    budget = sum(w for (pt, w) in sites) + sum(r[2] * r[3] for r in rules)
    return dict(D=D, L=Lq, N=N, sites=sites, rules=rules, budget=budget)


# ------------------------------------------------------------------ kernel: direct evaluation
@njit(cache=True)
def direct_min(nx, ny, xl, xr, yl, yr, s_first, s_last, s_ok,
               ord_in, ord_out, simg_ptr, simg_img, simg_bit, tab_ptr, tables, wimg, nimg):
    state = np.zeros(nimg, np.int64)
    best = np.int64(1) << np.int64(62)
    bslab = -1
    bcell = -10
    ns = xl.shape[0]
    runs = np.int64(0)
    for i in range(nx - 1):          # slab (X_i, X_{i+1})
        if not s_ok[i]:
            continue
        f0 = s_first[i]
        l0 = s_last[i]                # cells j in [f0, l0) ; j=-1 and j=ny-1 are unbounded
        cur = np.int64(0)
        prev = -1
        a = 0
        b = 0
        while True:
            # next event line among active sites
            while a < ns and not (xl[ord_in[a]] <= i and xr[ord_in[a]] > i):
                a += 1
            while b < ns and not (xl[ord_out[b]] <= i and xr[ord_out[b]] > i):
                b += 1
            if a >= ns and b >= ns:
                break
            line = ny + 5
            if a < ns:
                line = yl[ord_in[a]]
            if b < ns and yr[ord_out[b]] < line:
                line = yr[ord_out[b]]
            # run [prev, line) has charge cur
            if prev < l0 and line > f0:
                runs += 1
                if cur < best:
                    best = cur; bslab = i; bcell = max(prev, f0)
            # apply all events at this line (leaves and enters)
            while b < ns:
                p = ord_out[b]
                if not (xl[p] <= i and xr[p] > i):
                    b += 1
                    continue
                if yr[p] != line:
                    break
                for z in range(simg_ptr[p], simg_ptr[p + 1]):
                    im = simg_img[z]
                    old = tables[tab_ptr[im] + state[im]]
                    state[im] &= ~simg_bit[z]
                    cur += wimg[im] * (tables[tab_ptr[im] + state[im]] - old)
                b += 1
            while a < ns:
                p = ord_in[a]
                if not (xl[p] <= i and xr[p] > i):
                    a += 1
                    continue
                if yl[p] != line:
                    break
                for z in range(simg_ptr[p], simg_ptr[p + 1]):
                    im = simg_img[z]
                    old = tables[tab_ptr[im] + state[im]]
                    state[im] |= simg_bit[z]
                    cur += wimg[im] * (tables[tab_ptr[im] + state[im]] - old)
                a += 1
            prev = line
        # last run [prev, ny) (includes the unbounded top cell ny-1)
        if prev < l0 and ny > f0:
            runs += 1
            if cur < best:
                best = cur; bslab = i; bcell = max(prev, f0)
        if cur != 0:
            return np.int64(-(1 << 61)), i, -99, runs   # state leak: must never happen
    return best, bslab, bcell, runs


class DirectChecker:
    def __init__(self, P):
        self.P = P
        used = sorted({s for (img, tab, w, bud, oi) in P['rules'] if w > 0 for s in img})
        self.used = used
        loc = {s: i for i, s in enumerate(used)}
        D = P['D']
        half_L = P['L'] / 2
        self.dxq = [fmpq(P['sites'][s][0][0], D) - half_L for s in used]
        self.dyq = [fmpq(P['sites'][s][0][1], D) - half_L for s in used]
        # site -> (image, bit) incidence (CSR)
        inc = [[] for _ in used]
        tabs = []
        tab_ptr = []
        wimg = []
        nimg = 0
        for (img, tab, w, bud, oi) in P['rules']:
            if w == 0:
                continue
            for j, s in enumerate(img):
                inc[loc[s]].append((nimg, 1 << j))
            tab_ptr.append(len(tabs))
            tabs.extend(tab)
            wimg.append(w)
            nimg += 1
        ptr = [0]
        ii, bb = [], []
        for lst in inc:
            for (im, bit) in lst:
                ii.append(im); bb.append(bit)
            ptr.append(len(ii))
        self.simg_ptr = np.array(ptr, np.int64)
        self.simg_img = np.array(ii, np.int64)
        self.simg_bit = np.array(bb, np.int64)
        self.tab_ptr = np.array(tab_ptr, np.int64)
        self.tables = np.array(tabs, np.int64)
        self.wimg = np.array(wimg, np.int64)
        self.nimg = nimg

    def interval_min(self, t, B, r):
        """exact min of the charge over the closed envelope [r, L-r]^2 (orientation of t)."""
        t = Q(t) if not isinstance(t, fmpq) else t
        B = Q(B) if not isinstance(B, fmpq) else B
        r = Q(r) if not isinstance(r, fmpq) else r
        co = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        chk(co > 0 and si > 0 and co * co + si * si == 1, 'trig')
        hb = B / 2
        h = self.P['L'] / 2 - r
        us = [co * a + si * b for a, b in zip(self.dxq, self.dyq)]
        vs = [-si * a + co * b for a, b in zip(self.dxq, self.dyq)]
        X = sorted(set([u - hb for u in us] + [u + hb for u in us]))
        Y = sorted(set([v - hb for v in vs] + [v + hb for v in vs]))
        xi = {v: i for i, v in enumerate(X)}
        yi = {v: i for i, v in enumerate(Y)}
        xl = np.array([xi[u - hb] for u in us], np.int64)
        xr = np.array([xi[u + hb] for u in us], np.int64)
        yl = np.array([yi[v - hb] for v in vs], np.int64)
        yr = np.array([yi[v + hb] for v in vs], np.int64)
        umin = -(co + si) * h
        umax = (co + si) * h
        kl = h * (co - si)      # kink of lower boundary
        ku = h * (si - co)      # kink of upper boundary

        def vlo(u):
            return max((co * u - h) / si, (-h - si * u) / co)

        def vhi(u):
            return min((co * u + h) / si, (h - si * u) / co)

        nx, ny = len(X), len(Y)
        zero_region = (umin < X[0]) or (umax > X[-1])
        s_first = np.zeros(max(nx - 1, 1), np.int64)
        s_last = np.zeros(max(nx - 1, 1), np.int64)
        s_ok = np.zeros(max(nx - 1, 1), np.bool_)
        cells = 0
        for i in range(nx - 1):
            a, b = X[i], X[i + 1]
            if not (b > umin and a < umax):
                continue
            a2 = a if a > umin else umin
            b2 = b if b < umax else umax
            cand_lo = [vlo(a2), vlo(b2)]
            if a2 < kl < b2:
                cand_lo.append(vlo(kl))
            cand_hi = [vhi(a2), vhi(b2)]
            if a2 < ku < b2:
                cand_hi.append(vhi(ku))
            lo = min(cand_lo)
            hi = max(cand_hi)
            f0 = bisect.bisect_right(Y, lo) - 1      # cells j with Y_{j+1} > lo  (Y_{-1}=-inf)
            l0 = bisect.bisect_left(Y, hi)           # cells j with Y_j < hi     (Y_{ny}=+inf)
            if f0 == -1 or l0 == ny:
                zero_region = True
            s_first[i] = f0
            s_last[i] = l0
            s_ok[i] = True
            cells += l0 - f0
        ord_in = np.argsort(yl, kind='mergesort').astype(np.int64)
        ord_out = np.argsort(yr, kind='mergesort').astype(np.int64)
        best, bslab, bcell, runs = direct_min(nx, ny, xl, xr, yl, yr, s_first, s_last, s_ok, ord_in, ord_out,
                                              self.simg_ptr, self.simg_img, self.simg_bit, self.tab_ptr,
                                              self.tables, self.wimg, self.nimg)
        chk(best > -(1 << 60), 'state leak in direct kernel')
        if zero_region:
            best = 0
        return int(best), dict(nx=nx, ny=ny, cells=cells, runs=int(runs), slab=int(bslab), cell=int(bcell),
                               zero_region=bool(zero_region))


def trig(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def static_checks(cert, P):
    """Independent static checks (path B): budget equality, D4 closure of every rule orbit
    (as a multiset of rule functions), interval chain, strict cores via the half-angle
    SUBTRACTION formula, 17*minimum_units > budget.  Raises Bad on failure."""
    chk(P['budget'] == cert['budget_units'], 'budget %d != declared %d' % (P['budget'], cert['budget_units']))
    N = P['N']
    look = {pt: i for i, (pt, w) in enumerate(P['sites'])}
    perms = []
    for (p, q, r, s, e, f) in SYM:
        perm = []
        for (pt, w) in P['sites']:
            x, y = pt
            im = (p * x + q * y + e * N, r * x + s * y + f * N)
            chk(im in look, 'site set not D4 closed')
            perm.append(look[im])
        perms.append(perm)
    for pi_ in perms:
        for i, j in enumerate(pi_):
            chk(P['sites'][i][1] == P['sites'][j][1], 'point weights not D4 invariant')
    orbits = {}
    for (img, tab, w, bud, oi) in P['rules']:
        # rule function as the set of minimal true capture sets (in SITE terms), plus weight
        n = len(img)
        mins = []
        for st in range(1 << n):
            if tab[st] and not any(tab[st & ~(1 << j)] for j in range(n) if st >> j & 1):
                mins.append(frozenset(img[j] for j in range(n) if st >> j & 1))
        orbits.setdefault(oi, []).append((frozenset(mins), w))
    for oi, lst in orbits.items():
        base = sorted((sorted(sorted(m) for m in f), w) for f, w in lst)
        for pi_ in perms:
            moved = sorted((sorted(sorted(pi_[s] for s in m) for m in f), w) for f, w in lst)
            chk(moved == base, 'rule orbit %d not D4 closed' % oi)
    A = Q(cert['A'])
    cur = fmpq(0)
    for idx, e in enumerate(cert['entries']):
        a, b, t, B = map(Q, e)
        chk(a == cur and a < b and B > 0, 'chain/B at %d' % idx)
        worst = None
        for u in (a, b):
            wv = (t - u) / (1 + t * u)            # tan((theta_t - theta_u)/2)
            aw = wv if wv >= 0 else -wv
            chk((aw + 1) * (aw + 1) <= 2, 'span > pi/4 at %d' % idx)   # |delta| <= pi/4
            cd = (1 - wv * wv) / (1 + wv * wv)
            sd = 2 * aw / (1 + wv * wv)
            g = cd + sd
            worst = g if worst is None or g > worst else worst
        chk(A - B * worst > 0, 'core not strict at %d' % idx)
        cur = b
    chk(cur * cur + 2 * cur > 1, 'angle coverage')
    chk(17 * cert['minimum_units'] > cert['budget_units'], '17*min <= budget')
    return True


def envelope_r(A, a, b):
    ca, sa = trig(a)
    cb, sb = trig(b)
    return A * min(ca + sa, cb + sb) / 2


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--cert', default=os.path.join(HERE, 'data', 'certificate.json'))
    ap.add_argument('--only', default=None, help='comma list of interval indices')
    ap.add_argument('--out', default=None)
    ap.add_argument('--static', action='store_true')
    a = ap.parse_args()
    raw = open(a.cert, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    cert = json.loads(raw)
    if a.static:
        try:
            P = parse(cert)
            static_checks(cert, P)
        except Bad as e:
            print(json.dumps(dict(status='REJECTED', reason=str(e))))
            sys.exit(3)
        except Exception as e:
            print(json.dumps(dict(status='REJECTED_EXCEPTION', reason=repr(e)[:300])))
            sys.exit(4)
        print(json.dumps(dict(status='STATIC_PASS', sha=sha, budget=P['budget'])))
        sys.exit(0)
    P = parse(cert)
    A = Q(cert['A'])
    ent = cert['entries']
    # chain check (independent)
    cur = fmpq(0)
    for e in ent:
        chk(Q(e[0]) == cur, 'gap')
        cur = Q(e[1])
    chk(cur * cur + 2 * cur > 1, 'coverage')
    dc = DirectChecker(P)
    out = open(a.out, 'w')
    out.write(json.dumps(dict(kind='header', sha=sha, budget=P['budget'], n_sites=len(P['sites']),
                              n_rules=len(P['rules']), n_used=len(dc.used))) + '\n')
    out.flush()
    t00 = time.time()
    for k in [int(v) for v in a.only.split(',')]:
        e = ent[k]
        av, bv, tv, Bv = map(Q, e)
        r = envelope_r(A, av, bv)
        ts = time.time()
        m, info = dc.interval_min(tv, Bv, r)
        info.update(kind='interval', idx=k, min=m, sec=round(time.time() - ts, 2))
        out.write(json.dumps(info) + '\n')
        out.flush()
    out.write(json.dumps(dict(kind='footer', wall=time.time() - t00)) + '\n')
    out.close()


if __name__ == '__main__':
    main()
