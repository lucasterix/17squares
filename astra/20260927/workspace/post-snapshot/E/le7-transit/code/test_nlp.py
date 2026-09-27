import sys, time, numpy as np
sys.path.insert(0, 'code')
from nlp import *
E = np.load('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/data/e1_float.npy')
print('e1 shape', E.shape)
XE = np.concatenate([E[:, 0], E[:, 1], E[:, 2]])
XE, LE = normalize(XE); print('E1 L-U', LE - U, 'mingap', min_gap(XE))
d = np.load('data/transit663.npz')
for r in (0, 5):
    Xr = d['X'][r]; X0 = np.concatenate([Xr[:, 0], Xr[:, 1], Xr[:, 2]])
    X0, L0 = normalize(X0)
    print('rec', r, 'L-U', L0 - U, 'stored', d['L'][r] - U, 'mingap', min_gap(X0))
    t0 = time.process_time(); o = polish_free_robust(X0); print(' free polish L-U %.6f maxover %.1e nit %d cpu %.2f' % (o['L'] - U, o['maxover'], o['nit'], time.process_time() - t0))
    th = X0[2 * n:]
    for w in (0.0, 0.003, np.radians(0.5), np.radians(1.0)):
        t0 = time.process_time(); o = polish_free_robust(X0, th - w, th + w)
        print(' box w=%.4f free L-U %.6f maxover %.1e cpu %.2f' % (w, o['L'] - U, o['maxover'], time.process_time() - t0))
        typ = single_type(X0)
        t0 = time.process_time(); o2 = polish_typed(X0, typ, th - w, th + w)
        print('        typed L-U %.6f viol %.1e genuine_over %.1e ntyp %d cpu %.2f' % (o2['L'] - U, o2['maxviol'], o2['genuine_maxover'], len(typ), time.process_time() - t0))
