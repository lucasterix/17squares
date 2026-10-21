"""HEURISTIC float discovery only (never evidence).
Optimal s-periodic band weight: value m*(t) = max over phase measures nu on I^2 of
min over square positions c (both tilt signs) of E_nu[N(c,p)], N = number of probe points
p + sZ^2 inside the open square Q_t(c).  (Equivalent to the best weight W on G_per with
exact core integral 1.)  Solved approximately by multiplicative weights."""
import math, sys
V = 11689/2500; s = 3937/4000; d = V - 4*s; h = s - d

def covers(t_deg, cx, cy, px, py):
    """number of lattice points (px + i s, py + j s) strictly inside square of tilt t centred (cx,cy)"""
    t = math.radians(t_deg); c, q = math.cos(t), math.sin(t)
    n = 0
    for i in range(-2, 3):
        for j in range(-2, 3):
            X = px + i*s - cx; Y = py + j*s - cy
            u = c*X + q*Y; v = -q*X + c*Y
            if abs(u) < 0.5 and abs(v) < 0.5: n += 1
    return n

def game(t_deg, npz=16, ncz=40, iters=3000, eta=0.05, seed=0):
    P = [(d + h*(i+0.5)/npz, d + h*(j+0.5)/npz) for i in range(npz) for j in range(npz)]
    C = [(sg, s*i/ncz, s*j/ncz) for sg in (1, -1) for i in range(ncz) for j in range(ncz)]
    nP = len(P)
    rows = []   # sparse: (zeros, twos) index lists, payoff = 1 - nu(zeros) + nu(twos) (+ more for 3)
    for (sg, cx, cy) in C:
        z = []; tw = []
        for k, (px, py) in enumerate(P):
            n = covers(sg*t_deg, cx, cy, px, py)
            if n == 0: z.append(k)
            elif n >= 2: tw.extend([k]*(n-1))
        rows.append((z, tw))
    logw = [0.0]*nP; avg_nu = [0.0]*nP; cnt_c = [0]*len(C); best_lo = 0.0
    for it in range(iters):
        mx = max(logw); w = [math.exp(x - mx) for x in logw]; Z = sum(w); nu = [x/Z for x in w]
        best = (9.0, -1)
        for i, (z, tw) in enumerate(rows):
            v = 1.0 - sum(nu[k] for k in z) + sum(nu[k] for k in tw)
            if v < best[0]: best = (v, i)
        v, ci = best
        best_lo = max(best_lo, v); cnt_c[ci] += 1
        z, tw = rows[ci]
        for k in range(nP): logw[k] += eta
        for k in z: logw[k] -= eta
        for k in tw: logw[k] += eta
        for k in range(nP): avg_nu[k] += nu[k]
    sig = [x/iters for x in cnt_c]
    cov = [0.0]*nP
    for i, (z, tw) in enumerate(rows):
        if sig[i] == 0: continue
        for k in range(nP): cov[k] += sig[i]
        for k in z: cov[k] -= sig[i]
        for k in tw: cov[k] += sig[i]
    up = max(cov)
    nu = [x/iters for x in avg_nu]
    lo = min(1.0 - sum(nu[k] for k in z) + sum(nu[k] for k in tw) for (z, tw) in rows)
    return max(lo, best_lo), up, nu, npz

if __name__ == "__main__":
    t = float(sys.argv[1]) if len(sys.argv) > 1 else 8.28
    lo, up, nu, npz = game(t, npz=int(sys.argv[2]) if len(sys.argv)>2 else 12, ncz=int(sys.argv[3]) if len(sys.argv)>3 else 36, iters=int(sys.argv[4]) if len(sys.argv)>4 else 1500)
    print(f"t={t}: value in [{lo:.4f}, {up:.4f}]  (uniform-weight float mu ~ see flt_area.py)")
    # print nu as a grid
    for i in range(npz):
        print(" ".join(f"{nu[i*npz+j]*npz*npz:4.2f}" for j in range(npz)))
