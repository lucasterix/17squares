"""FLOAT DISCOVERY ONLY (R2/R5): scan (phi, h, rho, c0) for the DTL count on
T_E1 = {0 x10, 36.62 x1, 39.80 x6} deg, and a universal proxy. Pure Python.
min over c0 is taken over all breakpoints of the piecewise-constant count."""
import math, sys
L0 = 11689 / 2500
T_E1 = [0.0] * 10 + [36.62] + [39.80] * 6
D = math.pi / 180

def fold(t):
    t = t % 90.0; return min(t, 90.0 - t)

def prof_params(L, beta):
    if beta < 1e-12: return (L, L, None, L)          # (E, plateau, slope, L)
    b = beta * D
    return (L * (math.cos(b) + math.sin(b)), L / math.cos(b), 1 / (math.sin(b) * math.cos(b)), L)

def S_of(pp, c):
    E, plat, slope, L = pp
    if c <= 0 or c >= E: return 0.0
    if slope is None: return L
    return min(min(c, E - c) * slope, plat)

def count(pp, h, rho, c0):
    E = pp[0]; tot = 0; k = 0
    while c0 + k * rho < E:
        tot += math.floor(S_of(pp, c0 + k * rho) / h + 1e-12); k += 1
    return tot

def min_count(L, beta, h, rho):
    """exact (float) min over c0 in [0,rho): evaluate between all breakpoints."""
    pp = prof_params(L, beta); E, plat, slope, _ = pp
    bps = {0.0, rho}
    nk = int(E / rho) + 2
    mmax = int(plat / h) + 1
    for k in range(nk):
        for m in range(1, mmax + 1):
            v = m * h
            if slope is None:
                cs = [0.0, L] if abs(v - L) < 1e-12 else []
            else:
                if v > plat + 1e-12: continue
                cs = [v / slope, E - v / slope]
            for c in cs + ([0.0, E] if m == 1 else []):
                c0 = c - k * rho
                if -1e-12 < c0 < rho + 1e-12: bps.add(min(max(c0, 0.0), rho))
    bps = sorted(bps)
    best = 10**9
    for a, b in zip(bps, bps[1:]):
        if b - a > 1e-13:
            best = min(best, count(pp, h, rho, (a + b) / 2))
    return best

def lam(alpha, h):
    a = alpha * D; return math.cos(a) + math.sin(a) - h * math.sin(2 * a)

def admissible(tilts, phi, h):
    al = [fold(t - phi) for t in tilts]
    if h > min(1 / math.cos(a * D) for a in al): return None
    return min(lam(a, h) for a in al)

def scan(tilts, name, phis, hs, fracs=(0.999999, 0.97, 0.93, 0.85, 0.7, 0.5)):
    best = (10**9, None); thr = (0.0, None); done = 0
    for phi in phis:
        beta = fold(phi)
        for h in hs:
            lm = admissible(tilts, phi, h)
            if lm is None or lm <= 0: continue
            cands = [(min_count(L0, beta, h, f * lm), f * lm) for f in fracs]
            c, rho = min(cands)
            if c < best[0]: best = (c, (phi, h, rho))
            lo, hi = 2.0, L0
            if min_count(lo, beta, h, rho) <= 16:
                for _ in range(20):
                    mid = (lo + hi) / 2
                    if min_count(mid, beta, h, rho) <= 16: lo = mid
                    else: hi = mid
                if lo > thr[0]: thr = (lo, (phi, h, rho, c))
            done += 1
    print(f"[{name}] combos evaluated: {done}")
    print(f"[{name}] min count at L0={L0:.4f}: {best[0]} at (phi,h,rho)={best[1]}")
    print(f"[{name}] best threshold Phi~ {thr[0]:.5f} at (phi,h,rho,cntL0)={thr[1]}")

if __name__ == "__main__":
    step = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    hstep = float(sys.argv[2]) if len(sys.argv) > 2 else 0.04
    phis = [i * step for i in range(int(90 / step))]
    hs = [0.30 + i * hstep for i in range(int(1.12 / hstep) + 1)]
    scan(T_E1, "T_E1", phis, hs)
    scan([0.0, 45.0, 22.5, 10.0, 30.0], "UNIV-proxy(tilts 0,10,22.5,30,45)", [0.0, 45.0], hs)
    print("done/total: scan complete (for the eye)")
