#!/usr/bin/env python3
"""Derive negative-control certificates from a THR1 certificate (exact integers, stdlib).
Each control must be rejected by ../thr_verify.py for the stated reason.

usage: python make_controls.py CERT OUTDIR
Controls written (OUTDIR/<name>.txt):
  neg_k3        every 2-of-3 feature becomes 3-of-3 (budget unchanged: floor(3/3) = floor(3/2) = 1)
                -> must fail by a failing box (charge < W0 somewhere)
  neg_k1        every feature threshold lowered to 1 (verifier recomputes the budget with
                capacity floor(m/1) = m) -> must fail the exact budget check
  neg_featW1    the heaviest feature orbit gets weight 1 (D4 invariance kept) -> failing box
  neg_nofeat    all features removed (point-only restriction of the same weights) -> failing box
  neg_move      the heaviest point orbit moved by +1/8 in its representative x coordinate
                (all D4 images moved consistently) -> failing box
  neg_W0up      W0 raised by 0.5 percent -> failing box
  neg_E1        container scaled to L = 1200/256 > U (sites scaled, rounded, D4 kept) ->
                failing box (E1 is an admissible packing at U < 1200/256)
  neg_d4break   one feature of the heaviest feature orbit deleted -> exact check (D4) fails
"""
import sys, os

src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
toks = open(src, 'rb').read().decode('ascii').split()
assert toks[0] == 'THR1'
K, Lint, Hint, W0, n, nf = (int(t) for t in toks[1:7])
pos = 7
sites = []
for i in range(n):
    sites.append([int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])]); pos += 3
feats = []
for j in range(nf):
    k, W, m = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2]); pos += 3
    feats.append([k, W, [int(t) for t in toks[pos:pos + m]]]); pos += m
if pos != len(toks):
    raise SystemExit('trailing tokens')


def write(name, K_, Lint_, Hint_, W0_, sites_, feats_):
    p = os.path.join(outdir, name + '.txt')
    with open(p, 'w', encoding='ascii', newline='\n') as f:
        f.write('THR1\n%d %d %d %d %d %d\n' % (K_, Lint_, Hint_, W0_, len(sites_), len(feats_)))
        for s in sites_:
            f.write('%d %d %d\n' % tuple(s))
        for k, W, mem in feats_:
            f.write('%d %d %d %s\n' % (k, W, len(mem), ' '.join(map(str, mem))))
    print('wrote', p)


def d4(L, x, y):
    return [(x, y), (L - x, y), (x, L - y), (L - x, L - y), (y, x), (L - y, x), (y, L - x), (L - y, L - x)]


write('neg_k3', K, Lint, Hint, W0, sites, [[3 if k == 2 else k, W, mem] for k, W, mem in feats])
write('neg_k1', K, Lint, Hint, W0, sites, [[1, W, mem] for k, W, mem in feats])
write('neg_nofeat', K, Lint, Hint, W0, sites, [])
write('neg_W0up', K, Lint, Hint, W0 * 1005 // 1000, sites, feats)
# heaviest feature orbit: all features with the maximal weight whose member sets form one D4 orbit
idx = {(x, y): i for i, (x, y, w) in enumerate(sites)}
if feats:
    jmax = max(range(nf), key=lambda j: feats[j][1])
    base = feats[jmax]
    orbit = set()
    for g in range(8):
        orbit.add(frozenset(idx[d4(Lint, sites[i][0], sites[i][1])[g]] for i in base[2]))
    fo = [[k, (1 if frozenset(mem) in orbit and W == base[1] else W), mem] for k, W, mem in feats]
    write('neg_featW1', K, Lint, Hint, W0, sites, fo)
    write('neg_d4break', K, Lint, Hint, W0, sites, [f for j, f in enumerate(feats) if j != jmax])
# heaviest point orbit moved by +1/8 (2^(K-3)) in the representative x coordinate
imax = max(range(n), key=lambda i: sites[i][2])
x0, y0, wmax = sites[imax]
a, b = min(x0, Lint - x0), min(y0, Lint - y0)
if a > b:
    a, b = b, a
old = set(d4(Lint, a, b))
na = a + (1 << (K - 3))
new = set(d4(Lint, na, b))
moved = [s[:] for s in sites]
for s in moved:
    if (s[0], s[1]) in old:
        s[2] -= wmax if s[2] >= wmax else s[2]
coords = {(s[0], s[1]): i for i, s in enumerate(moved)}
for q in new:
    if q in coords:
        moved[coords[q]][2] += wmax
    else:
        coords[q] = len(moved); moved.append([q[0], q[1], wmax])
write('neg_move', K, Lint, Hint, W0, moved, feats)
# scale to 1200/256 (L on the same 2^-K grid)
L2 = 1200 * (1 << K) // 256
sc = {}
for i, (x, y, w) in enumerate(sites):
    sc[i] = ((x * L2 + Lint // 2) // Lint, (y * L2 + Lint // 2) // Lint)
# rounding x -> round(x*L2/Lint) commutes with x -> L - x only if exact; enforce D4 by
# recomputing images of representatives
rep = {}
for i, (x, y, w) in enumerate(sites):
    a, b = min(x, Lint - x), min(y, Lint - y)
    if a > b:
        a, b = b, a
    ra, rb = (a * L2 + Lint // 2) // Lint, (b * L2 + Lint // 2) // Lint
    imgs = d4(Lint, x, y)
    g = [t for t in range(8) if d4(Lint, a, b)[t] == (x, y)][0]
    rep[i] = d4(L2, ra, rb)[g]
if len(set(rep.values())) == n:
    write('neg_E1', K, L2, Hint, W0, [[rep[i][0], rep[i][1], sites[i][2]] for i in range(n)], feats)
else:
    print('neg_E1 skipped: scaled sites collide')
