#!/usr/bin/env python3
"""wp147_v2_facts.py -- exact recomputation of the identity facts quoted inline in
WP147_PROOF_v2.tex (wording repair RW-5 of Team A's resolution wp1-repaired-check-f0).

Team B worker `wpoint`, 2026-09-23.  Python 3.12 standard library only; exact integers.
Reads only pinned files (never writes).  Checks:
  * SHA-256 of the certificate certs/WP_L1176_256.txt and of wp_verify_v2.py (raw bytes;
    the working copies are LF-only, so these equal the committed blob hashes);
  * the orbit structure of the 1848 points under the group G of the eight symmetries of
    [0,L']^2 (expected: 227 orbits of size 8 and 8 orbits of size 4), and that the weight is
    constant on every orbit;
  * the total weight 16,973,646,912 = 17*W0 - 26,353,088;
  * the Python version recorded in certs/v2_replay_WP_L1176_256.json (expected 3.12.10) and
    the two tree identities of the recorded counts.

Usage (repository root):  python teams/team-b/runs/20260922-01/wpoint/wp147_v2_facts.py
Expected final line:      WP147 v2 FACTS OK
"""
import hashlib, json, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, 'certs', 'WP_L1176_256.txt')
V2 = os.path.join(HERE, 'wp_verify_v2.py')
REC = os.path.join(HERE, 'certs', 'v2_replay_WP_L1176_256.json')
CERT_SHA = 'b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f'
V2_SHA = '67d20201549a0e4d6aa48c2908c87d029b149b91eef8fc05caa2e73aba18f068'


def sha(path):
    with open(path, 'rb') as f:
        raw = f.read()
    assert b'\r' not in raw, f'{path} is not LF-only'
    return hashlib.sha256(raw).hexdigest(), raw


def main():
    ok = True

    def check(name, cond, detail=''):
        nonlocal ok
        ok &= bool(cond)
        print(('OK   ' if cond else 'FAIL ') + name + (f': {detail}' if detail else ''))

    h, raw = sha(CERT)
    check('certificate sha256', h == CERT_SHA, h)
    h2, _ = sha(V2)
    check('wp_verify_v2.py sha256', h2 == V2_SHA, h2)

    toks = raw.decode('ascii').split()
    K, Lint, W0, n = (int(t) for t in toks[:4])
    assert len(toks) == 4 + 3 * n
    pts = {}
    for i in range(n):
        x, y, w = (int(t) for t in toks[4 + 3 * i:7 + 3 * i])
        assert (x, y) not in pts
        pts[(x, y)] = w
    check('header', (K, Lint, W0, n) == (14, 75264, 10 ** 9, 1848), f'{(K, Lint, W0, n)}')

    def images(x, y):
        L = Lint
        return {(x, y), (L - x, y), (x, L - y), (L - x, L - y), (y, x), (L - y, x), (y, L - x),
                (L - y, L - x)}

    seen = set()
    sizes = Counter()
    const = True
    for p in sorted(pts):
        if p in seen:
            continue
        orb = images(*p)
        assert all(q in pts for q in orb), 'point set not G-invariant'
        const &= len({pts[q] for q in orb}) == 1
        seen |= orb
        sizes[len(orb)] += 1
    check('orbits partition the point set', len(seen) == n, f'{len(seen)} points')
    check('weight constant on every orbit', const)
    check('orbit structure 227 x 8 + 8 x 4', dict(sizes) == {8: 227, 4: 8},
          f'{dict(sorted(sizes.items(), reverse=True))}; 227*8 + 8*4 = {227 * 8 + 8 * 4}')

    tot = sum(pts.values())
    check('total weight', tot == 16973646912 and 17 * W0 - tot == 26353088,
          f'{tot} = 17*W0 - {17 * W0 - tot}')

    with open(REC, encoding='utf-8') as f:
        rec = json.load(f)
    st = rec['stats']
    check('recorded run: python version', rec.get('python') == '3.12.10', rec.get('python'))
    check('recorded run: verifier sha256', rec.get('verifier_sha256') == V2_SHA)
    check('recorded run: counts and identities',
          (st['tasks_complete'], st['nodes'], st['closed'], st['empty'], st['split'],
           st['failures']) == (2048, 749512, 374871, 909, 373732, 0)
          and st['nodes'] == st['closed'] + st['empty'] + st['split']
          and st['closed'] + st['empty'] == st['split'] + st['top_level_tasks'],
          f"{st['closed']}+{st['empty']}+{st['split']}={st['nodes']}; "
          f"{st['closed']}+{st['empty']}={st['split']}+{st['top_level_tasks']}")
    print('WP147 v2 FACTS OK' if ok else 'WP147 v2 FACTS FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
