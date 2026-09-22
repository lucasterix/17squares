"""FLOAT DISCOVERY ONLY: Phi(T_spread), T_spread = {k*90/17 deg}, k = 0..16."""
from multiprocessing import Pool
import scan_pool as sp
T = [k * 90.0 / 17 for k in range(17)]
if __name__ == "__main__":
    hs = [0.30 + 0.02 * i for i in range(0, 36)]
    with Pool(14) as P:
        res = P.map(sp.job, [(T, 0.25 * i, hs) for i in range(0, 22)])
    print("T_spread Phi (float) ~", max(res))
