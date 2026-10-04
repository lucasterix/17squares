"""FLOAT DISCOVERY ONLY (parallel driver for scan_float.py). Not a certificate.
Usage: python -B scan_pool.py e1|samesign|common|univ"""
import sys, math
from multiprocessing import Pool
import scan_float as sf

def thr(beta, h, rho, lo=3.0, hi=5.2, it=17):
    if sf.min_over_c0(lo, beta, h, rho) > 16:
        return 0.0
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if sf.min_over_c0(mid, beta, h, rho) <= 16: lo = mid
        else: hi = mid
    return lo

FR = (1 - 1e-9, 0.95, 0.85)

def job(args):
    tilts, phi, hs = args
    beta = sf.fold(phi); best = (0.0, None)
    for h in hs:
        r = sf.adm(tilts, phi, h)
        if r is None or r <= 0: continue
        for f in FR:
            t = thr(beta, h, f * r)
            if t > best[0]: best = (t, (phi, h, f * r))
    return best

def job_univ(args):
    beta, hs = args; best = (0.0, None)
    for h in hs:
        r = min(1.0, math.sqrt(2) - h)
        for f in FR:
            t = thr(beta, h, f * r, lo=2.5, hi=4.5)
            if t > best[0]: best = (t, (beta, h, f * r))
    return best

if __name__ == "__main__":
    mode = sys.argv[1]
    hs = [0.30 + 0.02 * i for i in range(0, 57)]
    with Pool(14) as P:
        if mode == "univ":
            res = P.map(job_univ, [(0.5 * i, [0.02 * j for j in range(5, 51)]) for i in range(91)])
            print("UNIV", max(res)); 
            for r in sorted(res)[-5:]: print("  ", r)
        elif mode in ("e1", "samesign"):
            T = [0.0, 36.623786, 50.195041] if mode == "e1" else [0.0, 36.62, 39.80]
            res = P.map(job, [(T, 0.5 * i, hs) for i in range(180)])
            print(mode, max(res))
            for r in sorted(res)[-5:]: print("  ", r)
        elif mode == "common":
            for b in [0, 5, 7.45, 10, 12.5, 15, 17.5, 20, 21, 22.5, 25, 30, 35, 40, 45]:
                res = P.map(job, [([float(b)], 0.5 * i, hs + [1.0]) for i in range(180)])
                print("common", b, max(res), flush=True)
