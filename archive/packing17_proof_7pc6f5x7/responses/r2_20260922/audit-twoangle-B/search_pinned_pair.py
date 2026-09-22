"""DISCOVERY ONLY (floats): minimise max(w1,w2) over pairs of unit squares satisfying the pinned
two-square relaxation with constant missing cell (k,r): container [0,L]^2, disjoint interiors, and
int Q avoids the 24 open rectangles C_i x B_j (i!=k) and B_i x C_j (j!=r).  Not a proof of anything."""
import math, random, sys, json, time
L = 11689/2500; s = 3937/4000; d = L - 4*s; g = L - 4; D = s + d
C = [(i*s + d, (i+1)*s) for i in range(4)]
B = [(j + g, j + 1) for j in range(4)]

def hw(c, sn, n):  # half width of unit square with frame (c,sn) along unit n
    return (abs(n[0]*c + n[1]*sn) + abs(-n[0]*sn + n[1]*c))/2

def sq_rect_overlap(x, y, c, sn, x0, x1, y0, y1):
    """min over 4 axes of penetration depth between int square and open rect (>0 => they meet)."""
    rcx, rcy = (x0+x1)/2, (y0+y1)/2; rhx, rhy = (x1-x0)/2, (y1-y0)/2
    dx, dy = rcx - x, rcy - y
    m = None
    for n in ((1,0), (0,1), (c, sn), (-sn, c)):
        pen = hw(c, sn, n) + abs(n[0])*rhx + abs(n[1])*rhy - abs(n[0]*dx + n[1]*dy)
        m = pen if m is None else min(m, pen)
    return m

def sq_sq_overlap(x1, y1, c1, s1, x2, y2, c2, s2):
    dx, dy = x2-x1, y2-y1
    m = None
    for n in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
        pen = hw(c1, s1, n) + hw(c2, s2, n) - abs(n[0]*dx + n[1]*dy)
        m = pen if m is None else min(m, pen)
    return m

def penalty(v, k, r):
    x1, y1, t1, x2, y2, t2 = v
    P = 0.0
    for (x, y, t) in ((x1, y1, t1), (x2, y2, t2)):
        c, sn = math.cos(t), math.sin(t); w = abs(c) + abs(sn)
        for q in (x - w/2, y - w/2, L - x - w/2, L - y - w/2):
            if q < 0: P += q*q
        for i in range(4):
            for j in range(4):
                if i != k:
                    pen = sq_rect_overlap(x, y, c, sn, C[i][0], C[i][1], B[j][0], B[j][1])
                    if pen > 0: P += pen*pen
                if j != r:
                    pen = sq_rect_overlap(x, y, c, sn, B[i][0], B[i][1], C[j][0], C[j][1])
                    if pen > 0: P += pen*pen
    pen = sq_sq_overlap(x1, y1, math.cos(t1), math.sin(t1), x2, y2, math.cos(t2), math.sin(t2))
    if pen > 0: P += pen*pen
    return P

def wmax(v):
    return max(abs(math.cos(v[2])) + abs(math.sin(v[2])), abs(math.cos(v[5])) + abs(math.sin(v[5])))

def local_search(v, k, r, mu, iters, step):
    cur = wmax(v) + mu*penalty(v, k, r)
    for it in range(iters):
        i = random.randrange(6)
        nv = list(v)
        sc = step*(0.3 if i in (2, 5) else 1.0)
        nv[i] += random.gauss(0, sc)
        if i in (2, 5): nv[i] = max(-math.pi/4, min(math.pi/4, nv[i]))
        val = wmax(nv) + mu*penalty(nv, k, r)
        if val <= cur:
            v, cur = nv, val
        if it % 400 == 399: step *= 0.7
    return v, cur

def run(k, r, restarts, seed):
    random.seed(seed)
    best = None
    t0 = time.time()
    for rs in range(restarts):
        # start: centres anywhere in the window box, random tilts up to 45 deg
        win = (k*s, (k+1)*s + d); wr = (r*s, (r+1)*s + d)
        v = [random.uniform(win[0], win[1]), random.uniform(wr[0], wr[1]), random.uniform(-math.pi/4, math.pi/4),
             random.uniform(win[0], win[1]), random.uniform(wr[0], wr[1]), random.uniform(-math.pi/4, math.pi/4)]
        for mu in (10.0, 100.0, 1000.0, 1e4, 1e5):
            v, cur = local_search(v, k, r, mu, 1500, 0.15)
        P = penalty(v, k, r)
        if P < 1e-12:
            if best is None or wmax(v) < best[0]:
                best = (wmax(v), list(v), P)
    return best, time.time() - t0

if __name__ == "__main__":
    restarts = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    out = {}
    for (k, r) in [(1, 1), (0, 0), (1, 0), (0, 1)]:
        best, dt = run(k, r, restarts, 1000 + 10*k + r)
        if best is None:
            print("cell", (k, r), ": no feasible pair found in", restarts, "restarts (%.0fs)" % dt, flush=True)
            out[str((k, r))] = None
        else:
            wm, v, P = best
            tilt = [math.degrees(abs(v[2])), math.degrees(abs(v[5]))]
            print("cell", (k, r), ": best max w = %.6f (tilts %.3f, %.3f deg) penalty %.1e  centres (%.4f,%.4f) (%.4f,%.4f)  (%.0fs)" %
                  (wm, tilt[0], tilt[1], P, v[0], v[1], v[3], v[4], dt), flush=True)
            out[str((k, r))] = dict(max_w=wm, tilts_deg=tilt, v=v, penalty=P)
    json.dump(out, open("search_pinned_pair.json", "w"), indent=1)
    print("done %d/%d cells; restarts per cell %d" % (4, 4, restarts))
