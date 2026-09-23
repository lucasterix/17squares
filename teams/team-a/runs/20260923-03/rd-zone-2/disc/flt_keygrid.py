"""HEURISTIC: SA feasibility of f>=1 only on an n x n key grid (incl. boundary) with 9 pinwheels."""
import sys
import flt_cover_sa as M
from flt_cover_sa import *
def run_key(k, T, n, steps, seed):
    old = M.run.__defaults__
    return M.run(k, T, N=n, steps=steps, seed=seed)
if __name__ == '__main__':
    T = float(sys.argv[1]); ns = [int(v) for v in sys.argv[2].split(',')]; steps = int(sys.argv[3])
    for n in ns:
        for sd in range(3):
            b = M.run(9, T, N=n, steps=steps, seed=sd)
            print(f"T={T} keygrid {n}x{n} seed {sd}: bad {b[0]:.3f}", flush=True)
            if b[0] < 1: break
