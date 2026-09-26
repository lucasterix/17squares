"""Exact rational witness against SIX-TILT(alpha,5;4+1/sqrt2) at a general threshold (generalises make_witness_cert.py).

Threshold encoding: c0 = cos(2*alpha0) is a rational number in (0,1) stored in the certificate; for any angle theta,
    unsigned tilt(theta) > alpha0   <=>   (cos^2 theta - sin^2 theta)^2 < c0^2      (i.e. |cos 2theta| < cos 2alpha0),
valid for alpha0 in (0, 45 deg) without any normalisation of theta (|cos 2theta| is invariant under quarter-turns).
Construction from a float witness (record with 'X', 'L'): u = tan(theta/2) rational (denominator 1e9) with theta reduced
to (-45,45]; squares meant to be 'small' (float tilt <= alpha_float + 1e-6) are shrunk towards 0 until
(c^2-s^2)^2 >= c0^2 holds exactly; centres dilated by f = 1+3e-5 about the container centre, rounded to 1e-12,
translated to min vertex 0; Lc = bounding-box side.
Exact checks (Python Fraction): containment, SAT separation for all pairs, #large tilts <= 5, (Lc-4)^2 < 1/2, Lc > 4.
Usage:
  make_witness_cert2.py build IN.jsonl LINE_INDEX ALPHA_FLOAT C0_NUM C0_DEN OUT.json
  make_witness_cert2.py check CERT.json
Exit code 0 iff all checks pass.
"""
import sys, json, math
from fractions import Fraction as F

N = 17


def rat(x, den):
    return F(round(x * den), den)


def square(cx, cy, u):
    c = (1 - u * u) / (1 + u * u)
    s = 2 * u / (1 + u * u)
    h = F(1, 2)
    V = [(cx + a * c - b * s, cy + a * s + b * c) for a, b in ((h, h), (-h, h), (-h, -h), (h, -h))]
    return V, (c, s), (-s, c)


def large(u, c0):
    c = (1 - u * u) / (1 + u * u)
    s = 2 * u / (1 + u * u)
    d = c * c - s * s
    return d * d < c0 * c0


def separated(Vi, Vj, axes):
    for (nx, ny) in axes:
        pi = [nx * x + ny * y for (x, y) in Vi]
        pj = [nx * x + ny * y for (x, y) in Vj]
        if max(pi) <= min(pj) or max(pj) <= min(pi):
            return True
    return False


def check(cert):
    L = F(cert['L'])
    c0 = F(cert['c0'])
    if not (0 < c0 < 1):
        return False, 'c0 out of range'
    sq = [(F(a), F(b), F(c)) for (a, b, c) in cert['squares']]
    if len(sq) != N:
        return False, 'need 17 squares'
    Vs = [square(*t) for t in sq]
    big = sum(1 for (_, _, u) in sq if large(u, c0))
    cont = all(F(0) <= x <= L and F(0) <= y <= L for (V, _, _) in Vs for (x, y) in V)
    npairs = nsep = 0
    for i in range(N):
        for j in range(i + 1, N):
            npairs += 1
            if separated(Vs[i][0], Vs[j][0], (Vs[i][1], Vs[i][2], Vs[j][1], Vs[j][2])):
                nsep += 1
    lt_cross = L > 4 and (L - 4) ** 2 < F(1, 2)
    ok = cont and nsep == npairs and big <= 5 and lt_cross
    return ok, dict(containment=cont, pairs=npairs, separated_pairs=nsep, large_tilts=big, L=float(L),
                    alpha0_deg=math.degrees(0.5 * math.acos(float(c0))), L_lt_cross=lt_cross,
                    cross_minus_L=4 + 1 / math.sqrt(2) - float(L))


def build(infile, idx, alpha_float, c0):
    rows = [json.loads(l) for l in open(infile)]
    r = rows[idx]
    X = r['X']
    xs, ys, ts = X[:N], X[N:2 * N], X[2 * N:3 * N]
    L0 = r['L']
    f = 1 + 3e-5
    sq = []
    for i in range(N):
        th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
        tau = abs(math.degrees(th))
        u = rat(math.tan(th / 2), 10 ** 9)
        if tau <= alpha_float + 1e-6:
            while large(u, c0):
                u = u * F(999999, 1000000)
        cx = (xs[i] - L0 / 2) * f + L0 / 2
        cy = (ys[i] - L0 / 2) * f + L0 / 2
        sq.append([rat(cx, 10 ** 12), rat(cy, 10 ** 12), u])
    allV = [square(*t)[0] for t in sq]
    mx = min(x for V in allV for (x, y) in V)
    my = min(y for V in allV for (x, y) in V)
    sq = [[cx - mx, cy - my, u] for (cx, cy, u) in sq]
    allV = [square(*t)[0] for t in sq]
    L = max(max(x for V in allV for (x, y) in V), max(y for V in allV for (x, y) in V))
    return dict(claim='17 unit squares, disjoint interiors, in [0,L]^2, L < 4+1/sqrt2, at most 5 unsigned tilts > alpha0 '
                      'where cos(2 alpha0) = c0',
                encoding='square i: centre (x,y), rotation theta with u = tan(theta/2): cos=(1-u^2)/(1+u^2), sin=2u/(1+u^2); '
                         'tilt > alpha0 iff (cos^2-sin^2)^2 < c0^2',
                source='%s line %d (float L=%.9f, alpha=%g), dilation 1+3e-5' % (infile.split('/')[-1], idx, L0, alpha_float),
                c0=str(c0), L=str(L), squares=[[str(a), str(b), str(c)] for (a, b, c) in sq])


def main():
    if sys.argv[1] == 'check':
        ok, info = check(json.load(open(sys.argv[2])))
        print(dict(ok=ok, **info) if isinstance(info, dict) else (ok, info))
        sys.exit(0 if ok else 1)
    infile, idx, alpha_float = sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
    c0 = F(int(sys.argv[5]), int(sys.argv[6]))
    cert = build(infile, idx, alpha_float, c0)
    ok, info = check(cert)
    print(dict(ok=ok, **info) if isinstance(info, dict) else (ok, info))
    json.dump(cert, open(sys.argv[7], 'w'), indent=1)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
