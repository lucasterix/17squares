"""Exact rational certificates for G3 violation-class witnesses (Python Fraction).

Encoding: square i = centre (x,y) + R(theta)[-1/2,1/2]^2 with u = tan(theta/2) rational,
cos = (1-u^2)/(1+u^2), sin = 2u/(1+u^2) (exact).  Container [0,L]^2 with L rational (CONTAINER frame: class
conditions refer to the container walls).  D(i) := (cos^2 - sin^2)^2 = cos(2 theta)^2 = cos(2 tau_i)^2, where tau_i is
the unsigned tilt in [0,45 deg]; tau_i > t  <=>  D(i) < cos(2t)^2 ;  tau_i < t  <=>  D(i) > cos(2t)^2.
Rational thresholds R stored in the certificate satisfy R <= cos(2t) (resp. >=) as stated per class, so that the
exact tests imply the class condition for the stated real angle t.

Classes (exact claims checked):
  band  : #{i : D(i) <= r1^2 and D(i) >= r2^2} >= k,  r1 <= cos(2 t1), r2 >= cos(2 t2)  => tilts in [t1,t2]
  corner: for every i: D(i) < rt^2  or  minX_i > delta  or  minY_i > delta,  rt <= cos(2 tau)  (corner SW vacated:
          no square with tilt <= tau has Chebyshev distance <= delta from the corner)
  central: exists i: D(i) >= rt^2 (rt >= cos(2 tau), tilt <= tau) and (x_i-L/2)^2+(y_i-L/2)^2 <= rho^2
  afar  : exists i: D(i) >= rt^2 (rt >= cos(2 tau)) and all four wall gaps of Q_i >= delta
          (violates AXIS-ON-FRAME(tau,delta))
  cpoint: for every i: D(i) >= rt^2 (rt >= cos(2 tau): tilt <= tau) or (L/2,L/2) is not interior to Q_i
          (violates CENTRE-STEEP(tau))
  frame : #{i : not( D(i) < rt^2 or min(minX,minY,L-maxX,L-maxY)_i > delta )} <= k-1
  wall  : #{i : not( D(i) < rt^2 or minX_i > delta )} <= k-1
Always: every vertex in [0,L]^2, every pair separated by one of its 4 edge normals (SAT; touching allowed), and
L <= Lclaim (exact rational bound stated in the certificate).

Usage:
  make_cert_g3.py build IN.jsonl LINE CLS 'p1,p2,..' LCLAIM_NUM LCLAIM_DEN OUT.json [INFLATION_F1]
  make_cert_g3.py check CERT.json         -> exit 0 iff all checks pass
"""
import sys, json, math
from fractions import Fraction as F

N = 17
H = F(1, 2)


def rat(x, den):
    return F(round(x * den), den)


def square(cx, cy, u):
    c = (1 - u * u) / (1 + u * u)
    s = 2 * u / (1 + u * u)
    V = [(cx + a * c - b * s, cy + a * s + b * c) for a, b in ((H, H), (-H, H), (-H, -H), (H, -H))]
    return V, (c, s), (-s, c), (c * c - s * s) ** 2


def separated(Vi, Vj, axes):
    for (nx, ny) in axes:
        pi = [nx * x + ny * y for (x, y) in Vi]
        pj = [nx * x + ny * y for (x, y) in Vj]
        if max(pi) <= min(pj) or max(pj) <= min(pi):
            return True
    return False


def rat_cos2(t_deg, below):
    """rational r with r <= cos(2t) (below=True) or r >= cos(2t) (below=False), 1e-12 accurate."""
    v = math.cos(math.radians(2 * t_deg))
    r = F(math.floor(v * 10 ** 12), 10 ** 12) if below else F(math.ceil(v * 10 ** 12), 10 ** 12)
    r = r - F(1, 10 ** 12) if below else r + F(1, 10 ** 12)
    return r


