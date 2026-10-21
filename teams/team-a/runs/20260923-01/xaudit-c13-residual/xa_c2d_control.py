"""xa_c2d_control.py -- negative controls for xa_c2d.py (soundness: feasible points are never refuted).

(a) Geometry: the exact level-A configuration W-H (holes (0,0),(1,1),(2,2); four disjoint squares
    avoiding the 13 occupied boxes) must not be refuted by the single-box or pair tests of xa_c2d
    on any nested cell containing it (tilt cells containing the true tilts, centre cells of widths
    2^-3 .. 2^-12 containing the true centres).
(b) Integer SAT vs polygon SAT (xk.interiors_meet) on 3000 random body pairs and box tests, and
    inner bodies inside the actual squares (500 random instances).
prints XA_C2D_CONTROL PASS
"""
from fractions import Fraction as Fr
import json, os, random, math
import xk, xa_c2d

HERE = os.path.dirname(os.path.abspath(__file__))
G = xa_c2d.G

def wh_control():
    D = json.load(open(os.path.join(HERE, '..', 'c13-residual', 'witness_H_levelA.json')))
    holes = [tuple(x) for x in D['holes']]
    sq = []
    for q in D['squares']:
        tau = Fr(q['tau']); t = 2 * math.degrees(math.atan(float(tau)))
        sq.append((Fr(q['x']), Fr(q['y']), tau, q['sign'], t))
    boxes = []
    for (_, _, tau, _, t) in sq:
        a = Fr(math.floor(t * 4), 4); b = a + Fr(1, 4)
        assert xk.tau_below(b) >= tau >= xk.tau_above(a)       # the true tilt lies in [a,b]
        boxes.append((a, b))
    X = xa_c2d.C2D(holes, boxes, 4, 12)
    n = 0
    for e in range(3, 13):
        w = G >> e
        sts = []
        for i, (x, y, tau, sg, t) in enumerate(sq):
            xi = (x * G).numerator // (x * G).denominator; yi = (y * G).numerator // (y * G).denominator
            xc = (xi - w // 2, xi - w // 2 + w); yc = (yi - w // 3, yi - w // 3 + w)
            sts.append((sg, 0, 0, xc, yc))
        for i in range(4):
            assert not X.single_bad(i, sts[i]), (e, i)
            for j in range(i + 1, 4):
                assert not X.pair_bad(i, sts[i], j, sts[j]), (e, i, j)
        n += 1
    return n

def verts(B):
    den = 2 * G * B.D
    n1 = (Fr(B.C, B.D), Fr(B.S, B.D)); n2 = (-n1[1], n1[0])
    return xk.rect(Fr(B.X, 2 * G), Fr(B.Y, 2 * G), n1, n2, Fr(B.A1, den), Fr(B.A2, den))

def random_control():
    X = xa_c2d.C2D([(1, 1), (1, 2), (2, 2)], [(Fr(559, 50), Fr(12)), (Fr(87, 10), Fr(12)), (Fr(31, 5), Fr(12)), (Fr(89, 100), Fr(12))], 4, 12)
    rnd = random.Random(7)
    n = 0
    for _ in range(3000):
        sts = []
        for i in range(2):
            lev = rnd.randrange(0, 4); idx = rnd.randrange(0, 2 ** lev)
            x0 = rnd.randrange(G // 2, 4 * G); y0 = rnd.randrange(G // 2, 4 * G)
            sts.append((rnd.choice((1, -1)), lev, idx, (x0, x0 + rnd.randrange(1, G // 8)), (y0, y0 + rnd.randrange(1, G // 8))))
        if rnd.random() < 0.5:
            s1 = sts[1]; x0 = sts[0][3][0] + rnd.randrange(-G, G); y0 = sts[0][4][0] + rnd.randrange(-G, G)
            sts[1] = (s1[0], s1[1], s1[2], (x0, x0 + s1[3][1] - s1[3][0]), (y0, y0 + s1[4][1] - s1[4][0]))
        A = X.body(0, sts[0]); B = X.body(3, sts[1])
        if A is None or B is None: continue
        assert xa_c2d.ipair_meet(A, B) == xk.interiors_meet(verts(A), verts(B))
        for (x0, x1, y0, y1) in X.occ:
            assert xa_c2d.box_meet(A, x0, x1, y0, y1) == xk.interiors_meet(verts(A), [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        n += 1
    m = 0
    for _ in range(500):
        i = rnd.randrange(4); lev = rnd.randrange(0, 5); idx = rnd.randrange(0, 2 ** lev)
        x0 = rnd.randrange(G // 2, 4 * G); y0 = rnd.randrange(G // 2, 4 * G); wx = rnd.randrange(1, G // 16); wy = rnd.randrange(1, G // 16)
        sg = rnd.choice((1, -1)); st = (sg, lev, idx, (x0, x0 + wx), (y0, y0 + wy))
        B = X.body(i, st)
        if B is None: continue
        a, b = X.tb(i, lev, idx)
        lo, hi = xk.tau_above(a), xk.tau_below(b)
        tau = lo + (hi - lo) * Fr(rnd.randrange(0, 1001), 1000); c, sn = xk.cs(tau)
        zx = Fr(x0, G) + Fr(wx, G) * Fr(rnd.randrange(0, 1001), 1000); zy = Fr(y0, G) + Fr(wy, G) * Fr(rnd.randrange(0, 1001), 1000)
        e1 = (c, sg * sn); e2 = (-sg * sn, c)
        for (px, py) in verts(B):
            assert abs((px - zx) * e1[0] + (py - zy) * e1[1]) <= Fr(1, 2) and abs((px - zx) * e2[0] + (py - zy) * e2[1]) <= Fr(1, 2)
        m += 1
    return n, m

if __name__ == '__main__':
    print('(a) W-H cells never refuted by box/pair tests at', wh_control(), 'resolutions')
    print('(b) integer SAT == polygon SAT on %d random pairs (+13 box tests each); inner bodies inside squares: %d' % random_control())
    print('XA_C2D_CONTROL PASS')
