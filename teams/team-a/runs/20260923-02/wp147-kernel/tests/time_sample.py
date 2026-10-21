"""Discovery-only timing of a sample of top tasks (floats only for timing)."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wp_indep as W
cert = sys.argv[1]; step = int(sys.argv[2]); off = int(sys.argv[3]) if len(sys.argv) > 3 else 0
K, Lint, W0, pts, sha = W.load(cert)
W.setup(K, Lint, W0, pts, {})
N = W.n_top_tasks({})
tot_t = 0; tot_n = 0; cnt = 0
for idx in range(off, N, step):
    t = time.time(); r = W.run_task(idx); dt = time.time() - t
    tot_t += dt; tot_n += r["nodes"]; cnt += 1
    print(idx, r["status"], r["nodes"], r["max_depth"], r["min_slack"], "%.2fs" % dt, flush=True)
print("sample", cnt, "tasks, nodes", tot_n, "time %.1fs" % tot_t, "est total %.0fs" % (tot_t * N / cnt))