def check(cert):
    L = F(cert['L'])
    sq = [(F(a), F(b), F(c)) for (a, b, c) in cert['squares']]
    if len(sq) != N:
        return False, {'error': 'need 17 squares'}
    S = [square(*t) for t in sq]
    cont = all(F(0) <= x <= L and F(0) <= y <= L for (V, _, _, _) in S for (x, y) in V)
    npairs = nsep = 0
    for i in range(N):
        for j in range(i + 1, N):
            npairs += 1
            if separated(S[i][0], S[j][0], (S[i][1], S[i][2], S[j][1], S[j][2])):
                nsep += 1
    Lok = L <= F(cert['Lclaim'])
    cls = cert['cls']
    D = [t[3] for t in S]
    mnx = [min(x for (x, y) in t[0]) for t in S]
    mny = [min(y for (x, y) in t[0]) for t in S]
    mxx = [max(x for (x, y) in t[0]) for t in S]
    mxy = [max(y for (x, y) in t[0]) for t in S]
    info = {}
    if cls == 'band':
        r1, r2, k = F(cert['r1']), F(cert['r2']), int(cert['k'])
        cnt = sum(1 for i in range(N) if D[i] <= r1 * r1 and D[i] >= r2 * r2)
        cok = cnt >= k
        info['band_count'] = cnt
    elif cls == 'corner':
        rt, dl = F(cert['rt']), F(cert['delta'])
        bad = [i for i in range(N) if not (D[i] < rt * rt or mnx[i] > dl or mny[i] > dl)]
        cok = not bad
        info['corner_holders'] = bad
    elif cls == 'central':
        rt, rho2 = F(cert['rt']), F(cert['rho2'])
        hit = [i for i in range(N) if D[i] >= rt * rt and (sq[i][0] - L / 2) ** 2 + (sq[i][1] - L / 2) ** 2 <= rho2]
        cok = bool(hit)
        info['central_squares'] = hit
    elif cls == 'afar':
        rt, dl = F(cert['rt']), F(cert['delta'])
        hit = [i for i in range(N) if D[i] >= rt * rt and min(mnx[i], mny[i], L - mxx[i], L - mxy[i]) >= dl]
        cok = bool(hit)
        info['afar_squares'] = hit
    elif cls == 'cpoint':
        # every square: tilt <= tau (D >= rt^2, rt >= cos 2tau) or the centre point is not interior to it
        rt = F(cert['rt'])
        bad = []
        for i in range(N):
            c_, s_ = S[i][1]
            dx, dy = L / 2 - sq[i][0], L / 2 - sq[i][1]
            u, w = c_ * dx + s_ * dy, -s_ * dx + c_ * dy
            interior = abs(u) < H and abs(w) < H
            if not (D[i] >= rt * rt or not interior):
                bad.append(i)
        cok = not bad
        info['steep_squares_containing_centre'] = bad
    elif cls in ('frame', 'wall'):
        rt, dl, k = F(cert['rt']), F(cert['delta']), int(cert['k'])
        if cls == 'frame':
            near = [i for i in range(N) if not (D[i] < rt * rt or min(mnx[i], mny[i], L - mxx[i], L - mxy[i]) > dl)]
        else:
            near = [i for i in range(N) if not (D[i] < rt * rt or mnx[i] > dl)]
        cok = len(near) <= k - 1
        info['near_count'] = len(near)
    else:
        return False, {'error': 'unknown class'}
    if 'count_upper' in cert:        # optional: #{i : D(i) > r^2} <= max  (squares with tilt < acos(r)/2)
        r_, mx_ = F(cert['count_upper']['r']), int(cert['count_upper']['max'])
        cu = sum(1 for i in range(N) if D[i] > r_ * r_)
        info['count_upper'] = cu
        cok = cok and cu <= mx_
    ok = cont and nsep == npairs and Lok and cok
    info.update(containment=cont, pairs=npairs, separated_pairs=nsep, L=float(L), L_le_Lclaim=Lok, class_ok=cok)
    return ok, info


