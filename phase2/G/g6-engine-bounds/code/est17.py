"""
Knuth estimates at n = 17 (E1, Burns, S007 profiles of S2.1 profiles.json; L = U - 1e-4) for G6 variants.
Live dives with Engine6T (rule failfirst_viol, as adopted for wave 1).  Per repeat: mean of N single-dive values
X = 1 + d1 + d1 d2 + ..., sample relvar = var/mean^2, relvar/N, max single-dive share, dive end types.
Validated regime (S2.1 RESULT 3.3 / 3.6): relvar/N < 0.1 (and, for a Go, max share <= 0.10, relvar/N <= 0.03).
usage: python est17.py <variant> <profile> <N> <R> [seed]      -> results/est17_<variant>_<profile>_N<N>.json
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from engine6 import *            # noqa
import engine6 as E6
from realrun import build

G = os.path.dirname(HERE)
U = 4.675530093604551
LUM = 4.675430093604551


def main(var, pname, N, R, seed=20260926):
    prof_all = json.load(open(os.path.join(G, 'base', 'profiles.json')))
    ang = prof_all[pname]['angles_deg']
    prof = Profile(ang, LUM, pname)
    eng = build(var, prof, dict(branch='failfirst_viol'))
    import zlib
    ss = np.random.SeedSequence([seed, zlib.crc32(var.encode()), zlib.crc32(pname.encode())])
    reps = []
    raw = []
    for r in range(R):
        rng = np.random.default_rng(ss.spawn(1)[0])
        X = np.empty(N)
        depth = np.empty(N, dtype=np.int64)
        ends = {}
        t0 = time.process_time()
        nodes = 0
        for t in range(N):
            ds, pn, cpu, lp, out = eng.dive(rng)
            prod = 1.0
            x = 1.0
            for d in ds[:-1]:
                prod *= d
                x += prod
            X[t] = x
            depth[t] = len(ds) - 1
            nodes += pn
            ends[OUT_NAMES[out]] = ends.get(OUT_NAMES[out], 0) + 1
            if out == OUT_PACKING:
                pk = eng.last_packing.copy()
                from engine import verify_packing
                ov, cont = verify_packing(prof, pk)
                with open(os.path.join(G, 'logs', 'est17_PACKING.log'), 'a') as fh:
                    fh.write('%s %s L=%.15f overlap=%.3e cont=%.3e x=%s\n' % (var, pname, LUM, ov, cont, pk.tolist()))
        cpu = time.process_time() - t0
        m = X.mean()
        rv = X.var(ddof=1) / m ** 2
        rep = dict(r=r, N=N, mean=float(m), relvar=float(rv), relvar_over_N=float(rv / N), max_share=float(X.max() / X.sum()),
                   cpu_s=cpu, ms_per_dive=1e3 * cpu / N, ms_per_node=1e3 * cpu / nodes, nodes_per_dive=nodes / N,
                   mean_depth=float(depth.mean()), max_depth=int(depth.max()), ends=ends,
                   validated=bool(rv / N < 0.1), go_regime=bool(rv / N <= 0.03 and X.max() / X.sum() <= 0.10))
        reps.append(rep)
        raw.append(X)
        print('%s %s r=%d mean=%.3e relvar/N=%.3f maxshare=%.3f cpu=%.0fs ms/node=%.3f depth=%.1f ends=%s' % (
            var, pname, r, m, rv / N, rep['max_share'], cpu, rep['ms_per_node'], rep['mean_depth'], ends), flush=True)
    stats = {}
    for t in eng.tighteners + eng.closers:
        stats[t.name] = dict(cpu_s=t.cpu, calls=t.calls, closed=int(getattr(t, 'closed', 0)))
    means = [x['mean'] for x in reps]
    res = dict(var=var, profile=pname, L=LUM, N=N, R=R, repeats=reps, mean_of_means=float(np.mean(means)),
               min_mean=float(np.min(means)), max_mean=float(np.max(means)),
               all_validated=bool(all(x['validated'] for x in reps)), test_stats=stats,
               markov_nogo_lower=float(np.min(means) / 2.0))
    tag = '%s_%s_N%d' % (var, pname, N)
    json.dump(res, open(os.path.join(G, 'results', 'est17_%s.json' % tag), 'w'), indent=1, default=float)
    np.savez_compressed(os.path.join(G, 'raw', 'est17_%s.npz' % tag), X=np.array(raw))
    return res


if __name__ == '__main__':
    os.makedirs(os.path.join(G, 'raw'), exist_ok=True)
    var, pname, N, R = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 20260926
    main(var, pname, N, R, seed)
