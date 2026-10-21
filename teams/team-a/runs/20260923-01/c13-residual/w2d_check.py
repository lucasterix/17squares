"""w2d_check.py -- exact checker for two-dimensional relaxation witnesses of a CONSTANT hole pattern
(level R2D of C13_RESIDUAL.md, optionally with actual cores).

Input JSON: {"holes": [[k,l],...], "squares": [{"x":..,"y":..,"tau":..,"sign":+-1}, ...],
             "tilt_box": [a,b] or per-square "box": [a,b], optional "cores": {"k,l": [p,q], ...}}
Every square is the unit square with centre (x,y) and rotation (cos, sign*sin), cos/sin from the
rational half-angle tangent tau (exact).  Checks (all exact):
  C1 container: all vertices in [0,V]^2;
  C2 tilts: the unsigned tilt 2 atan(tau) lies in the stated degree box (rational tan bounds);
  C3 pairwise disjoint interiors (separating axis theorem on the four edge normals, exact);
  C4 every occupied band box C_k x C_l, (k,l) not a hole, is disjoint from every square's interior;
  C5 RS rows (caps gamma + m_l) and RS columns (caps gamma + m'_k) on the whole CLOSED bands
     (with "rs_level": "full" only the full bands, cap gamma: the footprint labels of level A+L;
     with "rs_level": "none" C5 is skipped: level A)
     (chord sums are piecewise linear with breaks at vertex coordinates: checked at every break
     inside the band and at both band ends);
  C6 (if "cores" given) each core (p,q) lies in its cell range [ks,ks+d] x [ls,ls+d], cores are
     pairwise disjoint, and no square meets a core interior.
Prints one line per check and W2D PASS/FAIL.
usage: python3 w2d_check.py WITNESS.json
"""
from fractions import Fraction as Fr
import sys, json
from c13r_kernel import V, s, d, h, gamma, tan_half_deg

def rot(tau):
    q = 1 + tau * tau
    return (1 - tau * tau) / q, 2 * tau / q

def verts(x, y, c, sn):
    return [(x + c * u - sn * v, y + sn * u + c * v) for (u, v) in ((Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)))]

def normals(P):
    out = []
    for i in range(2):
        (x1, y1), (x2, y2) = P[i], P[i + 1]
        out.append((-(y2 - y1), x2 - x1))
    return out

def separated(P, Q, extra=()):
    for (nx, ny) in list(normals(P)) + list(normals(Q)) + list(extra):
        a = [nx * x + ny * y for x, y in P]; b = [nx * x + ny * y for x, y in Q]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False

def chord(P, c, axis):
    o = 1 - axis; xs = []; n = len(P)
    for i in range(n):
        A, B = P[i], P[(i + 1) % n]
        if (A[axis] - c) * (B[axis] - c) < 0:
            xs.append(A[o] + (c - A[axis]) * (B[o] - A[o]) / (B[axis] - A[axis]))
        elif A[axis] == c and B[axis] != c:
            xs.append(A[o])
    return (max(xs) - min(xs)) if len(xs) >= 2 else Fr(0)

def check(W):
    holes = {tuple(x) for x in W['holes']}
    rowm = [sum(1 for (k, l) in holes if l == r) for r in range(4)]
    colm = [sum(1 for (k, l) in holes if k == c) for c in range(4)]
    sqs = []; ok = True; rep = []
    for q in W['squares']:
        tau = Fr(q['tau']); c, sn = rot(tau); sg = int(q.get('sign', 1))
        P = verts(Fr(q['x']), Fr(q['y']), c, sg * sn)
        box = q.get('box', W.get('tilt_box'))
        a, b = Fr(box[0]), Fr(box[1])
        tilt_ok = tan_half_deg(a)[1] <= tau <= tan_half_deg(b)[0]
        sqs.append(P)
        if not tilt_ok: ok = False; rep.append('C2 tilt out of box for %s' % q)
    c1 = all(0 <= v[0] <= V and 0 <= v[1] <= V for P in sqs for v in P)
    rep.append('C1 container %s' % c1); ok &= c1
    c3 = all(separated(sqs[i], sqs[j]) for i in range(len(sqs)) for j in range(i + 1, len(sqs)))
    rep.append('C3 pairwise disjoint %s' % c3); ok &= c3
    c4 = True
    for k in range(4):
        for l in range(4):
            if (k, l) in holes: continue
            B = [(k * s + d, l * s + d), ((k + 1) * s, l * s + d), ((k + 1) * s, (l + 1) * s), (k * s + d, (l + 1) * s)]
            for P in sqs:
                if not separated(P, B): c4 = False
    rep.append('C4 occupied band boxes avoided %s' % c4); ok &= c4
    minsl = None
    level = W.get('rs_level', 'all')          # 'all': every band line; 'full': only full bands (labels)
    for axis, prof in ((1, rowm), (0, colm)):
        for l in range(4):
            if level == 'full' and prof[l] > 0: continue
            if level == 'none': continue
            a, b = l * s + d, (l + 1) * s
            pts = {a, b} | {v[axis] for P in sqs for v in P if a < v[axis] < b}
            for cc in pts:
                tot = sum((chord(P, cc, axis) for P in sqs), Fr(0))
                sl = gamma + prof[l] - tot
                minsl = sl if minsl is None else min(minsl, sl)
    c5 = (minsl is None) or minsl >= 0
    minsl = Fr(0) if minsl is None else minsl
    rep.append('C5 RS (%s bands) rows %s cols %s: min slack %.6f %s' % (level, rowm, colm, float(minsl), c5)); ok &= c5
    if 'cores' in W:
        cores = {tuple(int(t) for t in key.split(',')): (Fr(v[0]), Fr(v[1])) for key, v in W['cores'].items()}
        c6 = set(cores) == {(k, l) for k in range(4) for l in range(4)} - holes
        for (k, l), (p, q) in cores.items():
            c6 &= k * s <= p <= k * s + d and l * s <= q <= l * s + d
        items = list(cores.values())
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                (p, q), (p2, q2) = items[i], items[j]
                if min(p, p2) + s > max(p, p2) and min(q, q2) + s > max(q, q2): c6 = False
        for (p, q) in items:
            Cq = [(p, q), (p + s, q), (p + s, q + s), (p, q + s)]
            for P in sqs:
                if not separated(P, Cq): c6 = False
        rep.append('C6 actual cores %s' % c6); ok &= c6
    return ok, rep

if __name__ == '__main__':
    W = json.load(open(sys.argv[1]))
    ok, rep = check(W)
    for r in rep: print('  ' + r)
    print('W2D', sys.argv[1], 'PASS' if ok else 'FAIL')