def build(infile, line, cls, P, Lclaim, f1=1 + 1e-6, nudge=2e-8):
    r = [json.loads(l) for l in open(infile)][line]
    X = list(r['X'])
    L0 = r['L']
    xs, ys, ts = X[:N], X[N:2 * N], X[2 * N:3 * N]
    cert = dict(cls=cls, P=P, source='%s line %d (float L=%.10f)' % (infile.split('/')[-1], line, L0),
                Lclaim=str(Lclaim))
    # rational class thresholds (exact) and float target tilt windows for nudging
    lo_t = [None] * N
    hi_t = [None] * N
    if cls == 'band':
        t1, t2, k = P
        cert.update(r1=str(rat_cos2(t1, True)), r2=str(rat_cos2(t2, False)), k=int(k))
        for i in range(N):
            th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
            tau = abs(math.degrees(th))
            if t1 - 1e-5 <= tau <= t2 + 1e-5:
                lo_t[i], hi_t[i] = t1, t2
    elif cls in ('corner', 'frame', 'wall'):
        tt = P[0] if cls == 'corner' else P[1]
        dl = P[1] if cls == 'corner' else P[2]
        cert.update(rt=str(rat_cos2(tt, True) if tt < 45 else F(0)), delta=str(F(dl).limit_denominator(10 ** 6)))
        if cls != 'corner':
            cert['k'] = int(P[0])
        for i in range(N):
            th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
            tau = abs(math.degrees(th))
            if tt - 1e-5 <= tau <= tt + 1e-3:
                lo_t[i] = tt
    elif cls == 'afar':
        tt, dl = P
        cert.update(rt=str(rat_cos2(tt, False)), delta=str(F(dl).limit_denominator(10 ** 6)))
        for i in range(N):
            th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
            tau = abs(math.degrees(th))
            if tt - 1e-3 <= tau <= tt + 1e-5:
                hi_t[i] = tt
    elif cls == 'cpoint':
        tt = P[0]
        cert.update(rt=str(rat_cos2(tt, False)))
        for i in range(N):
            th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
            tau = abs(math.degrees(th))
            if tt - 1e-3 <= tau <= tt + 1e-5:
                hi_t[i] = tt
    elif cls == 'central':
        tt, rho = P
        cert.update(rt=str(rat_cos2(tt, False)), rho2=str(F(rho * rho).limit_denominator(10 ** 9)))
        for i in range(N):
            th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
            tau = abs(math.degrees(th))
            if tt - 1e-3 <= tau <= tt + 1e-5:
                hi_t[i] = tt
    sq = []
    for i in range(N):
        th = ts[i] - (math.pi / 2) * math.floor(ts[i] / (math.pi / 2) + 0.5)
        tau = abs(th)
        sg = 1.0 if th >= 0 else -1.0
        if lo_t[i] is not None and tau < math.radians(lo_t[i]) + nudge:
            tau = math.radians(lo_t[i]) + nudge
        if hi_t[i] is not None and tau > math.radians(hi_t[i]) - nudge:
            tau = math.radians(hi_t[i]) - nudge
        u = rat(math.tan(sg * tau / 2), 10 ** 13)
        sq.append([rat(xs[i] * f1, 10 ** 13), rat(ys[i] * f1, 10 ** 13), u])
    cert['L'] = str(rat(L0 * f1, 10 ** 13) + F(1, 10 ** 12))
    cert['squares'] = [[str(a), str(b), str(c)] for (a, b, c) in sq]
    return cert


def main():
    if sys.argv[1] == 'check':
        ok, info = check(json.load(open(sys.argv[2])))
        print(dict(ok=ok, **info))
        sys.exit(0 if ok else 1)
    infile, line, cls = sys.argv[2], int(sys.argv[3]), sys.argv[4]
    P = [float(v) for v in sys.argv[5].split(',')]
    Lclaim = F(int(sys.argv[6]), int(sys.argv[7]))
    f1 = float(sys.argv[9]) if len(sys.argv) > 9 else 1 + 1e-6
    cert = build(infile, line, cls, P, Lclaim, f1=f1)
    ok, info = check(cert)
    print(dict(ok=ok, **info))
    json.dump(cert, open(sys.argv[8], 'w'), indent=1)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
