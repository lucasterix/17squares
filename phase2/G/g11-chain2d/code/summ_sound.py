"""summarise runs/sound.jsonl: soundness violations (bound > L + 1e-9), slack statistics per source and per candidate,
fraction of configurations with bound >= U (per L-U stratum), E1/Burns entries."""
import sys, json
import numpy as np
from data import U

rows = [json.loads(l) for l in open(sys.argv[1])]
cands = ['b1', 'uv', 'ac_sat', 'ac_dplus', 'lp_sat', 'lp_dplus']
print('records', len(rows), 'errors', sum(1 for r in rows if 'error' in r))
print('genuine packings (minsep >= -1e-9):', sum(1 for r in rows if r['minsep'] >= -1e-9),
      ' min minsep %.2e' % min(r['minsep'] for r in rows))
for c in cands:
    v = [(r['L'], r[c], r['src']) for r in rows if c in r and r[c] is not None and r[c] == r[c]]
    if not v:
        continue
    L = np.array([a for a, b, s in v]); B = np.array([b for a, b, s in v])
    viol = int((B > L + 1e-9).sum())
    slack = L - B
    print(f'{c:9s} n={len(v):5d} violations(B>L+1e-9)={viol}  max(B-L)={np.max(B - L):+.2e}  '
          f'slack median={np.median(slack):.2e} q90={np.quantile(slack, .9):.2e} max={slack.max():.2e}  '
          f'tight(<1e-7)={int((slack < 1e-7).sum())}  B>=U: {int((B >= U - 1e-9).sum())}/{len(v)}')
# per source
for src in ('basin', 'cat', 'path'):
    sub = [r for r in rows if r['src'].startswith(src)]
    if not sub:
        continue
    line = f'{src:6s} n={len(sub)}:'
    for c in cands:
        v = [(r['L'] - r[c]) for r in sub if c in r and r[c] == r[c]]
        if v:
            line += f'  {c} tight {sum(1 for x in v if x < 1e-7)}/{len(v)}'
    print(line)
# basins below U + 0.01: table
print('--- basins with L < U + 0.01 ---')
for r in sorted([r for r in rows if r['src'] == 'basin' and r['L'] < U + 0.01], key=lambda r: r['L']):
    print('L=%.6f  ' % r['L'] + '  '.join('%s %+.2e' % (c, r[c] - r['L']) for c in cands if c in r))
