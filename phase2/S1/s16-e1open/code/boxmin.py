"""FLOAT: heuristic min of the exact word LP over the deviation box |dev_k| <= w (values in {-w,-w/2,0,w/2,w}),
greedy coordinate descent, with worst-branch coordinate descent at each evaluation."""
import math, sys, time
import word, e1data
from boxprobe import val, worst_branch, DEV, U, T0, P0
def boxmin(dth, dp, w_deg, devs=DEV, passes=3):
    base = e1data.base_params(); base['th'] = T0 + math.radians(dth); base['p7'] = P0 + math.radians(dp)
    w = math.radians(w_deg)
    p = dict(base); cur, _ = worst_branch(p)
    for _ in range(passes):
        changed = False
        for k in devs:
            best = (cur, p[k])
            for f in (-1, -0.5, 0, 0.5, 1):
                q = dict(p); q[k] = f*w
                v, _ = worst_branch(q)
                if v < best[0] - 1e-12: best = (v, f*w)
            if best[1] != p[k]:
                p[k] = best[1]; cur = best[0]; changed = True
        if not changed: break
    return val(base, {}) - U, cur - U, {k: round(math.degrees(p[k]), 4) for k in devs if p[k] != 0}
if __name__ == '__main__':
    dth, dp = float(sys.argv[1]), float(sys.argv[2])
    t0 = time.process_time()
    for w in [float(x) for x in sys.argv[3].split(',')]:
        m0, mw, pt = boxmin(dth, dp, w)
        print('dth %+.2f dp %+.2f  w %.3f: margin0 %.6f  box-min(heur) %+.6f  at %s' % (dth, dp, w, m0, mw, pt), flush=True)
    print('cpu %.1f' % (time.process_time() - t0))
