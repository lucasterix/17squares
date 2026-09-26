"""
g10 SECOND CHECKER for node certificates (independent code path: mpmath.iv intervals + Fractions;
no import from src/).  Usage:  python check_node.py cert.json [target_rational]
Exit 0 iff the certificate proves: every packing of n unit squares (closed, disjoint interiors,
contact allowed) in [0,L]^2 whose centres/angles lie in the node box satisfies L > target.

What is re-verified from scratch:
  (a) every row is re-derived from the lemma formulas (WALL, PAIR-LIN, PAR) with the stored lines;
  (b) every stored line is a certified underestimator (endpoint + kink test, Lemma CHORD);
  (c) every option claimed impossible is re-proved impossible by an interval octagon test;
  (d) branch nodes cover all options not provably impossible;
  (e) every leaf: exact safe dual bound (opt) > target, or exact Farkas value > 0 (inf).
"""
import sys
import json
from fractions import Fraction as Q
from mpmath import iv, mpf

iv.prec = 130


def I(q):
    q = Q(q)
    return iv.mpf(q.numerator) / iv.mpf(q.denominator)


def Ihull(lo, hi):
    a, b = I(lo), I(hi)
    return iv.mpf([a.a, b.b])


def pyth(t):
    t = Q(t)
    d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def nrm(c, s, k):
    return [(c, s), (-s, c), (-c, -s), (s, -c)][k % 4]


def perp(n):
    return (-n[1], n[0])


def omega_iv(c0, s0, e):
    ce, se = iv.cos(e), iv.sin(e)
    return abs(I(c0) * ce - I(s0) * se) + abs(I(s0) * ce + I(c0) * se)


def phi_iv(c0, s0):
    return iv.atan2(I(s0), I(c0))


def line_ok(c0, s0, a, b, lo, hi, scale, shift):
    """shift + scale*omega(phi0+e) >= a + b e on [lo,hi]; concavity between kinks (omega''=-omega)."""
    lo, hi, a, b = Q(lo), Q(hi), Q(a), Q(b)
    for e in (lo, hi):
        v = I(shift) + I(scale) * omega_iv(c0, s0, I(e)) - (I(a) + I(b) * I(e))
        if not (v.a >= 0):
            return False
    phi0 = phi_iv(c0, s0)
    half = iv.pi / 2
    import math
    pf = math.atan2(float(s0), float(c0))
    for k in range(math.floor((pf + float(lo)) / (math.pi / 2)) - 2, math.ceil((pf + float(hi)) / (math.pi / 2)) + 3):
        es = k * half - phi0
        if es.b < I(lo).a or es.a > I(hi).b:
            continue
        v = I(shift) + I(scale) - (I(a) + I(b) * es)
        if not (v.a >= 0):
            return False
    return True


