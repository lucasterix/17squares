"""independent check: B1's own chainlib.py (read-only import) vs our b1-grammar values on the 194 basins."""
import sys, json, time
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma')
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
import chainlib
from chaincov import normalise
d = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/runs/basins.npz')
D = d['data']; cols = list(d['cols'])
from load_data import basins
B = basins()
out = []
t = time.time()
for row in D:
    k = int(row[cols.index('idx')])
    P, L = normalise(B[k]['sq'])
    best = chainlib.chain_value([tuple(map(float, p)) for p in P], L, tol=1e-9, grid_deg=0.25, refine=True)
    out.append((k, L, best[0], row[cols.index('c_b1')], row[cols.index('c_full')], row[cols.index('c_rob')]))
out = np.array(out)
diff = out[:, 3] - out[:, 2]
print('N', len(out), 'time', time.time() - t)
print('ours_b1 - chainlib: min %.3g median %.3g max %.3g' % (diff.min(), np.median(diff), diff.max()))
print('chainlib <= L violations:', int((out[:, 2] > out[:, 1] + 1e-9).sum()))
print('full >= chainlib - 1e-9:', int((out[:, 4] >= out[:, 2] - 1e-9).sum()), '/', len(out))
print('tight chainlib (<1e-6):', int((out[:, 1] - out[:, 2] < 1e-6).sum()), ' ours b1:', int((out[:, 1] - out[:, 3] < 1e-6).sum()))
big = np.argsort(-np.abs(diff))[:5]
for i in big:
    print(' basin %d L %.6f chainlib %.6f ours %.6f diff %.2e' % tuple(list(out[i, :4]) + [diff[i]]))
json.dump(dict(rows=out.tolist(), cols=['idx', 'L', 'chainlib', 'ours_b1', 'ours_full', 'ours_rob']),
          open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/runs/check_b1_chainlib.json', 'w'))
