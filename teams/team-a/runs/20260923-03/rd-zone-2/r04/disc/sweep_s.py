"""HEURISTIC (run 04): float LP value of the plain zone count as a function of the band period s.
Discovery only, never evidence.  Uses ../../disc/flt_wopt2.py (this worker's own discovery code)."""
import sys, json, math
sys.path.insert(0, '../../disc')
import flt_wopt2 as W2
m = int(sys.argv[1]); T = float(sys.argv[2]); svals = [eval(x) for x in sys.argv[3].split(',')]
for s in svals:
    t = math.radians(T); w = math.cos(t) + math.sin(t)
    smax = 2 * w / (1 + w * w)
    r = W2.optimise(m, s, T, verbose=False)
    print(f"m={m} T={T} s={s:.5f} (Lemma C needs s <= {smax:.5f}): LP {r['lp_value']:.5f} min {r['br_value']:.5f} 8/9={8/9:.5f}", flush=True)
    json.dump(r, open(f"sweep_m{m}_T{T}_s{s:.5f}.json", 'w'))
