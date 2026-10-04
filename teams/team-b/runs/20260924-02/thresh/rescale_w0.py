#!/usr/bin/env python3
"""rescale_w0.py -- write a copy of a THR1 certificate with a smaller target W0' (exact integers).

Team B worker `thresh`, run 20260924-02.  Python 3.12 stdlib; never run with `python -O`.
Pure rescaling: sites, weights and features are copied byte for byte; only W0 in the header
changes.  Refuses unless the budget M = sum w + sum W floor(m/k) satisfies M < NSQ * W0'
(so hypothesis (b) of the exclusion principle still holds).  Whether hypothesis (a) holds for
W0' is decided only by thr_verify.py.

usage: python rescale_w0.py IN.txt OUT.txt W0NEW [--nsq 17]
"""
import argparse

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('w0new', type=int)
ap.add_argument('--nsq', type=int, default=17)
a = ap.parse_args()
text = open(a.src, 'rb').read().decode('ascii')
lines = text.split('\n')
if lines[0] != 'THR1':
    raise SystemExit('not THR1')
K, Lint, Hint, W0, n, nf = (int(v) for v in lines[1].split())
toks = ' '.join(lines[2:]).split()
pos = 0
M = 0
for i in range(n):
    M += int(toks[pos + 2]); pos += 3
for j in range(nf):
    k, W, m = int(toks[pos]), int(toks[pos + 1]), int(toks[pos + 2])
    M += W * (m // k); pos += 3 + m
if pos != len(toks):
    raise SystemExit('trailing tokens')
if not (0 < a.w0new < W0):
    raise SystemExit('W0new must be in (0, W0)')
if not M < a.nsq * a.w0new:
    raise SystemExit(f'budget check fails: M = {M} >= {a.nsq} * {a.w0new}')
lines[1] = '%d %d %d %d %d %d' % (K, Lint, Hint, a.w0new, n, nf)
with open(a.dst, 'w', encoding='ascii', newline='\n') as f:
    f.write('\n'.join(lines))
print(f'{a.dst}: W0 {W0} -> {a.w0new}; M = {M} = {M / a.w0new:.6f} W0\' < {a.nsq} W0\'; '
      f'boxes need charge >= {a.w0new / W0:.9f} of the old W0')
