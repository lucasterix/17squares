"""
S2.1 (4): per-node timing at n=11 (Trump) and n=17 (E1 and the other wave-1 profiles).
Only per-node cost, LP solves per node and dive lengths are recorded -- NO tree-size estimate
(the Knuth product is deliberately not formed).
usage: python timing.py [ndives]  -> results/timing.json
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, Engine, OUT_NAMES

U = 4.675530093604550951634
S11 = 3.877083590022815


def main():
    nd = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    branch = sys.argv[2] if len(sys.argv) > 2 else 'failfirst'
    outname = 'timing.json' if branch == 'failfirst' else 'timing_%s.json' % branch
    prof = json.load(open(os.path.join(HERE, 'profiles.json')))
    runs = [('Trump11', S11 - 0.002, 'fbbt'), ('Trump11', S11 - 1e-4, 'fbbt'),
            ('E1', U - 0.002, 'fbbt'), ('E1', U - 1e-4, 'fbbt'),
            ('Burns', U - 0.002, 'fbbt'), ('Burns', U - 1e-4, 'fbbt'),
            ('cross', U - 0.002, 'fbbt'), ('cross', U - 1e-4, 'fbbt'),
            ('S007', U - 0.002, 'fbbt'), ('S007', U - 1e-4, 'fbbt'),
            ('T4', U - 0.002, 'fbbt'), ('T4', U - 1e-4, 'fbbt'),
            ('Trump11', S11 - 0.002, 'lp'), ('E1', U - 0.002, 'lp')]
    out = []
    for name, L, box in runs:
        ang = prof[name]['angles_deg']
        pr = Profile(ang, L, name)
        E = Engine(pr, box=box, branch=branch)
        rng = np.random.default_rng(20260926)
        E.dive(rng)  # warm-up (numba load)
        E.stats['lp'] = 0; E.stats['nodes'] = 0
        k = nd if box == 'fbbt' else max(20, nd // 10)
        t0 = time.process_time(); w0 = time.perf_counter()
        lens = []; ends = {}
        for t in range(k):
            ds, pn, cpu, lp, o = E.dive(rng)
            lens.append(pn)
            ends[OUT_NAMES[o]] = ends.get(OUT_NAMES[o], 0) + 1
        cpu = time.process_time() - t0
        wall = time.perf_counter() - w0
        nodes = int(np.sum(lens))
        rec = dict(profile=name, n=pr.n, L=L, box=box, branch=branch, dives=k, nodes=nodes,
                   ms_per_node_cpu=1e3 * cpu / nodes, ms_per_node_wall=1e3 * wall / nodes,
                   lp_per_node=E.stats['lp'] / nodes, dive_len_mean=float(np.mean(lens)),
                   dive_len_q=[float(np.quantile(lens, q)) for q in (0.1, 0.5, 0.9)], dive_len_max=int(max(lens)),
                   ms_per_dive_cpu=1e3 * cpu / k, dive_end_types=ends)
        print(json.dumps(rec), flush=True)
        out.append(rec)
    json.dump(out, open(os.path.join(HERE, 'results', outname), 'w'), indent=1)


if __name__ == '__main__':
    main()
