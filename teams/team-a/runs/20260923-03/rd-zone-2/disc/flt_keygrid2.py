import sys
import flt_cover_sa as M
if __name__ == '__main__':
    T = float(sys.argv[1]); n = int(sys.argv[2]); steps = int(sys.argv[3]); seeds = int(sys.argv[4])
    best = None
    for sd in range(seeds):
        b = M.run(9, T, N=n, steps=steps, seed=100 + sd)
        if best is None or b[0] < best[0]: best = b
        if b[0] < 1: break
    print(f"T={T} keygrid {n}x{n}: best bad {best[0]:.3f}", [(round(u,4),round(v,4),round(t,3)) for u,v,t in best[1]] if best[0] < 1 else '', flush=True)
