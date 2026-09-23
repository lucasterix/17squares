"""Exact checker (fractions.Fraction only) for counter-configurations of Task 3.

Input JSON: {"holes": [[k1,l1],[k2,l2]] (constant pattern), "squares": [{"x","y","cos","sin"}]*3}
(cos^2+sin^2 = 1 exactly required).  Container [0,V]^2, V = 11689/2500.
Conditions (each reported separately; a witness 'passes level X' if all conditions of X hold):
 P0  container, pairwise interior-disjointness (separating axis, exact), tilts:
     each unsigned tilt > 1/64 rad, t_max > 8.03 deg, t_mid > 1.28 deg (exact tan bounds);
 R3  T interiors avoid the band boxes C_k x C_l of the 14 occupied cells (exact clipped area 0);
 LAB x-footprint A_i = {x: vertical chord > gamma} meets only bands C_k with k in K, and
     y-footprint only bands C_l with l in Lambda (implied by R1/R2, reported separately);
 R1/R2 (R14 windows): on every vertical line x in an open band C_k (n = 4 - mult_K(k) cores),
     every T chord lies in a window [j, j+V-n] and the T chords sum to <= V-n; same horizontally;
 LP  (line packing, stronger than R1/R2): on every such line, n pairwise disjoint segments of
     length 1 fit into [0,V] minus the (open) T chords.
Every condition is verified on the continuum: chord endpoints are linear between the vertex
coordinates; windows/sums are linear constraints (checked on each piece exactly); for LP the
gap lengths are linear on a piece, so floor(gap) is piecewise constant and is evaluated at every
integer crossing and every sub-interval midpoint.  The first violation found is reported exactly.
usage: python3 witness_check.py W.json"""
import json, sys, math
from fractions import Fraction as Fr
import bga_kernel as K

V = K.V; S = K.S; D_ = K.D_; GAMMA = K.GAMMA
BANDS = [(k * S + D_, (k + 1) * S) for k in range(4)]

def poly(q):
    x, y, c, s = q
    return [(x + u * c - v * s, y + u * s + v * c) for (u, v) in
            ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]

def sat_disjoint(P, Q):
    """interiors disjoint iff some edge normal of P or Q separates (projections overlap in <= 1 point)."""
    for A in (P, Q):
        for i in range(len(A)):
            ax, ay = A[i]; bx, by = A[(i + 1) % len(A)]
            nx, ny = by - ay, ax - bx
            pp = [nx * x + ny * y for x, y in P]; qq = [nx * x + ny * y for x, y in Q]
            if max(pp) <= min(qq) or max(qq) <= min(pp):
                return True
    return False

