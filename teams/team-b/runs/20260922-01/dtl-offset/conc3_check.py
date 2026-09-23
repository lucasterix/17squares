"""Exact verification: every interior point of a tilted unit square is certified by a valid CONCURRENT
three-line rule (probe lines through the point, three of the four directions x, y, sigma = x+y,
delta = x-y), for given rational tilts.  Worker dtl-offset; Python 3.12 stdlib; never run with -O.

Mathematics (OFFSET.tex, Proposition 9 and the theorem 'concurrent three-line rules certify everything',
whose hand proof uses only the triples {x,y,sigma} (|m_x| >= |m_y|) and {x,y,delta}; this checker is an
independent exact cell-by-cell verification that allows all four triples).  Canonical frame: Q_a, c = cos a > s = sin a > 0
(every signed tilt reduces to this by a symmetry permuting the four line families).  For a triple tau and
m in int Q_a put W_j(m) = max(|<m,n_j>|, pl_j) (n_j in {(1,0),(0,1),(1,1),(1,-1)}; pl = (c-s)/2 for x,y and
pl = s for sigma, delta, in the non-unit coordinate <v,n_j>).  The concurrent rule of type tau at m
certifies m iff P_tau(m) = {|<v,n_j>| <= W_j, j in tau} lies in int Q_a, iff h_P(n_k) < 1/2 for the two
edge normals n_1 = (c,s), n_2 = (-s,c) of Q_a.  By LP duality
    h_P(n_k) = min over pairs {i,j} in tau of |alpha| W_i + |beta| W_j,   n_k = alpha n_i + beta n_j .
Cells: the lines <m,n_j> in {0, +-pl_j} cut Q_a into convex cells on which every W_j is affine, so every
pair bound b(m) is affine.  A cell K (closed) is VERIFIED by (tau, pair_1, pair_2) if for k = 1, 2 the
affine b_k satisfies b_k <= 1/2 at all vertices of K, b_k < 1/2 at every vertex not on bd Q, at the
midpoint of every edge not contained in bd Q, and at the centroid.  Then b_k < 1/2 on K minus bd Q (the
set {b_k = 1/2} cap K is a face of K; the tests exclude every face not contained in bd Q).  Cells that
no single choice verifies are bisected (recursively).  Every cell of the final subdivision is verified,
so every point of int Q_a is certified.

Usage: python conc3_check.py            (the four E1-class tilts of the witnesses)
       python conc3_check.py --grid N   (additionally the rational folds 2 atan(k/(8N)), k = 1..~3.3N)
"""
import sys
from fractions import Fraction as F

HALF = F(1, 2)
NRM = {'x': (1, 0), 'y': (0, 1), 's': (1, 1), 'd': (1, -1)}
TRIPLES = (('x', 'y', 's'), ('x', 'y', 'd'), ('x', 's', 'd'), ('y', 's', 'd'))


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def clip(P, n, off):
    out = []
    for k in range(len(P)):
        A, B = P[k], P[(k + 1) % len(P)]
        da, db = dot(A, n) - off, dot(B, n) - off
        if da <= 0:
            out.append(A)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
    res = []
    for v in out:
        if not res or res[-1] != v:
            res.append(v)
    while len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def area2(P):
    return sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P)))


def split(P, n, off):
    """two closed parts of P by the line <v,n> = off (only parts with positive area)"""
    A = clip(P, n, off)
    B = clip(P, (-n[0], -n[1]), -off)
    return [X for X in (A, B) if len(X) >= 3 and area2(X) != 0]


def solve2(ni, nj, n):
    det = ni[0] * nj[1] - ni[1] * nj[0]
    al = F(n[0] * nj[1] - n[1] * nj[0], 1) / det
    be = F(ni[0] * n[1] - ni[1] * n[0], 1) / det
    return al, be


