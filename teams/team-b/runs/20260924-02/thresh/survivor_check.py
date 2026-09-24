#!/usr/bin/env python3
"""survivor_check.py -- EXACT charge of a THR1 certificate at explicit rational parent poses.

Team B worker `thresh`, run 20260924-02 (B-20260924-007).  Python 3.12 standard library only;
all decisions are exact Fraction comparisons.  Never run with `python -O`.

For every candidate pose (x, y, tau) of the input list (floats, e.g. failing-box centres from
discovery/failscan.py or logs of thr_verify.py) the pose is rounded to the dyadic grid 2^-B
(centre and tau = tan(theta/2)); theta = 2 arctan(tau) then has rational cos and sin.  The pose
is kept only if the PARENT unit square P(c, theta) lies in [0, L]^2 (checked exactly on its four
vertices).  The exact charge
        C(Q_h(c, theta)) = sum_{p in Q_h} w(p) + sum_f W_f [ |H_f cap Q_h| >= k_f ]
(closed core, h = Hint/2^K from the certificate) is computed from scratch and compared with W0.
A legal pose with C < W0 is a NAMED SURVIVOR: it refutes hypothesis (a) of the exclusion
principle for this certificate (the certificate is invalid; nothing is said about s_17).

usage: python survivor_check.py CERT POSES.json [--B 40] [--json out.json]
POSES.json: {"fails": [[x, y, tau, ...], ...]}  (failscan.py output) or a plain list.
"""
import sys, os, json, hashlib, argparse
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thr_verify as tv  # noqa: E402


def exact_charge(sites, feats, h, cx, cy, co, si):
    inside = []
    for (x, y, w) in sites:
        dx, dy = x - cx, y - cy
        if dx > 1 or dx < -1 or dy > 1 or dy < -1:
            inside.append(False)
            continue
        a = dx * co + dy * si
        b = -dx * si + dy * co
        inside.append(-h <= a <= h and -h <= b <= h)
    tot = sum(w for (x, y, w), ins in zip(sites, inside) if ins)
    for (k, W, mem) in feats:
        if sum(1 for i in mem if inside[i]) >= k:
            tot += W
    return tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert'); ap.add_argument('poses')
    ap.add_argument('--B', type=int, default=40)
    ap.add_argument('--json', default=None)
    a = ap.parse_args()
    raw = open(a.cert, 'rb').read()
    K, Lint, Hint, W0, sites_i, feats = tv.parse_cert_bytes(raw)
    bad, tot, _ = tv.exact_checks(K, Lint, Hint, W0, sites_i, feats, 17)
    L = F(Lint, 1 << K)
    h = F(Hint, 1 << K)
    sites = [(F(x, 1 << K), F(y, 1 << K), w) for (x, y, w) in sites_i]
    pr = json.loads(open(a.poses, 'rb').read())
    lst = pr['fails'] if isinstance(pr, dict) else pr
    ONE = 1 << a.B
    seen = set()
    res = []
    nill = 0
    for e in lst:
        X, Y, T = round(e[0] * ONE), round(e[1] * ONE), round(e[2] * ONE)
        if (X, Y, T) in seen:
            continue
        seen.add((X, Y, T))
        cx, cy, tau = F(X, ONE), F(Y, ONE), F(T, ONE)
        den = 1 + tau * tau
        co, si = (1 - tau * tau) / den, 2 * tau / den
        legal = True
        for e1 in (1, -1):
            for e2 in (1, -1):
                vx = cx + F(e1, 2) * co - F(e2, 2) * si
                vy = cy + F(e1, 2) * si + F(e2, 2) * co
                if not (0 <= vx <= L and 0 <= vy <= L):
                    legal = False
        if not legal:
            nill += 1
            continue
        C = exact_charge(sites, feats, h, cx, cy, co, si)
        res.append((F(C, W0), X, Y, T))
    res.sort()
    print(f'survivor_check: cert {a.cert} (sha256 {hashlib.sha256(raw).hexdigest()[:16]}...), '
          f'exact checks {"PASS" if not bad else bad[:2]}, budget/W0 = {tot / W0:.6f}; '
          f'poses {len(seen)} distinct, {nill} illegal after rounding, {len(res)} legal evaluated')
    nsurv = sum(1 for r in res if r[0] < 1)
    if res:
        c, X, Y, T = res[0]
        print(f'minimum exact charge/W0 = {c.numerator}/{c.denominator} = {float(c):.9f} at '
              f'c = ({X}/2^{a.B}, {Y}/2^{a.B}) ~ ({X / ONE:.9f}, {Y / ONE:.9f}), '
              f'tau = {T}/2^{a.B} ~ {T / ONE:.9f}')
    print(('SURVIVORS: %d legal rational poses with exact core charge < W0 (certificate refuted)' % nsurv)
          if nsurv else 'no survivor among the listed poses (this is NOT a verification)')
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'cert': a.cert, 'cert_sha256': hashlib.sha256(raw).hexdigest(),
                       'poses': a.poses, 'B': a.B, 'n_legal': len(res), 'n_survivors': nsurv,
                       'worst': [[str(c), X, Y, T] for (c, X, Y, T) in res[:10]]}, f, indent=1)
            f.write('\n')


if __name__ == '__main__':
    main()
