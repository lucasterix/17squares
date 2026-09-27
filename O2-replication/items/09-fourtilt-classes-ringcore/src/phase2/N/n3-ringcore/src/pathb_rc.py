# pathb_rc.py -- PATH B verifier for n3-rc-charge-v1 certificates (independent of path A).
# Uses S8's path-B parser and direct evaluator (src/s8copy/pathb.py, unmodified: FLINT fmpq geometry, no Moebius
# expansion, event sweep with direct rule evaluation) for the envelope minima, and an own region routine
# (convex polygon given by its vertices, rotated into the core frame in fmpq; lower/upper boundary evaluated
# edge by edge, so vertical edges are allowed).  Own static checks (budget, D4 closure, chain, strict cores),
# own class bound (tan x <= x/(1-x^2/2), pi < 355/113), own region containment test.
# Modes:  --only i,j,...   write per-interval minima (envelope; region for class intervals) to --out (jsonl)
#         --final          read all jsonl parts given by --parts and decide.   Exit 0 = PASS, 3 = REJECTED.
import sys, os, json, time, hashlib, bisect, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 's8copy'))
import numpy as np
from flint import fmpq
from pathb import Q, Bad, chk, parse, SYM, DirectChecker, direct_min, envelope_r


def static_checks_rc(cert, P):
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
    orbits = {}
    for (img, tab, w, bud, oi) in P['rules']:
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
    chk(A == 1, 'unit parents')
    cur = fmpq(0)
    for idx, e in enumerate(cert['entries']):
        a, b, t, B = map(Q, e)
        chk(a == cur and a < b and B > 0, 'chain/B at %d' % idx)
        chk(2 * t == a + b, 't not midpoint at %d' % idx)
        worst = None
        for u in (a, b):
            wv = (t - u) / (1 + t * u)
            aw = wv if wv >= 0 else -wv
            chk((aw + 1) * (aw + 1) <= 2, 'span > pi/4 at %d' % idx)
            cd = (1 - wv * wv) / (1 + wv * wv)
            sd = 2 * aw / (1 + wv * wv)
            g = cd + sd
            worst = g if worst is None or g > worst else worst
        chk(A - B * worst > 0, 'core not strict at %d' % idx)
        cur = b
    chk(cur * cur + 2 * cur > 1, 'angle coverage')
    return True


def class_bound_ok(u, alpha_deg):
    """u >= tan(alpha/2): with x = alpha*pi/360 < x_up = alpha*(355/113)/360 and tan x <= x/(1-x^2/2) (0<x<1)."""
    x_up = alpha_deg * fmpq(355, 113) / 360
    chk(x_up < 1, 'alpha too large for the elementary bound')
    return u >= x_up / (1 - x_up * x_up / 2)


def region_contains_quarter_disk(poly, c, rho):
    n = len(poly)
    # convexity + ccw
    for k in range(n):
        a, b, d = poly[k], poly[(k + 1) % n], poly[(k + 2) % n]
        chk((b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) > 0, 'region polygon not strictly convex ccw')
    for k in range(n):
        ax, ay = poly[k]; bx, by = poly[(k + 1) % n]
        nx, ny = ay - by, bx - ax
        kk = nx * ax + ny * ay
        for (px, py) in ((c, c), (c - rho, c), (c, c - rho)):
            if nx * px + ny * py < kk:
                return False
        if nx > 0 and ny > 0:
            s = nx * c + ny * c - kk
            if s < 0 or s * s < rho * rho * (nx * nx + ny * ny):
                return False
    return True


