"""Exact rational witness against the principal SIX-TILT form at alpha = 30 degrees.

Claim (to be VERIFIZIERT-EXAKT): there is a packing of 17 closed unit squares with pairwise disjoint interiors in
[0, Lc]^2, Lc rational, Lc < 4 + 1/sqrt(2), in which at most 5 squares (exactly 5) have unsigned tilt > 30 degrees.
Hence SIX-TILT(alpha, 5; 4 + 1/sqrt2) is false for every alpha >= 30 degrees (monotonicity in alpha).

Construction (from the FLOAT witness runs/t1_class.jsonl, spec 30:5, L = 4.704037045):
  * each angle is reduced to theta in (-45, 45] deg and encoded by the rational u = tan(theta/2) (denominator 10^9),
    so cos = (1-u^2)/(1+u^2), sin = 2u/(1+u^2) are exact rationals (exact unit squares, exact rotation);
    squares whose float tilt is <= 30 deg + 1e-6 are shrunk towards 0 until 4 cos^2 >= 3 holds exactly;
  * centres are dilated about the container centre by f = 1 + 3e-5 (opens every contact by ~1e-5) and rounded to
    denominator 10^12; the configuration is translated so that min vertex coordinate = 0 in x and y;
  * Lc = max(width, height) of the vertex bounding box (exact rational).
Exact checks here (Python fractions): containment, pairwise separation by an edge normal (separating axis theorem
for convex polygons; touching allowed), tilt classes via 4 cos^2 >= 3 (tilt <= 30) / < 3 (tilt > 30), and
(Lc - 4)^2 < 1/2 with Lc > 4.
Writes data/witness_six_tilt_30.json (all rationals as 'p/q' strings).  Exit code 0 iff every check passes.
"""
import sys, json, math
from fractions import Fraction as F

D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
N = 17


def load_float_witness():
    best = None
    for l in open(D + '/runs/t1_class.jsonl'):
        r = json.loads(l)
        if r.get('alpha') == 30.0 and r.get('L') and r.get('X') is not None:
            if best is None or r['L'] < best['L']:
                best = r
    return best


def rat(x, den):
    return F(round(x * den), den)


def square(cx, cy, u):
    c = (1 - u * u) / (1 + u * u)
    s = 2 * u / (1 + u * u)
    h = F(1, 2)
    # vertices centre +- (c,s)/2 +- (-s,c)/2
    V = []
    for a, b in ((h, h), (-h, h), (-h, -h), (h, -h)):
        V.append((cx + a * c - b * s, cy + a * s + b * c))
    return V, (c, s), (-s, c)


def separated(Vi, Vj, axes):
    for (nx, ny) in axes:
        pi = [nx * x + ny * y for (x, y) in Vi]
        pj = [nx * x + ny * y for (x, y) in Vj]
        if max(pi) <= min(pj) or max(pj) <= min(pi):
            return True
    return False


def check(cert):
    L = F(cert['L'])
    sq = [(F(a), F(b), F(c)) for (a, b, c) in cert['squares']]
    alpha_ok = []
    big = 0
    Vs = []
    for (cx, cy, u) in sq:
        V, n1, n2 = square(cx, cy, u)
        Vs.append((V, n1, n2))
        c = (1 - u * u) / (1 + u * u)
        # theta in (-45,45] <=> |u| <= tan(22.5 deg) = sqrt2 - 1 <=> c >= s-ish; require c > 0 and |u| < 1
        if not (abs(u) < 1):
            return False, 'u out of range'
        if 4 * c * c < 3:
            big += 1
    cont = all(F(0) <= x <= L and F(0) <= y <= L for (V, _, _) in Vs for (x, y) in V)
    npairs = 0
    nsep = 0
    for i in range(N):
        for j in range(i + 1, N):
            npairs += 1
            Vi, a1, a2 = Vs[i]
            Vj, b1, b2 = Vs[j]
            if separated(Vi, Vj, (a1, a2, b1, b2)):
                nsep += 1
    lt_cross = L > 4 and (L - 4) ** 2 < F(1, 2)
    ok = cont and nsep == npairs and big <= 5 and lt_cross
    return ok, dict(containment=cont, pairs=npairs, separated_pairs=nsep, tilts_gt_30=big, L=float(L),
                    L_lt_4_plus_inv_sqrt2=lt_cross, cross_minus_L=float(4 + 1 / math.sqrt(2) - float(L)))


def build():
    r = load_float_witness()
    X = r['X']
    xs, ys, ts = X[:N], X[N:2 * N], X[2 * N:3 * N]
    L0 = r['L']
    f = 1 + 3e-5
    sq = []
    for i in range(N):
        th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)   # (-45, 45]
        tau = abs(math.degrees(th))
        u = rat(math.tan(th / 2), 10 ** 9)
        if tau <= 30 + 1e-6:
            # enforce exact 4c^2 >= 3 by shrinking |u|
            while True:
                c = (1 - u * u) / (1 + u * u)
                if 4 * c * c >= 3:
                    break
                u = u * F(999999999, 1000000000)
        cx = (xs[i] - L0 / 2) * f + L0 / 2
        cy = (ys[i] - L0 / 2) * f + L0 / 2
        sq.append([rat(cx, 10 ** 12), rat(cy, 10 ** 12), u])
    # translate so that min vertex coordinate is 0
    allV = [square(cx, cy, u)[0] for (cx, cy, u) in sq]
    mx = min(x for V in allV for (x, y) in V)
    my = min(y for V in allV for (x, y) in V)
    sq = [[cx - mx, cy - my, u] for (cx, cy, u) in sq]
    allV = [square(cx, cy, u)[0] for (cx, cy, u) in sq]
    W = max(x for V in allV for (x, y) in V)
    H = max(y for V in allV for (x, y) in V)
    L = max(W, H)
    cert = dict(claim='17 unit squares, disjoint interiors, in [0,L]^2 with L < 4+1/sqrt2, at most 5 unsigned tilts > 30 deg',
                encoding='square i: centre (x,y), rotation by theta with u = tan(theta/2): cos=(1-u^2)/(1+u^2), sin=2u/(1+u^2)',
                source='runs/t1_class.jsonl spec 30:5 best (float L=%.9f), dilation 1+3e-5' % L0,
                L=str(L), squares=[[str(a), str(b), str(c)] for (a, b, c) in sq])
    return cert


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        cert = json.load(open(sys.argv[2]))
        ok, info = check(cert)
        print(dict(ok=ok, **info) if isinstance(info, dict) else (ok, info))
        sys.exit(0 if ok else 1)
    cert = build()
    ok, info = check(cert)
    print(dict(ok=ok, **info))
    json.dump(cert, open(D + '/data/witness_six_tilt_30.json', 'w'), indent=1)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
