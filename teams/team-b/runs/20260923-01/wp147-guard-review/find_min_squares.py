#!/usr/bin/env python3
"""find_min_squares.py -- wp147-guard-review (Team B run 20260923-01).

Finds explicit closed unit squares inside [0,L]^2 whose weight under a certificate is small,
and reports their EXACT weight (fractions.Fraction membership, exact containment).

The SEARCH is discovery (float guidance for rotated squares); the REPORTED weights and the
containment of each witness square are exact.  The witnesses are used to build negative
controls that are certainly false: a certificate whose threshold W0' exceeds the exact weight
of an explicit contained closed unit square violates hypothesis (a), so a sound verifier must
reject it.

Usage: python find_min_squares.py CERT OUT.json
"""
import sys, json, math, bisect, random
from fractions import Fraction as F


def parse(path):
    toks = open(path, 'rb').read().decode('ascii').split()
    K, Lint, W0, n = map(int, toks[:4])
    assert len(toks) == 4 + 3 * n
    pts = [tuple(map(int, toks[4 + 3 * i:7 + 3 * i])) for i in range(n)]
    return K, Lint, W0, pts


def exact_weight(pts, K, cx, cy, C, S):
    """Exact weight of the closed square with centre (cx,cy) (real units, Fractions) and
    unit direction u=(C,S), v=(-S,C) (Fractions with C^2+S^2=1).  Points are (X,Y,w) with real
    coordinates X/2^K."""
    assert C * C + S * S == 1
    den = 1 << K
    tot = 0
    inside = []
    for (x, y, w) in pts:
        dx = F(x, den) - cx
        dy = F(y, den) - cy
        a = dx * C + dy * S
        b = -dx * S + dy * C
        if abs(a) <= F(1, 2) and abs(b) <= F(1, 2):
            tot += w
            inside.append((x, y, w))
    return tot, inside


def contained(L, cx, cy, C, S):
    r = (abs(C) + abs(S)) / 2
    return r <= cx <= L - r and r <= cy <= L - r


def axis_search(K, Lint, pts):
    """Exact search over axis-aligned closed squares [a,a+1]x[b,b+1] with a,b in the finite set
    of combinatorially relevant positions (just right of a point coordinate, or so that the
    right side is just left of a point coordinate, plus the two walls).  Work at scale 2^(K+1)
    so that 'just' = 1 unit (points lie on the 2^-K lattice)."""
    U = 1 << (K + 1)                     # 1 at scale 2^(K+1)
    Lz = 2 * Lint
    P2 = sorted((2 * x, 2 * y, w) for (x, y, w) in pts)
    xs = [p[0] for p in P2]
    coords = sorted(set(2 * x for (x, _, _) in pts) | set(2 * y for (_, y, _) in pts))
    cand = {0, Lz - U}
    for c in coords:
        cand.add(c + 1)
        cand.add(c - U - 1)
    cand = sorted(a for a in cand if 0 <= a <= Lz - U)
    best = []
    for a in cand:
        lo = bisect.bisect_left(xs, a)
        hi = bisect.bisect_right(xs, a + U)
        sel = sorted((p[1], p[2]) for p in P2[lo:hi])
        ys = [s[0] for s in sel]
        pre = [0]
        for s in sel:
            pre.append(pre[-1] + s[1])
        for b in cand:
            wgt = pre[bisect.bisect_right(ys, b + U)] - pre[bisect.bisect_left(ys, b)]
            best.append((wgt, a, b))
        best.sort()
        del best[20:]
    out = []
    for (wgt, a, b) in best[:5]:
        cx = F(a, U) + F(1, 2)                # a is at scale 2^(K+1); centre = a + 1/2
        cy = F(b, U) + F(1, 2)
        out.append((cx, cy, F(1), F(0)))
    return out


PYTH = [  # tau = m/n  ->  cos = (n^2-m^2)/(n^2+m^2), sin = 2mn/(n^2+m^2); all tau <= 12/29 < sqrt2-1
    (1, 9), (1, 7), (1, 5), (1, 4), (2, 7), (1, 3), (3, 8), (2, 5), (12, 29)]


def rot_search(K, Lint, pts, m, n, rng, step=F(1, 64)):
    C = F(n * n - m * m, n * n + m * m)
    S = F(2 * m * n, n * n + m * m)
    L = F(Lint, 1 << K)
    r = (C + S) / 2
    fp = [(x / (1 << K), y / (1 << K), w) for (x, y, w) in pts]
    cf, sf = float(C), float(S)
    # bucket grid for float discovery
    cell = 0.75
    buckets = {}
    for p in fp:
        buckets.setdefault((int(p[0] / cell), int(p[1] / cell)), []).append(p)

    def fweight(cx, cy):
        tot = 0
        i0, j0 = int(cx / cell), int(cy / cell)
        for i in (i0 - 1, i0, i0 + 1):
            for j in (j0 - 1, j0, j0 + 1):
                for (x, y, w) in buckets.get((i, j), ()):
                    dx, dy = x - cx, y - cy
                    if abs(dx * cf + dy * sf) <= 0.5 and abs(-dx * sf + dy * cf) <= 0.5:
                        tot += w
        return tot
    lo, hi = float(r), float(L) - float(r)
    k = int((hi - lo) / float(step))
    cands = []
    for i in range(k + 1):
        for j in range(k + 1):
            cx, cy = lo + i * float(step), lo + j * float(step)
            cands.append((fweight(cx, cy), i, j))
    cands.sort()
    res = []
    for (wf, i, j) in cands[:6]:
        # local refinement on the 1/4096 lattice (discovery)
        cx = F(r) + i * step
        cy = F(r) + j * step
        cur = wf
        h = F(1, 4096)
        for _ in range(400):
            dx = rng.randint(-16, 16) * h
            dy = rng.randint(-16, 16) * h
            nx, ny = cx + dx, cy + dy
            if not contained(L, nx, ny, C, S):
                continue
            v = fweight(float(nx), float(ny))
            if v <= cur:
                cur, cx, cy = v, nx, ny
        res.append((cx, cy, C, S))
    return res


def main():
    cert, out = sys.argv[1], sys.argv[2]
    K, Lint, W0, pts = parse(cert)
    L = F(Lint, 1 << K)
    rng = random.Random(20260923)
    cands = axis_search(K, Lint, pts)
    for (m, n) in PYTH:
        cands += rot_search(K, Lint, pts, m, n, rng)
    wit = []
    for (cx, cy, C, S) in cands:
        assert contained(L, cx, cy, C, S)
        wgt, inside = exact_weight(pts, K, cx, cy, C, S)
        wit.append({'cx': str(cx), 'cy': str(cy), 'cos': str(C), 'sin': str(S),
                    'exact_weight': wgt, 'slack_over_W0': wgt - W0,
                    'n_points_inside': len(inside), 'contained_exact': True})
    wit.sort(key=lambda d: d['exact_weight'])
    rec = {'certificate': cert, 'K': K, 'Lint': Lint, 'W0': W0,
           'note': 'search = discovery; exact_weight and containment = exact (Fraction)',
           'min_exact_weight': wit[0]['exact_weight'], 'witnesses': wit[:25]}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    for d in wit[:12]:
        print(d['exact_weight'], d['slack_over_W0'], d['cos'], d['sin'], d['cx'], d['cy'],
              d['n_points_inside'])
    bad = [d for d in wit if d['exact_weight'] < W0]
    print('squares with exact weight < W0:', len(bad))


if __name__ == '__main__':
    main()
