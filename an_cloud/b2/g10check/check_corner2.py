"""
SECOND CHECKER for CORNER2(R) trees (independent: mpmath.iv, own implementation of Lemma SUPP).
Usage: python check_corner2.py R tree_file
Replays the DFS tree over (t1,t2) in [0,355/226]^2: '0'/'1' = bisect t1/t2 (left child first),
'C' = closed box (re-proved here), 'Y' = symmetric skip (t1_lo > t2_hi re-checked).
Exit 0 iff every leaf is re-proved and the record stream matches the tree exactly.
"""
import sys
import os
import json
from fractions import Fraction as Q
from mpmath import iv, mpf

iv.prec = 110
T = Q(355, 226)


def I(q):
    q = Q(q)
    return iv.mpf(q.numerator) / iv.mpf(q.denominator)


def hull(lo, hi):
    return iv.mpf([lo, hi])


def edge_ub(R, s, c):
    """upper bound of the largest b >= 0 with dist((0,b), seg) <= R  (s = sin, c = cos of the angle)"""
    cands = []
    d = s - R * c   # sign of tan - R
    if d.b >= 0:
        if s.a > 0:
            cands.append((R / s - c).b)
        else:
            return mpf('1e6')
    if d.a <= 0:
        q = R * R - s * s
        if q.b >= 0:
            qq = hull(max(q.a, mpf(0)), q.b)
            cands.append(iv.sqrt(qq).b)
    return max(cands) if cands else mpf(0)


def hG_ub(R, t, mx, my):
    c, s = iv.cos(t), iv.sin(t)
    ub = []
    mA = -my * c
    mB = -mx * s
    possA = (mA.b >= mB.a) and (mx.b >= 0) and ((R * my - c).b >= 0)
    possB = (mB.b >= mA.a) and ((R * mx - s).b >= 0) and (my.b >= 0)
    if possA or possB:
        ub.append((R + hull(min(mA.a, mB.a), max(mA.b, mB.b))).b)
    ub.append(max(my.b, mpf(0)) * edge_ub(R, s, c) if my.b > 0 else mpf(0))
    ub.append(max(mx.b, mpf(0)) * edge_ub(R, c, s) if mx.b > 0 else mpf(0))
    return max(ub)


def closed(R, t1, t2):
    c1, s1, c2, s2 = iv.cos(t1), iv.sin(t1), iv.cos(t2), iv.sin(t2)
    w1, w2 = c1 + s1, c2 + s2
    d = t1 - t2
    Hlo = ((1 + abs(iv.cos(d)) + abs(iv.sin(d))) / 2).a
    for (nx, ny) in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
        for sg in (1, -1):
            mx, my = sg * nx, sg * ny
            tot = ((mx + my) * w2 / 2).b + hG_ub(R, t2, mx, my) + ((-mx - my) * w1 / 2).b + hG_ub(R, t1, -mx, -my)
            if not (tot < Hlo):
                return False
    return True


def main():
    R = I(Q(sys.argv[1]))
    recs = open(sys.argv[2]).read()
    stack = [((Q(0), T), (Q(0), T))]
    pos = 0
    nC = nY = 0
    bad = []
    while stack:
        if pos >= len(recs):
            bad.append('records exhausted'); break
        b1, b2 = stack.pop()
        r = recs[pos]; pos += 1
        if r == 'Y':
            if not (b1[0] > b2[1]):
                bad.append('bad Y at %d' % pos)
            nY += 1
        elif r == 'C':
            if not closed(R, hull(I(b1[0]).a, I(b1[1]).b), hull(I(b2[0]).a, I(b2[1]).b)):
                bad.append('C not re-proved at %d box %s %s' % (pos, [float(x) for x in b1], [float(x) for x in b2]))
                if len(bad) > 5 or os.environ.get('STOPFIRST'):
                    break
            nC += 1
        elif r == '0':
            m = (b1[0] + b1[1]) / 2
            stack.append(((m, b1[1]), b2)); stack.append(((b1[0], m), b2))
        elif r == '1':
            m = (b2[0] + b2[1]) / 2
            stack.append((b1, (m, b2[1]))); stack.append((b1, (b2[0], m)))
        else:
            bad.append('bad record'); break
    if pos != len(recs):
        bad.append('trailing records')
    ok = not bad
    print(json.dumps({'R': sys.argv[1], 'ok': ok, 'nrecs': len(recs), 'closed': nC, 'sym': nY, 'bad': bad[:5]}))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
