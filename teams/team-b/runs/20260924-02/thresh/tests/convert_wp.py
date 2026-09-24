#!/usr/bin/env python3
"""Convert a wp_verify certificate ("K Lint W0 n" + n x "X Y w") to THR1 format with whole
squares (h = 1/2, Hint = 2^(K-1)) or a given core half side, and no features.
usage: python convert_wp.py IN OUT [--hint HINT]"""
import sys
src, dst = sys.argv[1], sys.argv[2]
toks = open(src, 'rb').read().decode('ascii').split()
K, Lint, W0, n = (int(t) for t in toks[:4])
hint = 1 << (K - 1)
if '--hint' in sys.argv:
    hint = int(sys.argv[sys.argv.index('--hint') + 1])
with open(dst, 'w', encoding='ascii', newline='\n') as f:
    f.write('THR1\n%d %d %d %d %d %d\n' % (K, Lint, hint, W0, n, 0))
    for i in range(n):
        f.write('%s %s %s\n' % tuple(toks[4 + 3 * i: 7 + 3 * i]))
print('wrote', dst, 'K', K, 'Lint', Lint, 'Hint', hint, 'n', n)
