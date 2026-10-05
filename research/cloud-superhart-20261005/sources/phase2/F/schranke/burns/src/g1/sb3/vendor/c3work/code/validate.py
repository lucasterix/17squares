import sys, numpy as np, time
from run_opt import Opt
L=float(sys.argv[1]); sp=float(sys.argv[2])
o=Opt(L,sp,0.0)
rng=np.random.default_rng(0)
init=[]
for _ in range(1500):
    th=rng.uniform(0,np.pi/4); r=(np.cos(th)+np.sin(th))/2
    init.append((rng.uniform(r,L-r),rng.uniform(r,L-r),th))
o.add_placements(init)
for nth,h in [(46,0.01),(181,0.005)]:
    th=np.linspace(0,np.pi/4,nth)
    v=o.placement_loop(th,h=h,verbose=False)
    print('nth',nth,'h',h,'M*',v,'rows',len(o.P),flush=True)
