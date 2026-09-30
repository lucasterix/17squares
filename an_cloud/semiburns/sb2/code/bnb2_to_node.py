"""Convert a bnb2/B2 node (all classes n=1, boxes at side T in STRETCHED coordinates, angle classes (k0,k1,signs) with
t = k/6000 (THI=20711/50000 for k>=2486)) into sb_handover nodes in ACTUAL coordinates for L in [L_min, T]:
positions [x0*L_min/T, x1] (valid for x0 >= 0, since x = xi*L/T with L/T in [L_min/T, 1]), angles outward-rounded
rational radians. Uses Kleddamag's L_min = 466001/100000 (EXTERN). Classes with two signs and k0>0 (not wrap45) give
two angle pieces -> the product of pieces is returned as several nodes.
CENTRED placement (default, sb1 SCHNITTSTELLE-style): the actual packing P (side L in [L_min, T]) is translated by
t = ((T-L)/2, (T-L)/2) in [0, L*-L]^2; P+t is a packing in [0, L']^2 with L' = (T+L)/2 <= T < L*, so Theorem SEMI-Burns
applies to P+t. Coordinates: x' = xi*L/T + (T-L)/2 (linear in L) -> x' in hull of the two endpoints L = L_min, L = T;
the transfer loss is <= (T-L_min)(T-1)/(2T) = 0.0061 instead of 0.0139 (anchored).  --anchored gives the old map.
usage: bnb2_to_node.py NODE.json OUTPREFIX [--anchored] -> writes OUTPREFIX_<i>.json, prints their names"""
import sys, json, math, itertools
from fractions import Fraction as Q
import flint
flint.ctx.prec = 200
T = Q(4675530093604551, 10**15); LMIN = Q(466001, 100000); THI = Q(20711, 50000)
DEN = 10 ** 15


def tang(k):
    return THI if k >= 2486 else Q(k, 6000)


def a2(t):   # 2 atan(t) as arb
    return 2 * (flint.arb(t.numerator) / flint.arb(t.denominator)).atan()


def dn(x):
    return Q(math.floor(float(x.lower()) * DEN) - 1, DEN)


def up(x):
    return Q(math.ceil(float(x.upper()) * DEN) + 1, DEN)


def pieces(c):
    a, b = tang(c['k0']), tang(c['k1']); s = c['signs']
    A, B = a2(a), a2(b); hp = flint.arb.pi() / 2
    if len(s) == 1:
        return [(dn(A), up(B))] if s[0] > 0 else [(dn(-B), up(-A))]
    if c['k0'] == 0:
        return [(dn(-B), up(B))]
    if c['k1'] >= 2486:                      # |theta| in [a, 45deg], both signs: contiguous modulo pi/2
        return [(dn(A), up(hp - A))]
    return [(dn(A), up(B)), (dn(-B), up(-A))]


def main():
    d = json.load(open(sys.argv[1])); pre = sys.argv[2]
    anchored = '--anchored' in sys.argv
    def cmap(a, b):
        if anchored:
            return a * LMIN / T, b
        e = lambda xi: xi * LMIN / T + (T - LMIN) / 2        # value at L = L_min (at L = T the map is the identity)
        return min(a, e(a)), max(b, e(b))
    per = []
    for c in d['classes']:
        assert c.get('n', 1) == 1
        x0, x1, y0, y1 = (Q(v) for v in c['box'])
        assert x0 >= 0 and y0 >= 0
        X0, X1 = cmap(x0, x1); Y0, Y1 = cmap(y0, y1)
        per.append([dict(x=[str(X0), str(X1)], y=[str(Y0), str(Y1)], th=[str(p[0]), str(p[1])]) for p in pieces(c)])
    assert len(per) == 17
    names = []
    for i, combo in enumerate(itertools.product(*per)):
        fn = '%s_%d.json' % (pre, i)
        Lr = [str(LMIN), str(T)] if anchored else [str((T + LMIN) / 2), str(T)]
        json.dump(dict(L=Lr, sq=list(combo)), open(fn, 'w')); names.append(fn)
    print(json.dumps(names))


if __name__ == '__main__':
    main()
