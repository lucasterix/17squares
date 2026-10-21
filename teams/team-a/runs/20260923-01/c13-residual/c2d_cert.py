"""c2d_cert.py -- exact two-dimensional branch-and-bound for a CONSTANT hole pattern P of R-C
(Theorem C2D in C13_RESIDUAL.md).

Relaxation R2D(P; B): four unit squares T_i with signed tilts sigma_i * t_i, t_i in B_i (degrees),
centres (x_i, y_i), such that
  (i)   T_i are pairwise interior-disjoint;
  (ii)  int T_i misses every occupied band box C_k x C_l, (k,l) not in P (each lies in a fixed core);
  (iii) RS rows with caps gamma + m_l and RS columns with caps gamma + m'_k (Lemma RS, profiles of P);
  (iv)  y_i, x_i in [w_i/2, V - w_i/2].
Every R-C packing whose hole pattern is the constant pattern P satisfies R2D(P; B) (Theorem C2D).
Certificate: a tree over 8 position intervals and the 16 sign patterns.  A node is REFUTED if
  * the y-cells violate RS rows, or the x-cells violate RS columns (exact chord lower bounds), or
  * some inner body K_i (a set contained in T_i for every parameter of the node) meets the interior
    of an occupied band box in positive area, or
  * two inner bodies K_i, K_j meet in positive area.
Inner body (Lemma INNER): for the tilt interval [a,b] choose a rational rotation phi (tan(phi/2)
rational) with a <= phi <= b, TD >= max |tan(t - phi)| over t in [a,b], lam = 1/(1+TD); then for
every t in [a,b] the square R_{sigma phi}(lam Q) lies in R_{sigma t} Q, and eroding by the centre
box (support r_x|n_x| + r_y|n_y|) gives K subset T for every centre in the box.
Nodes are split at the widest position interval (exact halves).  Heights sorted: y_1 <= ... <= y_4
(the squares have the same tilt interval; relabelling), so y-orders violating it are vacuous.
usage: python3 c2d_cert.py 'holes-json' a:b  [minwidth_exp] [maxnodes]
"""
from fractions import Fraction as Fr
import sys, json, time
from itertools import product
from c13r_kernel import V, s, d, h, gamma, TiltSet, tan_half_deg, trig_from_tau
from rslp_cert import RSInstance

def clip(poly, a, b, c):
    """keep a*x + b*y <= c (exact)."""
    out = []; n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        fp = a * P[0] + b * P[1] - c; fq = a * Q[0] + b * Q[1] - c
        if fp <= 0: out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def area2(poly):
    if len(poly) < 3: return Fr(0)
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                   for i in range(len(poly))))

def rect_poly(cx, cy, n1, n2, a1, a2):
    """{c + u n1 + v n2 : |u| <= a1, |v| <= a2} as a vertex list (counter-clockwise)."""
    pts = []
    for (u, v) in ((-a1, -a2), (a1, -a2), (a1, a2), (-a1, a2)):
        pts.append((cx + u * n1[0] + v * n2[0], cy + u * n1[1] + v * n2[1]))
    return pts

def poly_meets_poly(P, Q):
    """positive-area intersection of two convex polygons (Q given counter-clockwise)."""
    R = P
    n = len(Q)
    for i in range(n):
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % n]
        # inside of edge (x1,y1)->(x2,y2) for ccw polygon: cross >= 0  <=>  -(y2-y1)x + (x2-x1)y >= ...
        a = (y2 - y1); b = -(x2 - x1); c = a * x1 + b * y1
        R = clip(R, a, b, c)
        if len(R) < 3: return False
    return area2(R) > 0

class TiltRot:
    """rational mid rotation and TD for the tilt interval [a,b] (degrees)."""
    def __init__(self, a, b):
        a = Fr(a); b = Fr(b)
        tl = tan_half_deg(a)[1]; th = tan_half_deg(b)[0]     # tau inside [tan(a/2), tan(b/2)]
        tau = (tl + th) / 2
        tau = Fr(round(tau * 10 ** 6), 10 ** 6)
        assert tl <= tau <= th
        self.c, self.sn = trig_from_tau(tau)                  # angle phi in [a,b]
        T = self.sn / self.c
        # rational bounds tan(a) >= TA_lo, tan(b) <= TB_hi from half-angle bounds (tan monotone)
        ta_lo = tan_half_deg(a)[0]; tb_hi = tan_half_deg(b)[1]
        TA = 2 * ta_lo / (1 - ta_lo ** 2)                     # <= tan a
        TB = 2 * tb_hi / (1 - tb_hi ** 2)                     # >= tan b
        TD = max((TB - T) / (1 + TB * T), (T - TA) / (1 + T * TA))
        assert TD >= 0
        self.lam = 1 / (1 + TD)

