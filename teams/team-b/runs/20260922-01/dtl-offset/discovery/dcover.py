# DISCOVERY ONLY (floats): which points of a tilted square are certified by
#  (a) two-line offset rules (Z axis frame, D diagonal frame), (b) the octagon O,
#  (c) concurrent three-line rules (four triples of the directions x, y, sigma=x+y, delta=x-y).
import math, random, sys
import dgeom as G

# coordinates: x, y, sigma = x+y, delta = x-y ; normals (not unit) and plateau half-widths in these units
def plateaus(c, s):
    C, S = abs(c), abs(s)
    Cm, Sm = max(C, S), min(C, S)
    pa = (Cm - Sm) / 2          # axis plateau half-width (x and y units)
    pd = Sm                     # diagonal plateau half-width in sigma/delta units
    return {'x': pa, 'y': pa, 's': pd, 'd': pd}

NORM = {'x': (1, 0), 'y': (0, 1), 's': (1, 1), 'd': (1, -1)}


def inside_open(v, c, s, tol=0.0):
    return abs(c * v[0] + s * v[1]) < 0.5 - tol and abs(-s * v[0] + c * v[1]) < 0.5 - tol


def conc_certified(m, c, s, triple):
    pl = plateaus(c, s)
    P = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
    for k in triple:
        n = NORM[k]
        W = max(abs(m[0] * n[0] + m[1] * n[1]), pl[k])
        P = G.clip_half(P, n, W)
        P = G.clip_half(P, (-n[0], -n[1]), W)
    return all(inside_open(v, c, s) for v in P)


def in_poly(m, P):
    for k in range(len(P)):
        A, B = P[k], P[(k + 1) % len(P)]
        if (B[0] - A[0]) * (m[1] - A[1]) - (B[1] - A[1]) * (m[0] - A[0]) <= 0:
            return False
    return True


if __name__ == '__main__':
    random.seed(1)
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    for (c, s) in ((2436 / 3805, 2923 / 3805), (15051 / 18749, 11180 / 18749), (math.cos(0.3), math.sin(0.3)), (math.cos(0.1), math.sin(0.1))):
        pcs = G.pieces(c, s)
        Q = pcs['Q']
        cnt = {'Z': 0, 'D': 0, 'O': 0, 'ZDO': 0, 'conc': 0, 'all': 0}
        tot = 0
        miss = []
        while tot < N:
            m = (random.uniform(-.75, .75), random.uniform(-.75, .75))
            if not inside_open(m, c, s):
                continue
            tot += 1
            z = in_poly(m, pcs['Z'])
            d = in_poly(m, pcs['D'])
            o = in_poly(m, pcs['O'])
            cc = any(conc_certified(m, c, s, tr) for tr in (('x', 'y', 's'), ('x', 'y', 'd'), ('x', 's', 'd'), ('y', 's', 'd')))
            cnt['Z'] += z
            cnt['D'] += d
            cnt['O'] += o
            cnt['ZDO'] += (z or d or o)
            cnt['conc'] += cc
            cnt['all'] += (z or d or o or cc)
            if not (z or d or cc):
                miss.append(m)
        print('tilt %.3f deg:' % math.degrees(math.atan2(s, c)), {k: round(v / tot, 4) for k, v in cnt.items()}, 'uncertified (Z,D,conc) samples:', len(miss), miss[:3])
