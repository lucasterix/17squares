import numpy as np, time, json
from engine import mbh_chain
from polish import polish_robust, descent_filter, key, tilts
U = 4.675530093604550951634
n = 17
for s, mode in ((1, 'axis'), (4, 'uniform')):
    rng = np.random.default_rng(1000 + s)
    t0 = time.time()
    r = mbh_chain(n, rng, mode, 1.3 * np.sqrt(n) + 0.5, 20000, 800)
    t1 = time.time()
    out, nimp, st = descent_filter(r['X'], n, np.random.default_rng(7))
    t2 = time.time()
    tau, sg = tilts(out['X'], n)
    print(mode, 'Lsq %.9f  Lpol %.12f  L-U %.3e maxover %.1e nimp %d  chain %.1fs polish+filter %.1fs' % (r['L'], out['L'], out['L'] - U, out['maxover'], nimp, t1 - t0, t2 - t1))
    print('  tilts', np.round(np.sort(tau), 4))
    print('  key', key(out['X'], n, out['L']))
    np.save('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C/calib/n17_seed%d.npy' % (1000 + s), out['X'])