class Checker:
    def __init__(self, c, s, triples=TRIPLES):
        assert c * c + s * s == 1 and c > s > 0
        self.c, self.s = c, s
        self.triples = triples
        self.n1, self.n2 = (c, s), (-s, c)
        self.pl = {'x': (c - s) / 2, 'y': (c - s) / 2, 's': s, 'd': s}
        h = HALF
        self.Q = [(c * u - s * v, s * u + c * v) for (u, v) in ((h, h), (-h, h), (-h, -h), (h, -h))]
        # pair coefficients
        self.coef = {}
        for tau in TRIPLES:
            for k, nk in ((1, self.n1), (2, self.n2)):
                lst = []
                for a in range(3):
                    for b in range(a + 1, 3):
                        i, j = tau[a], tau[b]
                        al, be = solve2(NRM[i], NRM[j], nk)
                        lst.append((i, j, abs(al), abs(be)))
                self.coef[(tau, k)] = lst
        self.stats = {'cells': 0, 'splits': 0, 'max_depth': 0}

    def on_bdQ(self, v):
        f1, f2 = dot(v, self.n1), dot(v, self.n2)
        return abs(f1) == HALF or abs(f2) == HALF

    def edge_on_bdQ(self, A, B):
        for n in (self.n1, self.n2):
            for sg in (1, -1):
                if dot(A, n) * sg == HALF and dot(B, n) * sg == HALF:
                    return True
        return False

    def W_affine(self, K):
        """per direction: function m -> W_j(m), affine on K (decided at the centroid)."""
        g = (sum(v[0] for v in K) / len(K), sum(v[1] for v in K) / len(K))
        W = {}
        for j, n in NRM.items():
            val = dot(g, n)
            if abs(val) >= self.pl[j]:
                sg = 1 if val > 0 else -1
                W[j] = ('lin', sg)
            else:
                W[j] = ('const', None)
            # consistency on the whole cell: the affine choice must equal max(|<m,n>|, pl) at the vertices
            for v in K:
                assert self.Wval(W[j], j, v) == max(abs(dot(v, n)), self.pl[j]), 'cell not aligned'
        return W, g

    def Wval(self, w, j, m):
        if w[0] == 'const':
            return self.pl[j]
        return w[1] * dot(m, NRM[j])

    def verify_cell(self, K):
        W, g = self.W_affine(K)
        pts = []          # (point, strict?)
        m = len(K)
        for k in range(m):
            A, B = K[k], K[(k + 1) % m]
            pts.append((A, not self.on_bdQ(A)))
            if not self.edge_on_bdQ(A, B):
                pts.append((((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), True))
        pts.append((g, True))

        def good(i, j, ai, bj):
            for (p, strict) in pts:
                b = ai * self.Wval(W[i], i, p) + bj * self.Wval(W[j], j, p)
                if b > HALF or (strict and b == HALF):
                    return False
            return True
        for tau in self.triples:
            ok = True
            for k in (1, 2):
                if not any(good(*pr) for pr in self.coef[(tau, k)]):
                    ok = False
                    break
            if ok:
                return tau
        return None

    def run(self, max_depth=30):
        cells = [self.Q]
        for j, n in NRM.items():
            for off in (0, self.pl[j], -self.pl[j]):
                new = []
                for K in cells:
                    new.extend(split(K, n, off))
                cells = new
        self.base_cells = len(cells)
        used = {}
        tot2 = F(0)
        stack = [(K, 0) for K in cells]
        while stack:
            K, dep = stack.pop()
            tau = self.verify_cell(K)
            if tau is not None:
                tot2 += abs(area2(K))
                self.stats['cells'] += 1
                self.stats['max_depth'] = max(self.stats['max_depth'], dep)
                used[tau] = used.get(tau, 0) + 1
                continue
            assert dep < max_depth, ('cell not verified at max depth', [tuple(map(float, v)) for v in K])
            self.stats['splits'] += 1
            xs = [v[0] for v in K]
            ys = [v[1] for v in K]
            if max(xs) - min(xs) >= max(ys) - min(ys):
                parts = split(K, (1, 0), (max(xs) + min(xs)) / 2)
            else:
                parts = split(K, (0, 1), (max(ys) + min(ys)) / 2)
            for P in parts:
                stack.append((P, dep + 1))
        # the verified cells tile Q (closed cells with disjoint interiors, obtained by successive splitting):
        # their total area equals area(Q) = 1
        assert tot2 == 2, 'verified cells do not tile Q'
        return used


def half_angle(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def canonical(c, s):
    """fold representative (cos a, sin a), a in (0, pi/4), of a signed rational tilt."""
    C, S = abs(c), abs(s)
    return (C, S) if C > S else (S, C)


def check(name, c, s):
    ca, sa = canonical(c, s)
    ch = Checker(ca, sa)
    used = ch.run()
    print('%-34s fold ~ %.4f deg: base cells %d, verified cells %d, bisections %d, max depth %d, triples used %s'
          % (name, __import__('math').degrees(__import__('math').atan2(float(sa), float(ca))), ch.base_cells,
             ch.stats['cells'], ch.stats['splits'], ch.stats['max_depth'],
             {''.join(k): v for k, v in sorted(used.items())}))


if __name__ == '__main__':
    tilts = [('theta_B = 2atan(37/79)', F(2436, 3805), F(2923, 3805)),
             ('theta_C = 2atan(43/130)', F(15051, 18749), F(11180, 18749)),
             ('theta_B# = 2atan(38167/81487)',) + half_angle(F(38167, 81487)),
             ('theta_C# = 2atan(31041/93794)',) + half_angle(F(31041, 93794))]
    for (name, c, s) in tilts:
        check(name, c, s)
    if '--grid' in sys.argv:
        N = int(sys.argv[sys.argv.index('--grid') + 1])
        k = 1
        while True:
            t = F(k, 8 * N)
            if t >= F(41421, 100000):      # tan(pi/8) ~ 0.414214
                break
            c, s = half_angle(t)
            check('grid t = %s' % t, c, s)
            k += 1
    # negative control: a single triple does not cover int Q (the checker must fail)
    c, s = canonical(F(15051, 18749), F(11180, 18749))
    try:
        Checker(c, s, triples=(('x', 'y', 's'),)).run(max_depth=12)
    except AssertionError as e:
        assert 'not verified' in str(e[0] if isinstance(e, tuple) else e.args[0][0])
        print('negative control: the single triple {x,y,sigma} leaves cells unverified (as it must)')
    else:
        raise AssertionError('negative control failed')
    print('CONC3: ALL CELLS VERIFIED')
