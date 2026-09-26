import sys, time; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np
from chaincov import *
U = 4.675530093604550951634
d = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/data/paths.npz')
X = d['X']; Lsq = d['Lsq']
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
idx = rng.choice(len(X), N, replace=False)
t = time.time()
res = []
for k in idx:
    P, L = normalise(X[k])
    r = chain_value(P, L)
    pr, q0, q1, typ, a1, a2, kb, ib = r['_state']
    viol = (q0 + L * q1 - pr['a']).max()
    r0 = chain_value(P, L, crit=False, bend=False)
    res.append((L, Lsq[k], r['c'], r0['c'], r['ok'], r['K'], r['nsweep'], viol))
res = np.array(res)
print('time/config', (time.time() - t) / len(idx))
s = res[:, 0] - res[:, 2]; s0 = res[:, 0] - res[:, 3]
print('slack full: min %.3g median %.3g q90 %.3g max %.3g' % (s.min(), np.median(s), np.quantile(s, .9), s.max()))
print('slack grid-only L0: min %.3g median %.3g q90 %.3g max %.3g' % (s0.min(), np.median(s0), np.quantile(s0, .9), s0.max()))
print('ok all', res[:, 4].all(), 'K range', res[:, 5].min(), res[:, 5].max(), 'nsweep max', res[:, 6].max(), 'max potential violation', res[:, 7].max())
