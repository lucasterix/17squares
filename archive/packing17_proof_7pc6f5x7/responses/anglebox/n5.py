import numpy as np, time, itertools, sys
from core import *
rng = np.random.default_rng(11)
S5 = 2 + 1/np.sqrt(2)

t0=time.time()
for th,lab,exp in [([0.,0.,0.],"n=3 axis",2.0), ([0.]*4,"n=4 axis",2.0),
                   ([0.]*5,"n=5 axis",3.0), ([0.,0.,0.,0.,np.pi/4],"n=5 candidate",S5)]:
    v,z,sg = solve_MILP(th, Lmax=6.0, time_limit=600)
    print(f"{lab:16s} v={v:.12f}   expected {exp:.12f}   diff {v-exp:+.2e}   [{time.time()-t0:.1f}s]")
    t0=time.time()
sys.stdout.flush()

# global search over the 5-torus (angles mod pi/2, sorted by relabelling symmetry)
best = (1e9, None)
t0=time.time(); ntry=0
while time.time()-t0 < 420:
    th = np.sort(rng.uniform(0,np.pi/2,5))
    try:
        v,_,_ = solve_MILP(list(th), Lmax=6.0, time_limit=60)
    except AssertionError:
        continue
    ntry += 1
    if v < best[0]: best = (v, th.copy()); print(f"  new best {v:.10f} at {np.round(th,5)}")
print(f"random multistart: {ntry} MILPs, best = {best[0]:.12f}  (true s_5 = {S5:.12f})")
np.save("n5_best.npy", best[1])
