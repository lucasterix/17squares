"""DISCOVERY ONLY (floats; nothing here is a proof).
Maximise the radius r of a disk that is disjoint from the interiors of 16 squares:
14 A squares (tilt <= 1/64, cores Fix in cells of {0..3}^2 minus {(1,1),(2,2)}), T0 typed 0101 and T1 typed 0202
(C14X typing rows B2/B3), everything in [0,V]^2.  Penalty minimisation by coordinate-local numerical gradients,
continuation in r.  Starts: exact 16-square packings (obstruction points) with the disk at the best grid spot."""
import json, math, os, random, sys
V = 11689/2500; s = 3937/4000; d = V - 4*s; gam = V - 4; eps = 1/64
EL = 7937/8000; ER = 147339/40000
CELLS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in ((1, 1), (2, 2))]

def frame(th):
    return math.cos(th), math.sin(th)

def sq_dist(px, py, cx, cy, th):
    c, sn = frame(th); dx, dy = px-cx, py-cy
    u = c*dx + sn*dy; v = -sn*dx + c*dy
    return math.hypot(max(abs(u)-0.5, 0), max(abs(v)-0.5, 0))

def overlap(a, b):
    """SAT penetration depth (>0 if interiors overlap)."""
    (x1, y1, t1), (x2, y2, t2) = a, b
    dx, dy = x2-x1, y2-y1
    best = 1e9
    for th in (t1, t2):
        c, sn = frame(th)
        for nx, ny in ((c, sn), (-sn, c)):
            h1 = 0.5*(abs(nx*math.cos(t1)+ny*math.sin(t1)) + abs(-nx*math.sin(t1)+ny*math.cos(t1)))
            h2 = 0.5*(abs(nx*math.cos(t2)+ny*math.sin(t2)) + abs(-nx*math.sin(t2)+ny*math.cos(t2)))
            dep = h1 + h2 - abs(nx*dx + ny*dy)
            if dep < best: best = dep
            if best <= 0: return 0.0
    return best

def width(th):
    t = abs(th); return math.cos(t) + math.sin(t)

def fat(th):
    w = width(th); return w - gam*(w*w-1)

def cons_pen(i, q):
    """per-square constraint penalty (Fix / tilt class / typing / containment)."""
    x, y, th = q
    pen = 0.0
    w = width(th)
    for z in (x, y):
        pen += max(0, w/2 - z)**2 + max(0, z - (V - w/2))**2
    if i < 14:
        k, l = CELLS[i]
        p, qq = x - s/2, y - s/2
        pen += max(0, k*s - p)**2 + max(0, p - (k*s+d))**2 + max(0, l*s - qq)**2 + max(0, qq - (l*s+d))**2
        pen += max(0, abs(th) - eps)**2
    else:
        pen += max(0, eps - abs(th))**2 + max(0, abs(th) - math.pi/4)**2
        f = fat(th)
        for z in (x, y):
            if i == 14:   # 0101: A in [EL, 2s+d]
                pen += max(0, EL - (z - f/2))**2 + max(0, (z + f/2) - (2*s+d))**2
            else:         # 0202: A in [2s, ER]
                pen += max(0, 2*s - (z - f/2))**2 + max(0, (z + f/2) - ER)**2
    return pen

def energy_terms(i, Q, P, r):
    e = cons_pen(i, Q[i])
    for j in range(16):
        if j != i:
            o = overlap(Q[i], Q[j]); e += o*o
    dd = sq_dist(P[0], P[1], *Q[i]); e += max(0, r - dd)**2
    return e

def total(Q, P, r):
    e = 0.0
    for i in range(16):
        e += cons_pen(i, Q[i])
        for j in range(i+1, 16):
            o = overlap(Q[i], Q[j]); e += o*o
        dd = sq_dist(P[0], P[1], *Q[i]); e += max(0, r - dd)**2
    e += max(0, r - P[0])**2 + max(0, P[0] - (V - r))**2 + max(0, r - P[1])**2 + max(0, P[1] - (V - r))**2
    return e