def chord_fn(Pl, x):
    """(lo, hi) of the vertical line x through convex polygon Pl, or None."""
    ys = []
    n = len(Pl)
    for i in range(n):
        (x1, y1), (x2, y2) = Pl[i], Pl[(i + 1) % n]
        if x1 == x2:
            if x1 == x:
                ys += [y1, y2]
            continue
        if min(x1, x2) <= x <= max(x1, x2):
            ys.append(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
    if len(ys) < 2 or max(ys) == min(ys):
        return None
    return (min(ys), max(ys))

def transpose(P):
    return [(y, x) for (x, y) in P]

def tilt_info(q):
    x, y, c, s = q
    a, b = abs(c), abs(s)
    r = min(a, b) / max(a, b)      # tan of unsigned tilt
    return r

def check_lines(polys, mult, label):
    """polys: list of convex polygons (Fractions); mult[k] = number of holes in column k.
    Returns dict of first violations for LAB, R1 (windows+sum) and LP along vertical lines."""
    viol = {'LAB': None, 'R1': None, 'LP': None}
    for k, (b0, b1) in enumerate(BANDS):
        n = 4 - mult[k]
        cap = V - n
        xs = sorted({b0, b1} | {p[0] for P in polys for p in P if b0 < p[0] < b1})
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            xm = (x0 + x1) / 2
            live = [P for P in polys if chord_fn(P, xm) is not None]
            def ch(P, x):
                c = chord_fn(P, x)
                return c
            # linear endpoint functions on [x0,x1]: evaluate at x0, x1 (continuity of convex chords)
            ends = []
            for P in live:
                c0 = chord_fn(P, x0) or (chord_fn(P, xm)[0], chord_fn(P, xm)[0])
                c1 = chord_fn(P, x1) or (chord_fn(P, xm)[0], chord_fn(P, xm)[0])
                # if the polygon starts/ends inside the piece boundary, chord_fn at the boundary may be a point
                cm = chord_fn(P, xm)
                # recompute boundary values by linear extrapolation from xm and a quarter point for safety
                xq = (x0 + xm) / 2
                cq = chord_fn(P, xq)
                lo_s = (cm[0] - cq[0]) / (xm - xq); hi_s = (cm[1] - cq[1]) / (xm - xq)
                lo0 = cm[0] + lo_s * (x0 - xm); hi0 = cm[1] + hi_s * (x0 - xm)
                lo1 = cm[0] + lo_s * (x1 - xm); hi1 = cm[1] + hi_s * (x1 - xm)
                ends.append(((lo0, hi0), (lo1, hi1)))
            # LAB: chord > gamma on full lines (n = 4) forbidden, i.e. length <= gamma everywhere on piece
            for (e0, e1) in ends:
                for (lo, hi), xx in ((e0, x0), (e1, x1)):
                    if n == 4 and hi - lo > GAMMA and viol['LAB'] is None:
                        viol['LAB'] = (label, k, str(xx), float(hi - lo))
            # R1 sum
            for idx, xx in ((0, x0), (1, x1)):
                tot = sum(e[idx][1] - e[idx][0] for e in ends)
                if tot > cap and viol['R1'] is None:
                    viol['R1'] = (label, k, 'sum', str(xx), float(tot), float(cap))
            # R1 windows: for each chord, union over j of x-intervals where chord in [j, j+cap] covers [x0,x1]
            for (e0, e1) in ends:
                ivs = []
                for j in range(0, n + 1):
                    lo_a, lo_b = e0[0], e1[0]; hi_a, hi_b = e0[1], e1[1]
                    # constraints: lo(x) >= j, hi(x) <= j+cap, with x = x0 + u (x1-x0), u in [0,1]
                    ulo, uhi = Fr(0), Fr(1)
                    for (fa, fb, sign, bound) in ((lo_a, lo_b, 1, j), (hi_a, hi_b, -1, j + cap)):
                        # sign*(f(u) - bound) >= 0, f(u) = fa + u (fb - fa)
                        A_ = sign * (fb - fa); B_ = sign * (fa - bound)
                        if A_ == 0:
                            if B_ < 0:
                                ulo, uhi = Fr(1), Fr(0)
                        elif A_ > 0:
                            ulo = max(ulo, -B_ / A_)
                        else:
                            uhi = min(uhi, -B_ / A_)
                    if ulo <= uhi:
                        ivs.append((ulo, uhi))
                ivs.sort()
                cur = Fr(0); ok = True
                for a_, b_ in ivs:
                    if a_ > cur:
                        break
                    cur = max(cur, b_)
                if cur < 1 and viol['R1'] is None:
                    viol['R1'] = (label, k, 'window', str(x0), str(x1))
            # LP: gaps linear; test at integer crossings and midpoints
            if viol['LP'] is None:
                def lp_ok(x):
                    cs = sorted([chord_fn(P, x) for P in live if chord_fn(P, x) is not None])
                    pts = [Fr(0)] + [v for c in cs for v in c] + [V]
                    gaps = [pts[2 * i + 1] - pts[2 * i] for i in range(len(pts) // 2)]
                    if any(g < 0 for g in gaps):
                        return False
                    return sum(int(math.floor(g)) for g in gaps) >= n
                cand = {x0, x1, xm}
                # integer crossings of each gap function (linear): gap = difference of endpoint fns
                sorted_e = sorted(ends, key=lambda e: e[0][0] + e[1][0])
                bounds0 = [Fr(0)] + [v for e in sorted_e for v in e[0]] + [V]
                bounds1 = [Fr(0)] + [v for e in sorted_e for v in e[1]] + [V]
                for g in range(len(bounds0) // 2):
                    g0 = bounds0[2 * g + 1] - bounds0[2 * g]; g1 = bounds1[2 * g + 1] - bounds1[2 * g]
                    if g0 != g1:
                        for m in range(0, 6):
                            u = (m - g0) / (g1 - g0)
                            if 0 < u < 1:
                                cand.add(x0 + u * (x1 - x0))
                cand = sorted(cand)
                allc = set(cand) | {(cand[i] + cand[i + 1]) / 2 for i in range(len(cand) - 1)}
                for x in sorted(allc):
                    if b0 < x < b1 and not lp_ok(x):
                        viol['LP'] = (label, k, str(x), float(x))
                        break
    return viol

def main(path):
    W = json.load(open(path))
    sq = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in W['squares']]
    for q in sq:
        assert q[2] ** 2 + q[3] ** 2 == 1, 'cos^2+sin^2 != 1'
    holes = [tuple(h) for h in W['holes']]
    P = [poly(q) for q in sq]
    rep = {}
    # P0
    cont = all(0 <= x <= V and 0 <= y <= V for Pl in P for (x, y) in Pl)
    disj = all(sat_disjoint(P[i], P[j]) for i in range(3) for j in range(i + 1, 3))
    tans = sorted(tilt_info(q) for q in sq)
    t164 = K.sin_bounds(Fr(1, 64))[1] / K.cos_bounds(Fr(1, 64))[0]   # >= tan(1/64)
    tilts_ok = tans[0] > t164 and tans[2] > K.tan_hi_deg(Fr(803, 100)) and tans[1] > K.tan_hi_deg(Fr(128, 100))
    rep['P0'] = dict(container=cont, disjoint=disj, tilts_ok=tilts_ok,
                     tilts_deg=[round(math.degrees(math.atan(float(t))), 4) for t in tans])
    # R3
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    bad = []
    for i, Pl in enumerate(P):
        ba = K.box_areas(Pl)
        for (k, l), a in ba.items():
            if (k, l) in occ and a > 0:
                bad.append((i, k, l, float(a)))
    rep['R3'] = dict(ok=not bad, violations=bad[:4],
                     G_areas=[float(sum(K.box_areas(Pl).values(), Fr(0))) for Pl in P])
    multK = [sum(1 for h in holes if h[0] == k) for k in range(4)]
    multL = [sum(1 for h in holes if h[1] == l) for l in range(4)]
    vx = check_lines(P, multK, 'vertical')
    vy = check_lines([transpose(Pl) for Pl in P], multL, 'horizontal')
    for key in ('LAB', 'R1', 'LP'):
        rep[key] = dict(ok=(vx[key] is None and vy[key] is None), first_violation=vx[key] or vy[key])
    lvl_basic = rep['P0']['container'] and rep['P0']['disjoint'] and rep['P0']['tilts_ok'] and rep['R3']['ok'] and rep['LAB']['ok']
    rep['LEVEL_P0_R3_LAB'] = lvl_basic
    rep['LEVEL_R14'] = lvl_basic and rep['R1']['ok']
    rep['LEVEL_R14_LP'] = rep['LEVEL_R14'] and rep['LP']['ok']
    print(json.dumps(rep, indent=1))
    print('WITNESS_CHECK', path, 'P0', rep['P0']['container'] and rep['P0']['disjoint'] and rep['P0']['tilts_ok'],
          'R3', rep['R3']['ok'], 'LAB', rep['LAB']['ok'], 'R1', rep['R1']['ok'], 'LP', rep['LP']['ok'],
          'LEVEL_A+L', lvl_basic)
    return rep

if __name__ == '__main__':
    main(sys.argv[1])