def clip_convex(poly, box):
    """clip polygon (list of fmpq pairs) to axis box [x0,x1]x[y0,y1] (Sutherland-Hodgman)"""
    x0, x1, y0, y1 = box
    def cl(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            P, R = pts[i], pts[(i + 1) % len(pts)]
            if inside(P):
                out.append(P)
            if inside(P) != inside(R):
                out.append(inter(P, R))
        return out
    pts = list(poly)
    for (ins, inter) in (
        (lambda p: p[0] >= x0, lambda P, R: (x0, P[1] + (R[1] - P[1]) * (x0 - P[0]) / (R[0] - P[0]))),
        (lambda p: p[0] <= x1, lambda P, R: (x1, P[1] + (R[1] - P[1]) * (x1 - P[0]) / (R[0] - P[0]))),
        (lambda p: p[1] >= y0, lambda P, R: (P[0] + (R[0] - P[0]) * (y0 - P[1]) / (R[1] - P[1]), y0)),
        (lambda p: p[1] <= y1, lambda P, R: (P[0] + (R[0] - P[0]) * (y1 - P[1]) / (R[1] - P[1]), y1))):
        if not pts:
            return []
        pts = cl(pts, ins, inter)
    return pts


class PolyChecker(DirectChecker):
    def poly_min(self, t, B, poly):
        """exact min of the charge over the closed convex polygon (container coords, fmpq vertices)."""
        co = (1 - t * t) / (1 + t * t)
        si = 2 * t / (1 + t * t)
        chk(co > 0 and si > 0 and co * co + si * si == 1, 'trig')
        hb = B / 2
        half_L = self.P['L'] / 2
        pv = [(co * (x - half_L) + si * (y - half_L), -si * (x - half_L) + co * (y - half_L)) for (x, y) in poly]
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
        umin = min(p[0] for p in pv); umax = max(p[0] for p in pv)
        edges = [(pv[k], pv[(k + 1) % len(pv)]) for k in range(len(pv))]
        vert_u = sorted(set(p[0] for p in pv))

        def vrange(u):
            lo = hi = None
            for (p, q) in edges:
                a_, b_ = (p, q) if p[0] <= q[0] else (q, p)
                if a_[0] <= u <= b_[0]:
                    if a_[0] == b_[0]:
                        vals = [a_[1], b_[1]]
                    else:
                        vals = [a_[1] + (b_[1] - a_[1]) * (u - a_[0]) / (b_[0] - a_[0])]
                    for v in vals:
                        lo = v if lo is None or v < lo else lo
                        hi = v if hi is None or v > hi else hi
            return lo, hi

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
            cand = [a2, b2] + [u for u in vert_u if a2 < u < b2]
            los, his = [], []
            for u in cand:
                lo, hi = vrange(u)
                los.append(lo); his.append(hi)
            lo = min(los); hi = max(his)
            if not hi > lo:
                continue
            f0 = bisect.bisect_right(Y, lo) - 1
            l0 = bisect.bisect_left(Y, hi)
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
        return int(best), dict(cells=cells, runs=int(runs), zero_region=bool(zero_region))


def load(cert_path):
    raw = open(cert_path, 'rb').read()
    return raw, hashlib.sha256(raw).hexdigest(), json.loads(raw)


def setup(cert):
    chk(cert.get('format') == 'n3-rc-charge-v1', 'format')
    P = parse(cert)
    static_checks_rc(cert, P)
    rc = cert['rc']
    L = P['L']
    c = L / 2
    stmt = rc['stmt'].split(':')
    alpha = Q(rc['alpha_deg'])
    chk(Q(stmt[1]) == alpha, 'alpha mismatch')
    u = Q(rc['u_alpha'])
    chk(class_bound_ok(u, alpha), 'u_alpha below the class bound')
    ent = cert['entries']
    rows = []
    for k, e in enumerate(ent):
        a, b, t, B = map(Q, e)
        rows.append(dict(idx=k, a=a, b=b, t=t, B=B, r=envelope_r(fmpq(1), a, b)))
    reg = rc['region']
    chk(reg['kind'] == stmt[0], 'region kind')
    if reg['kind'] == 'cf':
        rho = Q(reg['rho'])
        chk(rho == Q(stmt[2]) and rho > 0, 'rho')
        poly = [(Q(x), Q(y)) for (x, y) in reg['poly']]
        for (x, y) in poly:
            chk(0 <= x and x <= c and 0 <= y and y <= c, 'region outside quarter')
        chk(region_contains_quarter_disk(poly, c, rho), 'region polygon does not contain the quarter disk')
        def region(r):
            pts = clip_convex(poly, (r['r'], L - r['r'], r['r'], L - r['r']))
            return pts if len(pts) >= 3 else None
    elif reg['kind'] == 'aof':
        gap = Q(reg['gap'])
        chk(gap == Q(stmt[2]) and gap >= 0, 'gap')
        def region(r):
            lo = gap + r['r']
            if not lo < c:
                return None
            return [(lo, lo), (c, lo), (c, c), (lo, c)]
    else:
        raise Bad('region kind')
    small = set(r['idx'] for r in rows if r['a'] <= u)
    ns, na = int(rc['ns']), int(rc['n_all'])
    chk(ns >= 1 and na >= 0 and ns + na == 17, 'multiplicities')
    return P, rows, region, small, ns, na


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cert', required=True)
    ap.add_argument('--only', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--final', action='store_true')
    ap.add_argument('--parts', default=None, help='comma list of jsonl part files (final mode)')
    a = ap.parse_args()
    raw, sha, cert = load(a.cert)
    try:
        P, rows, region, small, ns, na = setup(cert)
        if not a.final:
            dc = PolyChecker(P)
            out = open(a.out, 'w')
            out.write(json.dumps(dict(kind='header', sha=sha, budget=P['budget'])) + '\n'); out.flush()
            for k in [int(v) for v in a.only.split(',')]:
                r = rows[k]
                ts = time.time()
                m, info = dc.interval_min(r['t'], r['B'], r['r'])
                rec = dict(kind='interval', idx=k, min=m)
                if k in small:
                    pg = region(r)
                    if pg is not None:
                        mR, infoR = dc.poly_min(r['t'], r['B'], pg)
                        rec['minR'] = mR
                rec['sec'] = round(time.time() - ts, 2)
                out.write(json.dumps(rec) + '\n'); out.flush()
            out.close()
            print(json.dumps(dict(status='PART_DONE', n=len(a.only.split(',')))))
            sys.exit(0)
        per, perR = {}, {}
        for fn in a.parts.split(','):
            for line in open(fn):
                d = json.loads(line)
                if d.get('kind') == 'header':
                    chk(d['sha'] == sha, 'part file for a different certificate: %s' % fn)
                if d.get('kind') != 'interval':
                    continue
                per[d['idx']] = d['min']
                if 'minR' in d:
                    perR[d['idx']] = d['minR']
        chk(sorted(per) == list(range(len(rows))), 'missing intervals: %d of %d' % (len(per), len(rows)))
        for k in small:
            chk(k in perR or region(rows[k]) is None, 'missing region minimum at %d' % k)
        chk(len(perR) >= 1, 'no region minimum')
        GR = min(perR.values()); GA = min(per.values())
        M = P['budget']
        lhs = ns * GR + na * GA
        res = dict(sha=sha, M=M, Gamma_R=GR, Gamma_all=GA, lhs=lhs, surplus=lhs - M, n_region=len(perR),
                   argmin_R=min(perR, key=perR.get), argmin_all=min(per, key=per.get))
        chk(lhs > M, 'no surplus: %d' % (lhs - M))
        res['status'] = 'PASS'
        print(json.dumps(res))
        sys.exit(0)
    except Bad as e:
        print(json.dumps(dict(status='REJECTED', reason=str(e), sha=sha)))
        sys.exit(3)


if __name__ == '__main__':
    main()
