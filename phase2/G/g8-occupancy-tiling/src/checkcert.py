# checkcert.py -- g8: INDEPENDENT checker of tile-set infeasibility certificates (second code path).
# Differences to the prover (tileprove.py): boxes are Fraction tuples (no dyadic integer encoding), the
# leaf test is the maximum of squared distances over all 16 corner pairs (not the max-gap formula), the
# threshold is compared as Fractions (1/h^2), and the tree is replayed recursively from the token string.
# Exit code 0 iff every certificate in the input file verifies; 3 otherwise.
import sys, json
from fractions import Fraction as Fr

def corners(b):
    return [(b[0], b[2]), (b[0], b[3]), (b[1], b[2]), (b[1], b[3])]

def maxd2(b1, b2):
    return max((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p in corners(b1) for q in corners(b2))

def check(cells, h, cert):
    thr = 1 / (Fr(h) ** 2)          # tile units: need maxdist^2 < 1/h^2 to close a leaf
    toks = cert.split()
    pos = [0]
    leaves = [0]
    def rec(boxes):
        if pos[0] >= len(toks):
            raise ValueError('certificate ends early')
        t = toks[pos[0]]; pos[0] += 1
        if t[0] == 'L':
            i, j = map(int, t[1:].split(','))
            if i == j or not (0 <= i < len(boxes) and 0 <= j < len(boxes)):
                raise ValueError('bad leaf')
            if not maxd2(boxes[i], boxes[j]) < thr:
                raise ValueError('leaf pair not closed: %s' % t)
            leaves[0] += 1
            return
        if t[0] != 'S':
            raise ValueError('bad token %s' % t)
        p = int(t[1:-1]); ax = t[-1]
        b = boxes[p]
        if ax == 'x':
            m = (b[0] + b[1]) / 2
            c1 = (b[0], m, b[2], b[3]); c2 = (m, b[1], b[2], b[3])
        elif ax == 'y':
            m = (b[2] + b[3]) / 2
            c1 = (b[0], b[1], b[2], m); c2 = (b[0], b[1], m, b[3])
        else:
            raise ValueError('bad axis')
        for c in (c1, c2):
            bb = list(boxes); bb[p] = c
            rec(bb)
    sys.setrecursionlimit(100000)
    boxes = [(Fr(a), Fr(a + 1), Fr(b), Fr(b + 1)) for a, b in cells]
    rec(boxes)
    if pos[0] != len(toks):
        raise ValueError('trailing tokens')
    return leaves[0]

def main():
    d = json.load(open(sys.argv[1]))
    h = Fr(d['h'])
    ok = bad = 0
    for rec_ in d['minimal']:
        try:
            nl = check([tuple(c) for c in rec_['cells']], h, rec_['cert'])
            ok += 1
        except Exception as e:
            bad += 1
            print('FAIL', rec_['cells'], e)
    print('verified %d  failed %d  (h=%s)' % (ok, bad, d['h']))
    sys.exit(0 if bad == 0 and ok > 0 else 3)

if __name__ == '__main__':
    main()
