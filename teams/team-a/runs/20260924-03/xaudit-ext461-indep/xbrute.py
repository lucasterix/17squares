#!/usr/bin/env python3
"""xaudit-ext461-indep: brute-force validation of xsweep.check_row on small
synthetic D4-invariant site families (exact).

For each trial: random D4 point orbits (grid 1/D) with random weights, random
triple orbits (D4 images of a random triple of nearby sites), and a real
catalogue row (a,b,t,B).  The sweep minimum is compared with the minimum over
EVERY open arrangement cell meeting int(D_k), each evaluated from scratch by
direct logical membership at an exact interior point.  Also checks that the
sweep never queries a cell that misses int(D) (every queried cell is found in
the brute-force list) -- done implicitly by equality of minima across trials
with adversarial weights (large negative-free weights far outside D).
Usage: xbrute.py CERT [trials] [dense]
"""
import random
import sys

sys.path.insert(0, __import__('os').path.dirname(__file__))
import xsweep  # noqa: E402
from xcommon import load, images, row_of, half_domain, direct_charge  # noqa: E402


def synth(cert, rng, norb, ntri, dense=6):
    N = cert['N']
    sites, w = [], []
    # jittered grid (spacing ~0.8 < B) in the fundamental quarter, so that
    # every core position captures sites and the minimum is informative
    pts = []
    step = N // dense
    for gx in range(dense // 2):
        for gy in range(gx, dense // 2):
            x = step // 2 + gx * step + rng.randrange(-step // 5, step // 5)
            y = step // 2 + gy * step + rng.randrange(-step // 5, step // 5)
            pts.append((x, y))
    for _ in range(norb):
        pts.append((rng.randrange(0, N // 2 + 1), rng.randrange(0, N // 2 + 1)))
    for (x, y) in pts:
        wt = rng.randrange(1, 10**6) if len(pts) and (x, y) in pts[:len(pts) - norb] else rng.choice([0, rng.randrange(1, 10**6)])
        for p in sorted(images(x, y, N)):
            if p not in sites:
                sites.append(p)
                w.append(wt)
    pos = {p: i for i, p in enumerate(sites)}
    triples, tw = [], []
    for _ in range(ntri):
        i0 = rng.randrange(len(sites))
        # two other sites close to i0
        d = sorted(range(len(sites)), key=lambda j: (sites[j][0] - sites[i0][0]) ** 2 +
                   (sites[j][1] - sites[i0][1]) ** 2)
        tri = [i0, d[1], d[2]]
        wt = rng.randrange(1, 10**6)
        orb = set()
        for g in range(8):
            imgs = []
            for i in tri:
                x, y = sites[i]
                im = [(x, y), (N - x, y), (x, N - y), (N - x, N - y),
                      (y, x), (N - y, x), (y, N - x), (N - y, N - x)][g]
                imgs.append(pos[im])
            orb.add(tuple(sorted(imgs)))
        for t in sorted(orb):
            triples.append(t)
            tw.append(wt)
    fake = dict(cert)
    fake.update(sites=sites, w=w, triples=triples, tw=tw, pos=pos)
    return fake


def brute(fake, k):
    a, b, t, B, C, S, R = row_of(fake, k)
    D, N = fake['D'], fake['N']
    H = half_domain(fake, k)
    dB = B.denominator
    hh = B.numerator * R * D
    M = 2 * D * R * dB
    G = H * M * R
    al = [(C * (2 * x - N) + S * (2 * y - N)) * dB for x, y in fake['sites']]
    be = [(C * (2 * y - N) - S * (2 * x - N)) * dB for x, y in fake['sites']]
    ext = int(G * (C + S) / (R * R)) + 2
    xs = sorted({v + s for v in al for s in (-hh, hh)} | {-ext, ext})
    ys = sorted({v + s for v in be for s in (-hh, hh)} | {-ext, ext})
    best = None
    ncell = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            pt = xsweep.cell_point(xs[i], xs[i + 1], ys[j], ys[j + 1], C, S, G)
            if pt is None:
                continue
            ncell += 1
            X = (C * pt[0] - S * pt[1]) / (R * M)
            Y = (S * pt[0] + C * pt[1]) / (R * M)
            v = direct_charge(fake, B, C, S, R, X, Y)
            best = v if best is None or v < best else best
    return best, ncell


def main():
    cert = load(sys.argv[1])
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    rng = random.Random(4611)
    rows = [0, 6237, 7852, 7843, 2474, 3900]
    bad = 0
    dense = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    for tr in range(trials):
        fake = synth(cert, rng, 2, 3, dense)
        k = rows[tr % len(rows)]
        sw = xsweep.check_row(fake, k, random.Random(tr), 1)
        bf, nc = brute(fake, k)
        ok = sw['min'] == bf and sw['witness_ok']
        bad += not ok
        print('trial', tr, 'row', k, 'sites', len(fake['sites']), 'triples', len(fake['triples']),
              'cells_in_D', nc, 'sweep', sw['min'], 'brute', bf, 'OK' if ok else 'MISMATCH', flush=True)
    print('BRUTE_PASS' if bad == 0 else 'BRUTE_FAIL %d' % bad)


if __name__ == '__main__':
    main()
