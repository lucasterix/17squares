import numpy as np, time, sys
from engine import target_chain, START_MODES
n = int(sys.argv[1]); Lt = float(sys.argv[2]); nch = int(sys.argv[3]); mh = int(sys.argv[4]); mf = int(sys.argv[5])
t0 = time.process_time(); nfeas = 0
for s in range(nch):
    rng = np.random.default_rng(777000 + s); mode = START_MODES[s % 4]
    c0 = time.process_time()
    r = target_chain(n, rng, mode, Lt, mh, mf, descend_after=True)
    nfeas += r['feasible']
    print(s, mode, 'fmin %.3e feasible %s L %s hops %d cpu %.1f' % (r['fmin'], r['feasible'], ('%.7f' % r['L']) if r['L'] else '-', r['hops'], time.process_time() - c0), flush=True)
print('feasible', nfeas, '/', nch, 'cpu', time.process_time() - t0)