class C2D:
    def __init__(self, holes, a, b, NL=48, min_w_exp=10, max_nodes=2_000_000, time_limit=3000):
        self.holes = set(holes)
        self.rowm = tuple(sum(1 for (k, l) in holes if l == r) for r in range(4))
        self.colm = tuple(sum(1 for (k, l) in holes if k == c) for c in range(4))
        box = (Fr(a), Fr(b))
        self.RSr = RSInstance(self.rowm, [box] * 4, NL)
        self.RSc = RSInstance(self.colm, [box] * 4, NL)
        self.rot = TiltRot(*box)
        self.boxes = []
        for k in range(4):
            for l in range(4):
                if (k, l) not in self.holes:
                    x0, x1, y0, y1 = k * s + d, (k + 1) * s, l * s + d, (l + 1) * s
                    self.boxes.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        self.min_w = Fr(1, 2 ** min_w_exp)
        self.max_nodes = max_nodes; self.time_limit = time_limit
        self.nodes = 0; self.Kcache = {}

    def inner(self, xc, yc, sg):
        key = (xc, yc, sg)
        if key in self.Kcache: return self.Kcache[key]
        c, sn, lam = self.rot.c, self.rot.sn * sg, self.rot.lam
        n1 = (c, sn); n2 = (-sn, c)
        rx = (xc[1] - xc[0]) / 2; ry = (yc[1] - yc[0]) / 2
        cx = (xc[0] + xc[1]) / 2; cy = (yc[0] + yc[1]) / 2
        a1 = lam / 2 - (rx * abs(n1[0]) + ry * abs(n1[1]))
        a2 = lam / 2 - (rx * abs(n2[0]) + ry * abs(n2[1]))
        K = rect_poly(cx, cy, n1, n2, a1, a2) if (a1 > 0 and a2 > 0) else None
        self.Kcache[key] = K
        return K

    def refuted(self, ys, xs, sg):
        if self.RSr.vacuous(ys) or self.RSr.refuted(ys): return True
        if self.RSc.refuted(xs): return True
        Ks = [self.inner(xs[i], ys[i], sg[i]) for i in range(4)]
        for K in Ks:
            if K is None: continue
            for B in self.boxes:
                if poly_meets_poly(K, B): return True
        for i in range(4):
            for j in range(i + 1, 4):
                if Ks[i] is not None and Ks[j] is not None and poly_meets_poly(Ks[i], Ks[j]):
                    return True
        return False

    def run(self):
        t0 = time.time()
        yr = self.RSr.yrange(0)
        for sg in product((1, -1), repeat=4):
            stack = [(tuple([yr] * 4), tuple([yr] * 4))]
            while stack:
                self.nodes += 1
                if self.nodes > self.max_nodes or time.time() - t0 > self.time_limit:
                    return False, ('LIMIT', sg)
                ys, xs = stack.pop()
                if self.refuted(ys, xs, sg): continue
                ws = [c[1] - c[0] for c in ys + xs]
                i = max(range(8), key=lambda k: ws[k])
                if ws[i] < self.min_w:
                    return False, ('UNREFUTED', sg, [tuple(map(float, c)) for c in ys + xs])
                cells = list(ys + xs); a, b = cells[i]; mid = (a + b) / 2
                for half in ((a, mid), (mid, b)):
                    nc = list(cells); nc[i] = half
                    stack.append((tuple(nc[:4]), tuple(nc[4:])))
        return True, 'OK'

if __name__ == '__main__':
    holes = [tuple(x) for x in json.loads(sys.argv[1])]
    a, b = sys.argv[2].split(':')
    mw = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    mn = int(sys.argv[4]) if len(sys.argv) > 4 else 2_000_000
    inst = C2D(holes, Fr(a), Fr(b), 48, mw, mn)
    t = time.time(); ok, info = inst.run()
    print('C2D', sys.argv[1], sys.argv[2], 'PASS' if ok else 'FAIL', 'nodes=%d' % inst.nodes,
          'secs=%.1f' % (time.time() - t), '' if ok else str(info)[:300])
