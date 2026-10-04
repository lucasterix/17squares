"""FLOAT DISCOVERY ONLY. Fine scans: (1) common tilt b near the reach boundary,
(2) E1 signed tilt set around the best grid point, (3) universal at beta=0 and near."""
import math
from multiprocessing import Pool
import scan_float as sf
from scan_pool import thr

def common_job(b):
    best = (0.0, None)
    for dphi in [x * 0.1 for x in range(-30, 31)]:
        phi = b + dphi
        for h in [0.90 + 0.005 * i for i in range(0, 21)] + [1.0]:
            r = sf.adm([b], phi, h)
            if r is None or r <= 0: continue
            for f in (1 - 1e-9, 0.999, 0.99):
                t = thr(sf.fold(phi), h, f * r, lo=4.0, hi=5.2, it=20)
                if t > best[0]: best = (t, (phi, h, f * r))
    return (b, best)

def e1_job(phi):
    T = [0.0, 36.623786, 50.195041]; best = (0.0, None)
    for h in [0.90 + 0.005 * i for i in range(0, 30)]:
        r = sf.adm(T, phi, h)
        if r is None or r <= 0: continue
        for f in (1 - 1e-9, 0.995, 0.98, 0.96, 0.93, 0.9):
            t = thr(sf.fold(phi), h, f * r, lo=3.0, hi=4.0, it=20)
            if t > best[0]: best = (t, (phi, h, f * r))
    return best

def univ_job(beta):
    best = (0.0, None)
    for h in [0.60 + 0.0025 * i for i in range(0, 81)]:
        r = min(1.0, math.sqrt(2) - h)
        for f in (1 - 1e-9, 0.99, 0.97):
            t = thr(beta, h, f * r, lo=3.0, hi=4.0, it=20)
            if t > best[0]: best = (t, (beta, h, f * r))
    return best

if __name__ == "__main__":
    with Pool(14) as P:
        for b, best in P.map(common_job, [7.0, 7.45, 7.6, 7.7, 7.8, 7.85, 7.9, 8.0, 8.5, 9.0]):
            print("common", b, best, flush=True)
        res = P.map(e1_job, [23.0 + 0.1 * i for i in range(31)])
        print("E1 fine", max(res), flush=True)
        res = P.map(univ_job, [0.25 * i for i in range(0, 41)])
        print("UNIV fine", max(res))
        for r in sorted(res)[-4:]: print("  ", r)
