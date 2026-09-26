import sys, time, math
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
from engine import *
def run(angles, L, name, maxn=200000, tl=120):
    pr=Profile(angles,L,name); E=Engine(pr)
    t=time.process_time(); r=E.dfs(stop_on_packing=True, max_nodes=maxn, time_limit=tl)
    dt=time.process_time()-t
    print(name,'L=%.5f'%L,'nodes',r['nodes'],{k:v for k,v in zip(OUT_NAMES,r['counts']) if v},'complete',r['complete'],'maxdepth',r['maxdepth'],'lp',r['lp'],'cpu',round(dt,2),'ms/node',round(dt/r['nodes']*1e3,3), flush=True)
    return r
for n in [7,8]:
    run([0]*n, 3-1e-2, 'axis%d'%n)
    run([0]*n, 3-1e-3, 'axis%d'%n)
run([0]*5+[45], 3-1e-2, 'n6_5x0_1x45')
run([0]*6+[45], 3-1e-2, 'n7_6x0_1x45')
run([0]*6+[30], 3-1e-2, 'n7_6x0_1x30')
run([0]*7+[45], 3-1e-2, 'n8_7x0_1x45')
