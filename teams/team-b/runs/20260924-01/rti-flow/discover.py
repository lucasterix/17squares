"""discover.py -- FLOAT DISCOVERY ONLY (no certificate): strip/cell flow over a grid of phases.

python discover.py FAMILY TAU_FRACTION_OF_TAU0 B GRID
e.g.  python discover.py H4 1 1 40     (b = 1, tau = tau0, 40 x 40 phases)
"""
import sys
import os
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from families import config  # noqa: E402
from flowgeo import Region, flow_bound  # noqa: E402


def run(name, frac, b, grid):
    _, _, tau0 = config(name, 'jet')
    tau = float(tau0) * frac
    L, obs, _ = config(name, 'float', tau)
    rv = Region(obs, L, b)
    rh = Region([o.transposed() for o in obs], L, b)
    hist = {}
    worst = None
    for i in range(grid):
        for j in range(grid):
            a, bb = b * i / grid, b * j / grid
            val, det = flow_bound(rv, rh, a, bb, detail=True)
            hist[val] = hist.get(val, 0) + 1
            if worst is None or val < worst[0]:
                worst = (val, a, bb, det['cap_v'], det['cap_h'], len(det['edges']))
    return tau, hist, worst


if __name__ == '__main__':
    name = sys.argv[1]
    frac = float(Fr(sys.argv[2]))
    b = float(Fr(sys.argv[3]))
    grid = int(sys.argv[4])
    t0 = time.time()
    tau, hist, worst = run(name, frac, b, grid)
    print(f'[discovery/float] {name} tau={tau:.3g} b={b} grid={grid}: flow histogram {sorted(hist.items())}')
    print(f'  min flow {worst[0]} at alpha={worst[1]:.4f} beta={worst[2]:.4f} cap_v={worst[3]} cap_h={worst[4]} edges={worst[5]}')
    print(f'  {time.time() - t0:.1f} s')
