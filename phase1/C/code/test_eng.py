import numpy as np, time, sys
from engine import mbh_chain
n = int(sys.argv[1]); rec = float(sys.argv[2]); nch = int(sys.argv[3]); mh = int(sys.argv[4]); mf = int(sys.argv[5])
res = []
t0 = time.time()
for s in range(nch):
    rng = np.random.default_rng(1000 + s)
    mode = ['uniform', 'axis', 'bimodal', 'block'][s % 4]
    t1 = time.time()
    r = mbh_chain(n, rng, mode, 1.3 * np.sqrt(n) + 0.5, mh, mf)
    res.append(r['L'])
    print(s, mode, 'Lstart %.6f  L %.8f  hops %d acc %d  dt %.1fs' % (r['Lstart'], r['L'], r['hops'], r['acc'], time.time() - t1), flush=True)
res = np.array(res)
print('n', n, 'rec', rec, 'hits(1e-4)', np.sum(res < rec + 1e-4), '/', nch, 'best', res.min(), 'time', time.time() - t0)
