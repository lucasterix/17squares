"""pinarea_cert.py -- exact certificate of the PINNED band-grid area (C13_RESIDUAL2.txt Section 5, Lemma
PINAREA).  For a tilt interval T (tau-interval) and a target mu, certifies: every closed unit square with
tilt in T, either sign, whose centre is kappa + (s/2,s/2) + e with e in F_T (the pinned positions of
Lemma PIN; by the D4 symmetry every corner kappa gives the same set of areas, so kappa = (d,d)), satisfies
      |int T cap J_per^2| >= mu h^2,     J_per = {x : (x - d) mod s in (0, h)}.
Method: branch and bound over (sign, e-box); a leaf is closed when (i) the e-box misses the tilted square
G = R_{sigma phi}[-rho,rho]^2 containing F_t for all t in T (then no pinned position lies in it), or (ii)
the exact area of (inner rectangle of Lemma K2) cap J_per^2 is >= mu h^2 (area is monotone under
inclusion).  Fractions throughout; Sutherland-Hodgman clipping against the band boxes.
usage: python3 pinarea_cert.py A:B MU [MINEXP]   (degrees A <= B <= 12; MU rational)
"""
from fractions import Fraction as Fr
import sys, math, time
from c13r2_kernel import V, s, d, h, Tilt, tan_half_bounds, inner_rect, rect_vertices
from p3cert2 import tilt_data, box_meets_tilted

def clip(P, x0, x1, y0, y1):
    def cl(P, inside, inter):
        out = []
        n = len(P)
        for i in range(n):
            A = P[i]; B = P[(i + 1) % n]
            ia = inside(A); ib = inside(B)
            if ia:
                out.append(A)
            if ia != ib:
                out.append(inter(A, B))
        return out
    for inside, inter in (
        (lambda p: p[0] >= x0, lambda A, B: (x0, A[1] + (B[1] - A[1]) * (x0 - A[0]) / (B[0] - A[0]))),
        (lambda p: p[0] <= x1, lambda A, B: (x1, A[1] + (B[1] - A[1]) * (x1 - A[0]) / (B[0] - A[0]))),
        (lambda p: p[1] >= y0, lambda A, B: (A[0] + (B[0] - A[0]) * (y0 - A[1]) / (B[1] - A[1]), y0)),
        (lambda p: p[1] <= y1, lambda A, B: (A[0] + (B[0] - A[0]) * (y1 - A[1]) / (B[1] - A[1]), y1))):
        P = cl(P, inside, inter)
        if not P:
            return []
    return P

def area(P):
    n = len(P)
    return abs(sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))) / 2

def band_area(R):
    P = rect_vertices(R)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    tot = Fr(0)
    for k in range(math.floor((min(xs) - d) / s) - 1, math.floor((max(xs) - d) / s) + 2):
        x0 = k * s + d; x1 = (k + 1) * s
        if x1 <= min(xs) or x0 >= max(xs):
            continue
        for l in range(math.floor((min(ys) - d) / s) - 1, math.floor((max(ys) - d) / s) + 2):
            y0 = l * s + d; y1 = (l + 1) * s
            if y1 <= min(ys) or y0 >= max(ys):
                continue
            Q = clip(P, x0, x1, y0, y1)
            if len(Q) >= 3:
                tot += area(Q)
    return tot

def certify(T, mu, minexp=12):
    target = mu * h * h
    cph, sph, TD, rmax, rho = tilt_data(T)
    R = max(rmax, Fr(0)) * T.w1
    minw = Fr(1, 2 ** minexp)
    nodes = 0; closed_empty = 0; worst = None
    stack = [(sg, (-R, R, -R, R)) for sg in (1, -1)]
    kx = ky = d
    while stack:
        sg, (ex0, ex1, ey0, ey1) = stack.pop(); nodes += 1
        n1 = (cph, sg * sph); n2 = (-sg * sph, cph)
        if not box_meets_tilted(ex0, ex1, ey0, ey1, n1, n2, rho):
            closed_empty += 1; continue
        K = inner_rect(T, sg, kx + s / 2 + ex0, kx + s / 2 + ex1, ky + s / 2 + ey0, ky + s / 2 + ey1)
        a = band_area(K) if K is not None else Fr(0)
        if a >= target:
            continue
        if ex1 - ex0 <= minw and ey1 - ey0 <= minw:
            return False, nodes, (sg, float(ex0), float(ey0), float(a / (h * h)))
        if ex1 - ex0 >= ey1 - ey0:
            m = (ex0 + ex1) / 2; stack += [(sg, (ex0, m, ey0, ey1)), (sg, (m, ex1, ey0, ey1))]
        else:
            m = (ey0 + ey1) / 2; stack += [(sg, (ex0, ex1, ey0, m)), (sg, (ex0, ex1, m, ey1))]
    return True, nodes, closed_empty

if __name__ == '__main__':
    a, b = (Fr(x) for x in sys.argv[1].split(':'))
    mu = Fr(sys.argv[2]); minexp = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    lo, _ = tan_half_bounds(a); _, hi = tan_half_bounds(b)
    T = Tilt(lo, hi)
    t0 = time.time()
    ok, n, info = certify(T, mu, minexp)
    print('PINAREA', sys.argv[1], 'mu', sys.argv[2], 'PASS' if ok else 'FAIL', 'nodes', n, info, 'time %.1f' % (time.time() - t0))