class Chk:
    def __init__(self, cert):
        self.c = cert
        self.n = cert['n']
        self.X = [Q(v) for v in cert['X']]
        self.Y = [Q(v) for v in cert['Y']]
        self.t = [Q(v) for v in cert['t']]
        self.cs = [pyth(t) for t in self.t]
        self.r = [Q(v) for v in cert['r']]
        self.w = [Q(v) for v in cert['w']]
        self.Lmax = Q(cert['Lmax'])
        self.WL = {int(i): [(Q(a), Q(b)) for a, b in L] for i, L in cert.get('wall_lines', {}).items()}
        self.HL = {tuple(int(u) for u in k.split(',')): [(Q(a), Q(b)) for a, b in L]
                   for k, L in cert.get('H_lines', {}).items()}
        self.fail = []

    # ---- box data
    def rng(self, i, j, v):
        R = self.r[i] + self.r[j]
        m = v[0] * (self.X[j] - self.X[i]) + v[1] * (self.Y[j] - self.Y[i])
        h = (abs(v[0]) + abs(v[1])) * R
        return m - h, m + h

    def cd(self, i, j):
        ci, si = self.cs[i]; cj, sj = self.cs[j]
        return ci * cj + si * sj, si * cj - ci * sj

    def impossible(self, i, j, p, k, nsub=8):
        c, s = self.cs[p]
        n0 = nrm(c, s, k); t0 = perp(n0)
        XL, XU = self.rng(i, j, n0); YL, YU = self.rng(i, j, t0)
        Xb, Yb = Ihull(XL, XU), Ihull(YL, YU)
        wp = self.w[p]
        ub = None
        for q in range(nsub):
            e = Ihull(-wp + 2 * wp * q / nsub, -wp + 2 * wp * (q + 1) / nsub)
            v = iv.cos(e) * Xb + iv.sin(e) * Yb
            ub = v.b if ub is None or v.b > ub else ub
        cd, sd = self.cd(i, j)
        W = self.w[i] + self.w[j]
        hl = None
        for q in range(nsub):
            e = Ihull(-W + 2 * W * q / nsub, -W + 2 * W * (q + 1) / nsub)
            hv = (1 + omega_iv(cd, sd, e)) / 2
            hl = hv.a if hl is None or hv.a < hl else hl
        return hl > ub

    def group_ok(self, i, j, grp):
        if len(grp) == 1:
            return True
        if len(grp) != 2:
            return False
        (p1, k1), (p2, k2) = grp
        if p1 == p2 or {p1, p2} != {i, j}:
            return False
        return nrm(*self.cs[p1], k1) == nrm(*self.cs[p2], k2)

    # ---- rows (Fraction coefficients over keys ('x',i),('y',i),('e',i),('L',))
    def wall_rows(self):
        rows = {}
        for i in range(self.n):
            lines = self.WL[i]
            for li, (a, b) in enumerate(lines):
                rows[json.dumps(['WL', i, li])] = ({('x', i): Q(1), ('e', i): -b}, a)
                rows[json.dumps(['WR', i, li])] = ({('L',): Q(1), ('x', i): Q(-1), ('e', i): -b}, a)
                rows[json.dumps(['WB', i, li])] = ({('y', i): Q(1), ('e', i): -b}, a)
                rows[json.dumps(['WT', i, li])] = ({('L',): Q(1), ('y', i): Q(-1), ('e', i): -b}, a)
        return rows

    def lincomb(self, i, j, vx, vy):
        return {('x', j): vx, ('y', j): vy, ('x', i): -vx, ('y', i): -vy}

    def pair_rows(self, i, j, p, k):
        """Lemma PAIR-LIN: X + M_f(e_p, Y) + C >= a + b (e_i - e_j)"""
        c, s = self.cs[p]
        n0 = nrm(c, s, k); t0 = perp(n0)
        XL, XU = self.rng(i, j, n0); YL, YU = self.rng(i, j, t0)
        w = self.w[p]
        C = w * w / 2 * max(Q(0), -XL) + w ** 3 / 6 * max(abs(YL), abs(YU))
        rows = {}
        for li, (a, b) in enumerate(self.HL[(i, j)]):
            for f in (1, 2):
                if f == 1:   # e Y <= w Y + e Y_L - w Y_L
                    row = self.lincomb(i, j, n0[0] + w * t0[0], n0[1] + w * t0[1])
                    row[('e', p)] = row.get(('e', p), Q(0)) + YL
                    rhs = a - C + w * YL
                else:        # e Y <= -w Y + e Y_U + w Y_U
                    row = self.lincomb(i, j, n0[0] - w * t0[0], n0[1] - w * t0[1])
                    row[('e', p)] = row.get(('e', p), Q(0)) + YU
                    rhs = a - C - w * YU
                row[('e', i)] = row.get(('e', i), Q(0)) - b
                row[('e', j)] = row.get(('e', j), Q(0)) + b
                rows[json.dumps(['P', i, j, p, k, f, li])] = (row, rhs)
        return rows

    def par_rows(self, i, j, grp):
        """Lemma PAR"""
        (p0, k0) = grp[0]
        c, s = self.cs[p0]
        n0 = nrm(c, s, k0); t0 = perp(n0)
        XL, XU = self.rng(i, j, n0); YL, YU = self.rng(i, j, t0)
        wi, wj = self.w[i], self.w[j]
        D = wi + wj; ws = D / 2; wm = max(wi, wj)
        Ym = max(abs(YL), abs(YU))
        E = D * D / 4 + D ** 3 / 12 + wm * wm / 2 * max(Q(0), -XL) + wm ** 3 / 6 * Ym
        kap = 1 - Ym
        rows = {}
        for f in (1, 2):
            sg = 1 if f == 1 else -1
            base = self.lincomb(i, j, n0[0] + sg * ws * t0[0], n0[1] + sg * ws * t0[1])
            Yb = YL if f == 1 else YU
            base[('e', i)] = base.get(('e', i), Q(0)) + Yb / 2
            base[('e', j)] = base.get(('e', j), Q(0)) + Yb / 2
            rhs = 1 - E + (ws * YL if f == 1 else -ws * YU)
            if kap >= 0:
                for sig in (1, -1):
                    row = dict(base)
                    row[('e', i)] = row.get(('e', i), Q(0)) - sig * kap / 2
                    row[('e', j)] = row.get(('e', j), Q(0)) + sig * kap / 2
                    rows[json.dumps(['PAR', i, j, k0, f, sig])] = (row, rhs)
            else:
                rows[json.dumps(['PAR', i, j, k0, f, 0])] = (dict(base), rhs + kap / 2 * D)
        return rows

    def par2_rows(self, i, j, grp):
        """Lemma PAR2: H(d) >= 1 + |d|/2 - d^2/4 - |d|^3/12 >= 1 + |d|(1/2 - D/4 - D^2/12) for |d| <= D."""
        (p0, k0) = grp[0]
        c, s = self.cs[p0]
        n0 = nrm(c, s, k0); t0 = perp(n0)
        XL, XU = self.rng(i, j, n0); YL, YU = self.rng(i, j, t0)
        D = self.w[i] + self.w[j]; ws = D / 2; wm = max(self.w[i], self.w[j])
        Ym = max(abs(YL), abs(YU))
        C = wm * wm / 2 * max(Q(0), -XL) + wm ** 3 / 6 * Ym
        k2 = (1 - Ym) / 2 - D / 4 - D * D / 12
        rows = {}
        for f in (1, 2):
            if f == 1:
                base = self.lincomb(i, j, n0[0] + ws * t0[0], n0[1] + ws * t0[1]); Yb = YL; rhs = 1 - C + ws * YL
            else:
                base = self.lincomb(i, j, n0[0] - ws * t0[0], n0[1] - ws * t0[1]); Yb = YU; rhs = 1 - C - ws * YU
            base[('e', i)] = base.get(('e', i), Q(0)) + Yb / 2
            base[('e', j)] = base.get(('e', j), Q(0)) + Yb / 2
            if k2 >= 0:
                for sig in (1, -1):
                    row = dict(base)
                    row[('e', i)] -= sig * k2
                    row[('e', j)] += sig * k2
                    rows[json.dumps(['PAR2', i, j, k0, f, sig])] = (row, rhs)
            else:
                rows[json.dumps(['PAR2', i, j, k0, f, 0])] = (dict(base), rhs + k2 * D)
        return rows

    def grp_rows(self, i, j, grp):
        if len(grp) == 1:
            return self.pair_rows(i, j, *grp[0])
        if self.c.get('parver', 1) == 2:
            return self.par2_rows(i, j, grp)
        return self.par_rows(i, j, grp)

    def bounds(self):
        lo, hi = {}, {}
        for i in range(self.n):
            lo[('x', i)] = self.X[i] - self.r[i]; hi[('x', i)] = self.X[i] + self.r[i]
            lo[('y', i)] = self.Y[i] - self.r[i]; hi[('y', i)] = self.Y[i] + self.r[i]
            lo[('e', i)] = -self.w[i]; hi[('e', i)] = self.w[i]
        lo[('L',)] = Q(0); hi[('L',)] = self.Lmax
        return lo, hi

    def safe(self, rows, mult, farkas=False):
        lo, hi = self.bounds()
        best = None
        for sgn in ((1,) if not farkas else (1, -1)):
            r = {k: Q(0) for k in lo}
            if not farkas:
                r[('L',)] = Q(1)
            val = Q(0)
            for tag, m in mult.items():
                y = Q(m) * sgn
                if y <= 0:
                    continue
                if tag not in rows:
                    self.fail.append('multiplier on unknown row ' + tag)
                    return None
                row, rhs = rows[tag]
                val += y * rhs
                for k, a in row.items():
                    r[k] -= y * a
            for k in lo:
                val += min(r[k] * lo[k], r[k] * hi[k])
            best = val if best is None or val > best else best
        return best

    def all_options(self, i, j):
        return [(p, k) for p in (i, j) for k in range(4)]

    def check(self, target):
        target = Q(target)
        c = self.c
        # (b) lines
        for i in range(self.n):
            if i not in self.WL:
                self.fail.append('missing wall lines %d' % i); continue
            c0, s0 = self.cs[i]
            for (a, b) in self.WL[i]:
                if not line_ok(c0, s0, a, b, -self.w[i], self.w[i], Q(1, 2), Q(0)):
                    self.fail.append('wall line %d' % i)
        for (i, j), L in self.HL.items():
            cd, sd = self.cd(i, j)
            W = self.w[i] + self.w[j]
            for (a, b) in L:
                if not line_ok(cd, sd, a, b, -W, W, Q(1, 2), Q(1, 2)):
                    self.fail.append('H line %d,%d' % (i, j))
        # (c) forced pairs
        base = self.wall_rows()
        seen = set()
        for i, j, grp in c['forced']:
            grp = [tuple(o) for o in grp]
            seen.add((i, j))
            if not self.group_ok(i, j, grp):
                self.fail.append('bad group %d,%d' % (i, j))
            for o in self.all_options(i, j):
                if o not in grp and not self.impossible(i, j, *o):
                    self.fail.append('forced pair %d,%d option %s not impossible' % (i, j, o))
            base.update(self.grp_rows(i, j, grp))
        # (d)+(e) tree
        leaves = {'opt': 0, 'inf': 0}
        minb = [None]

        def walk(nd, rows):
            if 'leaf' in nd:
                if nd['leaf'] == 'opt':
                    b = self.safe(rows, nd['mult'])
                    leaves['opt'] += 1
                    if b is None or not (b > target):
                        self.fail.append('leaf bound %s <= target' % (float(b) if b is not None else None))
                    elif minb[0] is None or b < minb[0]:
                        minb[0] = b
                elif nd['leaf'] == 'inf':
                    fv = self.safe(rows, nd['mult'], farkas=True)
                    leaves['inf'] += 1
                    if fv is None or not (fv > 0):
                        self.fail.append('farkas leaf not certified')
                else:
                    self.fail.append('unknown leaf ' + str(nd['leaf']))
                return
            i, j = nd['branch']
            covered = set()
            for kid in nd['kids']:
                g = [tuple(o) for o in kid['group']]
                if not self.group_ok(i, j, g):
                    self.fail.append('bad branch group')
                covered.update(g)
            for o in self.all_options(i, j):
                if o not in covered and not self.impossible(i, j, *o):
                    self.fail.append('branch %d,%d misses possible option %s' % (i, j, o))
            for kid in nd['kids']:
                g = [tuple(o) for o in kid['group']]
                r2 = dict(rows)
                r2.update(self.grp_rows(i, j, g))
                walk(kid['sub'], r2)

        if 'tree' not in c:
            self.fail.append('no tree')
        elif c['tree'].get('leaf') == 'empty':
            i, j = c['tree']['pair']
            for o in self.all_options(i, j):
                if not self.impossible(i, j, *o):
                    self.fail.append('empty pair has possible option')
        else:
            walk(c['tree'], base)
        return leaves, minb[0]


def main():
    cert = json.load(open(sys.argv[1]))
    target = Q(sys.argv[2]) if len(sys.argv) > 2 else Q(6516737830346070288263373431971037812025159,
                                                         1393796574908163946345982392040522594123776)
    ch = Chk(cert)
    leaves, mb = ch.check(target)
    ok = not ch.fail
    print(json.dumps({'cert': sys.argv[1], 'name': cert.get('name'), 'ok': ok, 'leaves': leaves,
                      'min_leaf_bound': (float(mb) if mb is not None else None),
                      'target': float(target), 'nfail': len(ch.fail), 'fail_sample': ch.fail[:5]}))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
