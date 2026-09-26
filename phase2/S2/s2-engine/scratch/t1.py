import sys, time, math
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
from engine import *
s5=2+1/math.sqrt(2)
for L in [s5-1e-2, s5-1e-3, s5+1e-3, s5+1e-2]:
    pr=Profile([0,0,0,0,45],L,'n5')
    E=Engine(pr)
    t=time.time()
    r=E.dfs(stop_on_packing=True)
    print('L=%.6f'%L, 'nodes',r['nodes'],'counts',dict(zip(OUT_NAMES,r['counts'])),'complete',r['complete'],'maxdepth',r['maxdepth'],'lp',r['lp'],'t',round(time.time()-t,3))
    if r['packing'] is not None:
        print('  packing verify', verify_packing(pr, r['packing']))
for L in [3-1e-2, 3+1e-2]:
  for n in [6]:
    pr=Profile([0]*n,L,'axis%d'%n); E=Engine(pr)
    t=time.time(); r=E.dfs(stop_on_packing=True)
    print(n,'L=%.4f'%L,'nodes',r['nodes'],dict(zip(OUT_NAMES,r['counts'])),'complete',r['complete'],'lp',r['lp'],'t',round(time.time()-t,3))
    if r['packing'] is not None: print('  verify', verify_packing(pr,r['packing']))
