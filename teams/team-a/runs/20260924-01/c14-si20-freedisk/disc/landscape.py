"""DISCOVERY ONLY: for the disk centre p fixed on a grid of the fundamental domain
F = {x <= y, x + y <= V} of [1.36, 3.32]^2, maximise the free radius over configurations (local optimiser from
several starts, T tilts constrained to a band). Prints the best radius found per p."""
import math, random, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M

def fixed_p_run(Q, P, r0):
    lo, hi, r = 0.0, 0.5, r0
    best = None
    for step in range(12):
        e = M.descend_fixedp(Q, P, r)
        if e < 1e-12:
            lo = r; best = [q[:] for q in Q]
        else:
            hi = r
        r = (lo + hi)/2
        if hi - lo < 1e-3: break
    return lo, best

def descend_fixedp(Q, P, r, iters=400, lr=0.3):
    h = 1e-7
    for it in range(iters):
        grads = []
        for i in range(16):
            g = []
            for k in range(3):
                old = Q[i][k]
                Q[i][k] = old + h; ep = M.energy_terms(i, Q, P, r)
                Q[i][k] = old - h; em = M.energy_terms(i, Q, P, r)
                Q[i][k] = old
                g.append((ep - em)/(2*h))
            grads.append(g)
        for i in range(16):
            for k in range(3):
                Q[i][k] -= lr*grads[i][k]*(0.02 if k == 2 else 1.0)
        if it % 50 == 0 and M.total(Q, P, r) < 1e-14: break
    return M.total(Q, P, r)
M.descend_fixedp = descend_fixedp

if __name__ == "__main__":
    rng = random.Random(7)
    step = float(sys.argv[1]); tspec = [tuple(float(x) for x in a.split(',')) for a in sys.argv[2:]]
    V = M.V
    xs = []
    x = 1.36
    while x <= V/2 + 1e-9:
        y = x
        while x + y <= V + 1e-9:
            xs.append((round(x, 3), round(y, 3))); y += step
        x += step
    out = {}
    for (px, py) in xs:
        best = 0
        for (a, b) in tspec:
            Q = M.corridor_start(px, py, math.radians(a), math.radians(b), rng)
            M.descend(Q, [px, py], 0.0, iters=600)
            r, _ = fixed_p_run(Q, [px, py], 0.2)
            best = max(best, r)
        out["%.3f,%.3f" % (px, py)] = best
        print("p=(%.3f,%.3f) best r %.3f" % (px, py, best), flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "landscape_%s.json" % sys.argv[1]), "w"))
