import sys; sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/code')
import numpy as np, math
from chaincov import *
d = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/data/paths.npz')
P, L = normalise(d['X'][103442])
for ms in range(1, 11):
    r = chain_value(P, L, maxsweep=ms)
    pr, q0, q1, typ, a1, a2, kb, ib = r['_state']
    v = q0 + L * q1
    viol = v - pr['a']
    kk, ii = np.unravel_index(np.argmax(viol), viol.shape)
    t = typ[kk, ii]
    par = ''
    if t == 1:
        par = 'prop from %d viol %.3g' % (a1[kk, ii], viol[kk, a1[kk, ii]])
    elif t in (2, 3):
        par = 'from dirs %.6f %.6f viol %.3g %.3g' % (math.degrees(pr['th'][a1[kk, ii]]), math.degrees(pr['th'][a2[kk, ii]]), viol[a1[kk, ii], ii], viol[a2[kk, ii], ii])
    print(ms, 'maxviol %.3g' % viol.max(), 'at k=%d (%.6f deg) i=%d typ %d' % (kk, math.degrees(pr['th'][kk]), ii, t), par)
# neighbourhood of directions near 90 for square 4
th = pr['th']
sel = np.where(np.abs(np.degrees(th) - 90) < 0.01)[0]
print('dirs near 90:', [(int(k), '%.9f' % math.degrees(th[k])) for k in sel])
