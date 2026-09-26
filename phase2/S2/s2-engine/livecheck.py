"""end-to-end check of the wave-1 instrument: LIVE engine dives (Engine.dive, the code path wave 1 uses)
with N = 10000 dives per estimate, R repeats, on trees whose exact size is known (stored complete DFS).
Only ratios estimate/exact are reported; all trees have n <= 10."""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, Engine, OUT_NAMES
from estimator import batch_seeds

N = 10000
R = int(sys.argv[1]) if len(sys.argv) > 1 else 3
cases = sys.argv[2:] or ['n10_8x0_2x45_e2_v', 'n8_4x0_4x45fix_e2_v', 'n7_4x0_3x30_e3_v', 'n6_3x0_3x45_e3']
out = []
for name in cases:
    r = json.load(open(os.path.join(HERE, 'results', name + '.json')))
    assert r['complete'] and not r['packing_found']
    eng = dict(branch='failfirst_viol') if name.endswith('_v') else {}
    E = Engine(Profile(r['angles'], r['L'], name), **eng)
    T = r['nodes']
    reps = []
    for rr, sd in enumerate(batch_seeds(4711 + T, R)):
        rng = np.random.default_rng(sd)
        t0 = time.process_time()
        xs = np.empty(N); lens = np.empty(N)
        for t in range(N):
            ds, pn, cpu, lp, o = E.dive(rng)
            x = 1.0; prod = 1.0
            for d in ds[:-1]:
                prod *= d; x += prod
            xs[t] = x; lens[t] = pn
        cpu = time.process_time() - t0
        m = xs.mean()
        reps.append(dict(ratio=float(m / T), sample_relvar=float(xs.var(ddof=1) / m / m), cpu_s=cpu,
                         ms_per_dive=1e3 * cpu / N, mean_path=float(lens.mean())))
        print('%-24s rep %d  ratio %.3f  sample relvar %.1f  cpu %.1f s  ms/dive %.2f' % (name, rr, m / T, reps[-1]['sample_relvar'], cpu, 1e3 * cpu / N), flush=True)
    out.append(dict(case=name, exact=T, N=N, R=R, reps=reps))
json.dump(out, open(os.path.join(HERE, 'results', 'livecheck.json'), 'w'), indent=1)