def descend(Q, P, r, iters=400, lr=0.3):
    h = 1e-7
    for it in range(iters):
        grads = []
        for i in range(16):
            g = []
            for k in range(3):
                old = Q[i][k]
                Q[i][k] = old + h; ep = energy_terms(i, Q, P, r)
                Q[i][k] = old - h; em = energy_terms(i, Q, P, r)
                Q[i][k] = old
                g.append((ep - em)/(2*h))
            grads.append(g)
        gp = []
        for k in range(2):
            old = P[k]
            P[k] = old + h; ep = sum(max(0, r - sq_dist(P[0], P[1], *q))**2 for q in Q) + max(0, r-P[k])**2 + max(0, P[k]-(V-r))**2
            P[k] = old - h; em = sum(max(0, r - sq_dist(P[0], P[1], *q))**2 for q in Q) + max(0, r-P[k])**2 + max(0, P[k]-(V-r))**2
            P[k] = old
            gp.append((ep - em)/(2*h))
        for i in range(16):
            for k in range(3):
                Q[i][k] -= lr*grads[i][k]*(0.02 if k == 2 else 1.0)
        for k in range(2):
            P[k] -= lr*gp[k]
        if it % 50 == 0:
            if total(Q, P, r) < 1e-14: break
    return total(Q, P, r)

def load(path):
    d0 = json.load(open(path))
    Q = []
    src = d0.get("A") or d0["cores"]
    for (k, l) in CELLS:
        v = src["%d%d" % (k, l)]
        Q.append([float(eval(v[0])), float(eval(v[1])), float(eval(v[2])) if len(v) > 2 else 0.0])
        if len(v) > 2:
            mA = Q[-1][2]; Q[-1][2] = 2*math.atan(mA)
    for i in range(2):
        m = d0["signs"][i]*float(eval(d0["m"][i]))
        Q.append([float(eval(d0["T"][i][0])), float(eval(d0["T"][i][1])), 2*math.atan(m)])
    return Q

def best_spot(Q, N=120):
    best = (-1, None)
    for i in range(N+1):
        for j in range(N+1):
            px = 0.5+(V-1)*i/N; py = 0.5+(V-1)*j/N
            c = min(sq_dist(px, py, *q) for q in Q)
            if c > best[0]: best = (c, [px, py])
    return best

def run(Q, P, r0, rng, log):
    r = r0; lo = 0.0; hi = 0.5
    bestQ = None
    for step in range(16):
        e = descend(Q, P, r)
        pass
        ok = e < 1e-12
        if ok:
            lo = r; bestQ = ([q[:] for q in Q], P[:], r)
        else:
            hi = r
        r = (lo + hi)/2 if hi - lo > 1e-4 else lo
        if hi - lo < 2e-4: break
    return bestQ, lo

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    files = sys.argv[2:]
    for f in files:
        Q = load(f)
        c0, P = best_spot(Q)
        bq, r = run(Q, P, c0, rng, None)
        if bq:
            Qb, Pb, rb = bq
            ths = [round(math.degrees(q[2]), 3) for q in Qb[14:]]
            print(f.split('/')[-1], "start clear %.4f -> max r %.4f at p=(%.3f,%.3f) T tilts %s" % (c0, rb, Pb[0], Pb[1], ths), flush=True)
            json.dump({"Q": Qb, "P": Pb, "r": rb}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_maxdisk_%s") % f.split('/')[-1], "w"))
        else:
            print(f, "no feasible", flush=True)

def cross_start(t0, t1, rng, jit=0.02):
    """cross-like layout: columns/rows at 0.5,1.5,3.1756,4.1756 (corridor between 1 and 2), T's in the holes."""
    pos = [0.5, 1.5, 3.1756, 4.1756]
    Q = []
    for (k, l) in CELLS:
        Q.append([pos[k] + rng.uniform(-jit, jit), pos[l] + rng.uniform(-jit, jit), 0.0])
    Q.append([1.55 + rng.uniform(-jit, jit), 1.55 + rng.uniform(-jit, jit), t0])
    Q.append([3.12 + rng.uniform(-jit, jit), 3.12 + rng.uniform(-jit, jit), t1])
    return Q

def corridor_start(px, py, t0, t1, rng, jit=0.01):
    """4x4 layout whose column/row corridor (width gamma) is placed next to p; T's in the holes."""
    j = min(2, max(0, int(round(px - 1 - gam/2))))
    i = min(2, max(0, int(round(py - 1 - gam/2))))
    colx = [0.5 + k + (gam if k > j else 0) for k in range(4)]
    rowy = [0.5 + l + (gam if l > i else 0) for l in range(4)]
    Q = []
    for (k, l) in CELLS:
        Q.append([colx[k] + rng.uniform(-jit, jit), rowy[l] + rng.uniform(-jit, jit), 0.0])
    Q.append([colx[1] + rng.uniform(-jit, jit), rowy[1] + rng.uniform(-jit, jit), t0])
    Q.append([colx[2] + rng.uniform(-jit, jit), rowy[2] + rng.uniform(-jit, jit), t1])
    return Q
