"""xaudit-ext461-indep: shared exact helpers (own code; standard library only).

Written by the adversary of ext461-indep.  Nothing is imported from the
producer (Kleddamag n17 v1.0.0) or from ext461-indep; only the certificate
JSON is read.  All decisions are exact (int / fractions.Fraction).

Conventions (own derivation, see REPORT.txt section 1):
  * container [0,L]^2, L = 4613/1000; coordinate grid 1/D, D = 10^8,
    N = L*D = 461300000;  site (x,y) is the point (x/D, y/D);
  * a D4 point orbit (x,y) expands to sorted(set(images)); orbits are
    concatenated in file order; triple indices refer to that list.
    SOUNDNESS DOES NOT DEPEND ON THIS CONVENTION: the counting inequality
    holds for any finite family of sites/triples with nonnegative weights,
    and the D4 folding needs only that the family used is D4-invariant, which
    is checked under the convention actually used;
  * a row (a,b,t,B): parent half-angle tangent u in [a,b] (parent angle
    phi = 2 atan u), core half-angle tangent t (core angle theta = 2 atan t),
    core side B;  t = p/q: cos theta = C/R, sin theta = S/R with
    C = q^2-p^2, S = 2pq, R = q^2+p^2.
"""
import hashlib
import json
from fractions import Fraction as Fr

CERT_SHA = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'


def need(ok, msg):
    if not ok:
        raise SystemExit('FAIL: ' + msg)


def images(x, y, N):
    out = set()
    for (u, v) in ((x, y), (y, x)):
        for uu in (u, N - u):
            for vv in (v, N - v):
                out.add((uu, vv))
    return out


def load(path, check_hash=True):
    raw = open(path, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    if check_hash:
        need(sha == CERT_SHA, 'certificate hash')
    c = json.loads(raw)
    D = c['coordinate_denominator']
    L, A = Fr(c['L']), Fr(c['A'])
    need(L == Fr(4613, 1000) and A == Fr(99853, 100000), 'L, A')
    need(isinstance(D, int) and D > 0 and (L * D).denominator == 1, 'D')
    N = int(L * D)
    sites, w = [], []
    for x, y, wt in c['point_orbits']:
        need(all(isinstance(z, int) for z in (x, y, wt)) and wt >= 0, 'orbit entry')
        for p in sorted(images(x, y, N)):
            sites.append(p)
            w.append(wt)
    need(len(set(sites)) == len(sites), 'duplicate site')
    pos = {p: i for i, p in enumerate(sites)}
    triples, tw = [], []
    for ent in c['threshold_orbits']:
        wt = ent['weight']
        need(isinstance(wt, int) and wt >= 0, 'triple weight')
        grp = [tuple(g) for g in ent['triples']]
        for g in grp:
            need(len(g) == 3 and len(set(g)) == 3 and
                 all(isinstance(i, int) and 0 <= i < len(sites) for i in g), 'triple entry')
        triples.extend(grp)
        tw.extend([wt] * len(grp))
    return dict(raw=raw, sha=sha, c=c, D=D, L=L, A=A, N=N, sites=sites, w=w,
                pos=pos, triples=triples, tw=tw)


def row_of(cert, k):
    a, b, t, B = map(Fr, cert['c']['entries'][k])
    p, q = t.numerator, t.denominator
    C, S, R = q * q - p * p, 2 * p * q, q * q + p * p
    return a, b, t, B, C, S, R


def fsum(u):
    """cos(2 atan u) + sin(2 atan u) = (1 + 2u - u^2)/(1 + u^2)."""
    return (1 + 2 * u - u * u) / (1 + u * u)


def half_domain(cert, k):
    """H_k: legal centres (container-centred) of all parents of the row lie in
    [-H,H]^2, H = L/2 - (A/2) min(f(a), f(b))."""
    a, b, t, B, C, S, R = row_of(cert, k)
    return cert['L'] / 2 - cert['A'] * min(fsum(a), fsum(b)) / 2


def direct_charge(cert, B, C, S, R, X, Y, want_detail=False):
    """Logical charge of the CLOSED core of side B, direction (C,S)/R, centred
    at the container-centred point (X, Y) (Fractions).  Site p is captured iff
    |<p-c,e1>| <= B/2 and |<p-c,e2>| <= B/2; triple counted iff >= 2 captured."""
    D, N = cert['D'], cert['N']
    # p - c = ((2x - N)/(2D) - X, ...).  Multiply by K = 2 D * den so all integral.
    den = 1
    for z in (X, Y):
        den = den * z.denominator // __import__('math').gcd(den, z.denominator)
    K = 2 * D * den
    xc, yc = int(X * K), int(Y * K)
    m = K // (2 * D)
    # capture iff |C dx + S dy| <= R*K*B/2 (dx = K*(p-c)_x), i.e.
    # 2*den(B)*|.| <= R*K*num(B)
    lhs_scale = 2 * B.denominator
    lim = R * K * B.numerator
    cap = []
    for (x, y) in cert['sites']:
        dx = (2 * x - N) * m - xc
        dy = (2 * y - N) * m - yc
        u = C * dx + S * dy
        v = C * dy - S * dx
        cap.append(lhs_scale * abs(u) <= lim and lhs_scale * abs(v) <= lim)
    tot = 0
    for wt, cp in zip(cert['w'], cap):
        if cp:
            tot += wt
    for (i, j, l), wt in zip(cert['triples'], cert['tw']):
        if cap[i] + cap[j] + cap[l] >= 2:
            tot += wt
    if want_detail:
        return tot, cap
    return tot
