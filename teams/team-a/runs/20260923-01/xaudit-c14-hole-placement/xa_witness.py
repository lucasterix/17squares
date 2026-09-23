"""Auditor's own exact replay of the producer's level-A+L witnesses (no producer code imported).
For each witness file (constant holes, three squares given by exact rational centre and unit (cos,sin)):
  A0  cos^2+sin^2 = 1 exactly; container [0,V]^2; pairwise interior-disjointness (separating axis);
  TIL each unsigned tilt > 1/64 rad; t_mid > 3.1 deg; t_max > 28 deg (own trig enclosures)
      (t_mid > 3.1 and t_max > 13.81 clear every C14-MAP row; t_max > 28 deg clears PAT-HOME);
  R3  zero area in each of the 14 occupied band boxes;
  LAB on every full band line (4 cores) every T chord <= gamma (piecewise-linear chord length:
      checked at all breakpoints = vertex abscissae and band ends; closed band = sup over the open band);
  and it reports ONE exact failing line for the R14 windows/sums and for line packing (LP), found on a
  rational grid of lines inside the open bands (a single failing line suffices to show failure).
The D4 orbit of the hole pair is computed with the auditor's own canonical form.
usage: python3 xa_witness.py FILE...   (prints one line per file and a coverage summary)"""
import json, sys, math, itertools
from fractions import Fraction as Fr
import xa_kernel as K

V, S, D, GAM = K.V, K.S, K.D, K.GAM
BANDS = [(k * S + D, (k + 1) * S) for k in range(4)]

def sq_poly(x, y, c, s):
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in
            ((Fr(1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(1, 2)), (Fr(-1, 2), Fr(-1, 2)), (Fr(1, 2), Fr(-1, 2)))]

def separated(P, Q):
    for A in (P, Q):
        for i in range(4):
            (ax, ay), (bx, by) = A[i], A[(i + 1) % 4]
            nx, ny = by - ay, ax - bx
            p = [nx * x + ny * y for x, y in P]; q = [nx * x + ny * y for x, y in Q]
            if max(p) <= min(q) or max(q) <= min(p):
                return True
    return False

def chord(P, x):
    """closed vertical section [lo,hi] of convex polygon P at abscissa x, or None."""
    ys = []
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
        if x1 == x2:
            if x == x1: ys += [y1, y2]
        elif min(x1, x2) <= x <= max(x1, x2):
            ys.append(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
    if not ys: return None
    return min(ys), max(ys)

def tr(P): return [(y, x) for x, y in P]

def tan_hi_rad(r):
    (sl, sh), (cl, ch) = K._sin_cos(Fr(r))
    return sh / cl

T164 = tan_hi_rad(Fr(1, 64)); T31 = K.tan_hi_deg(Fr(31, 10)); T28 = K.tan_hi_deg(28)

def lab_ok(polys, mult):
    for k, (b0, b1) in enumerate(BANDS):
        if mult[k] != 0: continue           # only full bands carry the label condition
        for P in polys:
            xs = {b0, b1} | {p[0] for p in P if b0 < p[0] < b1}
            for x in xs:
                c = chord(P, x)
                if c and c[1] - c[0] > GAM:
                    return False, (k, str(x))
    return True, None

def first_fail(polys, mult, grid=240):
    """first rational line in an open band where R14 windows/sum fail, and where LP fails."""
    r14 = lp = None
    for k, (b0, b1) in enumerate(BANDS):
        n = 4 - mult[k]; cap = V - n
        for i in range(1, grid):
            x = b0 + (b1 - b0) * Fr(i, grid)
            ch = [c for c in (chord(P, x) for P in polys) if c and c[1] > c[0]]
            if r14 is None:
                if sum(c[1] - c[0] for c in ch) > cap:
                    r14 = (k, str(x), 'sum')
                for c in ch:
                    if not any(j <= c[0] and c[1] <= j + cap for j in range(n + 1)):
                        r14 = r14 or (k, str(x), 'window', [str(c[0]), str(c[1])])
            if lp is None:
                cs = sorted(ch)
                pts = [Fr(0)] + [v for c in cs for v in c] + [V]
                gaps = [pts[2 * m + 1] - pts[2 * m] for m in range(len(pts) // 2)]
                if any(g < 0 for g in gaps) or sum(math.floor(g) for g in gaps) < n:
                    lp = (k, str(x))
            if r14 and lp: return r14, lp
    return r14, lp

def canon(cells):
    best = None
    for g in range(8):
        img = []
        for (k, l) in cells:
            for _ in range(g % 4):
                k, l = l, 3 - k
            if g >= 4:
                k, l = l, k
            img.append((k, l))
        img = tuple(sorted(img))
        best = img if best is None or img < best else best
    return best

def check(path):
    W = json.load(open(path))
    sq = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in W['squares']]
    holes = [tuple(h) for h in W['holes']]
    unit = all(c * c + s * s == 1 for _, _, c, s in sq)
    P = [sq_poly(*q) for q in sq]
    cont = all(0 <= x <= V and 0 <= y <= V for Pl in P for x, y in Pl)
    disj = all(separated(P[i], P[j]) for i, j in itertools.combinations(range(3), 2))
    u = sorted(min(abs(c), abs(s)) / max(abs(c), abs(s)) for _, _, c, s in sq)
    til = u[0] > T164 and u[1] > T31 and u[2] > T28
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    r3 = all(K.box_areas(Pl).get(c, 0) == 0 for Pl in P for c in occ)
    mK = [sum(h[0] == k for h in holes) for k in range(4)]
    mL = [sum(h[1] == l for h in holes) for l in range(4)]
    lx, ex = lab_ok(P, mK); ly, ey = lab_ok([tr(Pl) for Pl in P], mL)
    lab = lx and ly
    rx, px = first_fail(P, mK); ry, py = first_fail([tr(Pl) for Pl in P], mL)
    areas = [float(sum(K.box_areas(Pl).values(), Fr(0))) for Pl in P]
    degs = [round(math.degrees(math.atan(float(t))), 3) for t in u]
    A_L = unit and cont and disj and til and r3 and lab
    return dict(file=path, holes=holes, orbit=canon(holes), A_L=A_L, unit=unit, cont=cont, disj=disj, tilts=degs,
                til=til, R3=r3, LAB=lab, R14_fail=(rx or ry), LP_fail=(px or py), areas=areas,
                R14_fail_dir=('x' if rx else ('y' if ry else None)))

if __name__ == '__main__':
    orbits = {canon([a, b]) for a, b in itertools.combinations([(k, l) for k in range(4) for l in range(4)], 2)}
    assert len(orbits) == 21
    cov = set(); allfail = True
    for f in sys.argv[1:]:
        r = check(f)
        print(f"{f.split('/')[-1]:28s} holes {r['holes']} A+L {r['A_L']} (unit {r['unit']} cont {r['cont']} disj {r['disj']} "
              f"til {r['til']} R3 {r['R3']} LAB {r['LAB']}) tilts {r['tilts']} R14fail {bool(r['R14_fail'])} LPfail {bool(r['LP_fail'])}")
        if r['A_L']: cov.add(r['orbit'])
        allfail &= bool(r['R14_fail']) and bool(r['LP_fail'])
    print('orbits covered at level A+L:', len(cov), 'of', len(orbits), '; missing:', sorted(orbits - cov))
    print('every witness fails R14 and LP on an exact line:', allfail)
    print('XA_WITNESS', len(cov), 'of 21')
