import sys, time, json, math, numpy as np
sys.path.insert(0, 'code')
from lpbox import *
from nlp import normalize, min_gap
E = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/data/e1_float.npy')
XE, LE = normalize(np.concatenate([E[:, 0], E[:, 1], E[:, 2]]))
WE = Word([a[:3] for a in full_type(XE)])
t0 = time.process_time(); v = WE.value(XE[2*n:]); print('E1 full-type LP - U = %.3e  (cpu %.3f s)' % (v - U, time.process_time() - t0))
d = np.load('data/transit663.npz')
rng = np.random.default_rng(0)
for k in (0, 433):
    Xr = d['X'][k]; X0, L0 = normalize(np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]]))
    th = X0[2*n:]
    Wf = Word([a[:3] for a in full_type(X0)])
    print('rec', k, 'L0-U %.5f  full-type LP at own angles - U %.5f' % (L0 - U, Wf.value(th) - U))
    for w in (0.003, math.radians(0.5), math.radians(1.0), math.radians(2.0)):
        t0 = time.process_time(); b, x, ne = adv_min(Wf, th, w, rng)
        vv, z = Wf.value(th + x, want_x=True)
        Xg = np.concatenate([z[:n], z[n:2*n], th + x])
        print('   w=%.4f adv box min - U = %.5f  (evals %d, cpu %.1f s), genuine min gap at argmin %.1e' % (w, b - U, ne, time.process_time() - t0, min_gap(Xg)))
