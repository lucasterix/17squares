import numpy as np, time, sys
from engine import compress_chain, START_MODES
n = int(sys.argv[1]); rec = float(sys.argv[2]); nch = int(sys.argv[3]); base = int(sys.argv[4])
t0 = time.process_time(); hits = 0
for s in range(nch):
    rng = np.random.default_rng(base + s); mode = START_MODES[(base + s) % 4]
    c0 = time.process_time()
    r = compress_chain(n, rng, mode, 1.3 * np.sqrt(n) + 0.5, 40000, 800)
    hits += r['L'] < rec + 2e-5
    print(s, mode, 'Lstart %.5f Lcomp %.6f L %.7f stages %d hops %d acc %d cpu %.1f' % (r['Lstart'], r['Lcomp'], r['L'], r['stages'], r['hops'], r['acc'], time.process_time() - c0), flush=True)
print('n', n, 'hits(2e-5)', hits, '/', nch, 'cpu', time.process_time() - t0)
