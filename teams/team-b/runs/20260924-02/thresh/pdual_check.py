#!/usr/bin/env python3
"""pdual_check.py -- EXACT lower bound for POINT-ONLY charging on a fixed site set (LP duality).

Team B worker `thresh`, run 20260924-02 (B-20260924-007).  Python 3.12 standard library only;
every decision is an exact integer comparison.  Never run with `python -O`.

Statement checked.  Let SIGMA be the set of ALL sites of the THR1 certificate CERT (weights and
features are ignored; only the positions, the container side L = Lint/2^K and the core half side
h = Hint/2^K are used).  Let (c_j, theta_j), j = 1..N, be the D4 images of the rational poses of
the dual file (each pose rounded to the 2^-B grid in c and in tau = tan(theta/2); centres clamped
so that the PARENT unit square P(c, theta) lies in [0, L]^2, checked exactly on its four
vertices), with masses x_j >= 0 (dyadic rationals; the mass of a pose is split equally over its
distinct D4 images).  Put  depth(p) = sum_j x_j [p in Q_h(c_j, theta_j)]  (closed core) and
D = max_{p in SIGMA} depth(p).  If D > 0 then for EVERY weight function w : SIGMA -> [0, inf)
such that  sum_{p in SIGMA cap Q_h(c, theta)} w(p) >= W0  for every legal pose (c, theta)
(it suffices: for the N listed poses),

        sum_p w(p)  >=  sum_p w(p) depth(p) / D  =  (1/D) sum_j x_j sum_{p in Q_j} w(p)
                    >=  W0 * (sum_j x_j) / D  =:  beta * W0 .

So no point-only certificate supported on SIGMA (same L, h, W0; D4 symmetry NOT assumed) has
budget below beta W0.  Output: beta exactly and in decimal.

usage: python pdual_check.py CERT DUAL.json [--B 40] [--json out.json] [--mixed]
DUAL.json: {"L": "1180/256", "pl": [[cx, cy, theta, x], ...]} (floats; from mdisc.js --dumpx).

--mixed (added on relaunch 3): additionally evaluate CERT's OWN charging scheme (its point weights
AND its k-of-m features, closed core h) exactly at the SAME expanded rational poses, and report
c = min charge / W0 and the budget ratio M / (c W0), M = sum w + sum W floor(m/k) (computed here,
as in thr_verify.py).  Then CERT's scheme scaled by 1/c has charge >= W0 at every listed pose with
budget ratio M/(c W0).  If M/(c W0) < beta, the mixed scheme strictly beats every point-only
weighting supported on the same sites on this finite pose set (an exact statement about the
finite relaxation only; it says nothing about the continuum).
"""
import sys, json, hashlib, argparse, math
from fractions import Fraction as F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert'); ap.add_argument('dual')
    ap.add_argument('--B', type=int, default=40)
    ap.add_argument('--json', default=None)
    ap.add_argument('--mixed', action='store_true')
    a = ap.parse_args()
    raw = open(a.cert, 'rb').read()
    toks = raw.decode('ascii').split()
    if toks[0] != 'THR1':
        raise SystemExit('not a THR1 certificate')
    K, Lint, Hint, W0, n, nf = (int(t) for t in toks[1:7])
    sites = [(int(toks[7 + 3 * i]), int(toks[8 + 3 * i])) for i in range(n)]
    if len(set(sites)) != n:
        raise SystemExit('duplicate sites')
    draw = open(a.dual, 'rb').read()
    dual = json.loads(draw)
    if F(dual['L']) != F(Lint, 1 << K):
        raise SystemExit('L of the dual file differs from the certificate')
    B = a.B
    if B < K:
        raise SystemExit('B must be >= K')
    ONE = 1 << B
    LB = Lint << (B - K)                      # L at scale 2^B
    # sites at scale 2^B
    SB = [(x << (B - K), y << (B - K)) for (x, y) in sites]
    # bucket sites (cell size 1 at scale 2^B)
    buck = {}
    for i, (x, y) in enumerate(SB):
        buck.setdefault((x >> B, y >> B), []).append(i)

    def legal_clamp(cx, cy, N):
        """Clamp the centre (scale 2^B) so that the parent unit square with tau = N/2^B lies in
        [0,L]^2.  Returns exact rational centre (Fractions at scale 1) and the pose data."""
        D2 = ONE * ONE + N * N
        co = F(ONE * ONE - N * N, D2)
        si = F(2 * N * ONE, D2)
        # vertex offsets  (+-1/2) u + (+-1/2) v,  u = (co, si), v = (-si, co)
        offx = [F(e1, 2) * co - F(e2, 2) * si for e1 in (1, -1) for e2 in (1, -1)]
        offy = [F(e1, 2) * si + F(e2, 2) * co for e1 in (1, -1) for e2 in (1, -1)]
        L = F(Lint, 1 << K)
        lox, hix = -min(offx), L - max(offx)
        loy, hiy = -min(offy), L - max(offy)
        if lox > hix or loy > hiy:
            raise SystemExit('no legal centre for this angle')
        x = F(cx, ONE); y = F(cy, ONE)
        x = min(max(x, lox), hix); y = min(max(y, loy), hiy)
        # final exact legality check on the vertices
        for ox, oy in zip(offx, offy):
            if not (0 <= x + ox <= L and 0 <= y + oy <= L):
                raise SystemExit('illegal pose after clamping')
        return x, y

    poses = {}      # (X, Y, N) with X,Y Fractions -> mass numerator at scale 2^-(B+3)
    total = 0       # sum of masses, scale 2^-B  (x_j = M_j / 2^B)
    nin = 0
    for (cx, cy, th, xm) in dual['pl']:
        if not (xm > 0):
            continue
        tau = math.tan(th / 2)
        N = round(tau * ONE)
        M = int(xm * ONE)                      # floor of a positive float at scale 2^B (exact)
        if M <= 0:
            continue
        x, y = legal_clamp(round(cx * ONE), round(cy * ONE), N)
        L = F(Lint, 1 << K)
        imgs = {(x, y, N), (L - x, y, -N), (x, L - y, -N), (L - x, L - y, N),
                (y, x, -N), (L - y, x, N), (y, L - x, N), (L - y, L - x, -N)}
        if N == 0:
            imgs = {(u, v, 0) for (u, v, _) in imgs}
        k = len(imgs)
        if 8 % k:
            raise SystemExit('unexpected orbit size')
        for im in imgs:
            poses[im] = poses.get(im, 0) + M * (8 // k)
        total += M
        nin += 1
    # depth at every site, exact (numerators at scale 2^-(B+3))
    depth = [0] * n
    HB = Hint                                   # h = Hint / 2^K
    ntest = 0
    for (x, y, N), m in poses.items():
        # centre at a common denominator: x = xn/xd
        D2 = ONE * ONE + N * N
        A1 = ONE * ONE - N * N                  # cos * D2
        A2 = 2 * N * ONE                        # sin * D2
        cxf, cyf = x, y
        den = cxf.denominator * cyf.denominator
        # scale 2^B * den: site coordinate p*2^B*den, centre c*2^B*den
        cxs = cxf.numerator * cyf.denominator * ONE
        cys = cyf.numerator * cxf.denominator * ONE
        gx, gy = int(x), int(y)
        for bx in range(gx - 1, gx + 2):
            for by in range(gy - 1, gy + 2):
                for i in buck.get((bx, by), ()):
                    px, py = SB[i]
                    dx = px * den - cxs
                    dy = py * den - cys
                    ntest += 1
                    # |dx co + dy si| <= h  <=>  |dx A1 + dy A2| * 2^K <= Hint * D2 * 2^B * den
                    rhs = HB * D2 * ONE * den
                    if abs(dx * A1 + dy * A2) << K > rhs:
                        continue
                    if abs(-dx * A2 + dy * A1) << K > rhs:
                        continue
                    depth[i] += m
    Dmax = max(depth)
    if Dmax <= 0:
        raise SystemExit('zero depth everywhere')
    total_q = F(total, ONE)
    D_q = F(Dmax, ONE << 3)
    beta = total_q / D_q
    imax = depth.index(Dmax)
    print(f'pdual_check: cert {a.cert} (sha256 {hashlib.sha256(raw).hexdigest()[:16]}...), '
          f'dual {a.dual} (sha256 {hashlib.sha256(draw).hexdigest()[:16]}...)')
    print(f'sites {n}, L = {Lint}/2^{K}, h = {Hint}/2^{K}; dual poses {nin} -> {len(poses)} '
          f'distinct D4 images (all legal, exact); membership tests {ntest}')
    print(f'sum x = {float(total_q):.9f}, max depth D = {float(D_q):.9f} at site {sites[imax]}')
    print(f'PASS: every point-only weighting supported on these {n} sites with core charge >= W0 '
          f'at the listed legal poses has budget >= beta W0, beta = sum x / D = '
          f'{beta.numerator}/{beta.denominator} = {float(beta):.9f}')
    mixed = None
    if a.mixed:
        # weights and features of CERT (thr_verify.py remains the acceptance parser)
        pos = 7 + 3 * n
        wts = [int(toks[9 + 3 * i]) for i in range(n)]
        if min(wts) < 0:
            raise SystemExit('negative weight')
        feats = []
        for j in range(nf):
            k, W, m = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])
            mem = [int(t) for t in toks[pos + 3:pos + 3 + m]]
            pos += 3 + m
            if not (1 <= k <= m and W >= 0 and len(mem) == m and len(set(mem)) == m
                    and all(0 <= i < n for i in mem)):
                raise SystemExit('malformed feature %d' % j)
            feats.append((k, W, mem))
        if pos != len(toks):
            raise SystemExit('trailing tokens in CERT')
        Mbud = sum(wts) + sum(W * (len(mem) // k) for (k, W, mem) in feats)
        fof = {}
        for j, (k, W, mem) in enumerate(feats):
            for i in mem:
                fof.setdefault(i, []).append(j)
        cmin = None
        argmin = None
        for (x, y, N) in poses:
            D2 = ONE * ONE + N * N
            A1 = ONE * ONE - N * N
            A2 = 2 * N * ONE
            den = x.denominator * y.denominator
            cxs = x.numerator * y.denominator * ONE
            cys = y.numerator * x.denominator * ONE
            rhs = HB * D2 * ONE * den
            gx, gy = int(x), int(y)
            tot = 0
            cnt = {}
            for bx in range(gx - 1, gx + 2):
                for by in range(gy - 1, gy + 2):
                    for i in buck.get((bx, by), ()):
                        px, py = SB[i]
                        dx = px * den - cxs
                        dy = py * den - cys
                        if abs(dx * A1 + dy * A2) << K > rhs:
                            continue
                        if abs(-dx * A2 + dy * A1) << K > rhs:
                            continue
                        tot += wts[i]
                        for j in fof.get(i, ()):
                            cnt[j] = cnt.get(j, 0) + 1
            for j, c in cnt.items():
                if c >= feats[j][0]:
                    tot += feats[j][1]
            if cmin is None or tot < cmin:
                cmin, argmin = tot, (x, y, N)
        if cmin <= 0:
            raise SystemExit('mixed charge vanishes at a listed pose')
        ratio = F(Mbud, cmin)
        mixed = (Mbud, cmin, ratio, argmin)
        print(f'mixed: CERT scheme budget M = {Mbud} (= {Mbud / W0:.6f} W0), min exact charge at the '
              f'{len(poses)} poses = {cmin} (= {cmin / W0:.9f} W0); scaled by W0/min it has charge '
              f'>= W0 at every listed pose with budget ratio M/min = {ratio.numerator}/{ratio.denominator} '
              f'= {float(ratio):.9f}')
        if ratio < beta:
            print(f'SEPARATION on this finite pose set: mixed {float(ratio):.9f} < point-only lower bound '
                  f'{float(beta):.9f} (identical sites, identical poses, closed core h = {Hint}/2^{K})')
        else:
            print(f'no separation on this finite pose set: mixed {float(ratio):.9f} >= beta {float(beta):.9f}')
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'cert': a.cert, 'cert_sha256': hashlib.sha256(raw).hexdigest(),
                       'dual': a.dual, 'dual_sha256': hashlib.sha256(draw).hexdigest(),
                       'B': B, 'n_sites': n, 'poses_in': nin, 'poses_expanded': len(poses),
                       'sum_x': [total_q.numerator, total_q.denominator],
                       'max_depth': [D_q.numerator, D_q.denominator],
                       'beta': [beta.numerator, beta.denominator], 'beta_float': float(beta),
                       'mixed': None if mixed is None else {
                           'budget': mixed[0], 'min_charge': mixed[1],
                           'ratio': [mixed[2].numerator, mixed[2].denominator],
                           'ratio_float': float(mixed[2]),
                           'argmin': [str(mixed[3][0]), str(mixed[3][1]), mixed[3][2]],
                           'separation': mixed[2] < beta}},
                      f, indent=1)
            f.write('\n')


if __name__ == '__main__':
    main()
