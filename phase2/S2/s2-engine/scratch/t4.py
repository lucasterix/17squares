import sys, time, math
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
from engine import *
U=4.675530093604550951634
ang=[0]*10+[-39.8049589798]*6+[36.6237863834]
pr=Profile(ang,U-0.002,'E1'); E=Engine(pr)
rng=np.random.default_rng(1)
T=time.process_time()
tot_nodes=0; tot_lp=0
for k in range(5):
    ds,pn,cpu,lp,out=E.dive(rng)
    tot_nodes+=pn; tot_lp+=lp
    print('dive',k,'nodes',pn,'cpu %.2f'%cpu,'lp',lp,'end',OUT_NAMES[out], 'ms/node %.2f'%(cpu/pn*1e3), flush=True)
print('total cpu', time.process_time()-T, 'nodes', tot_nodes, 'ms/node', (time.process_time()-T)/tot_nodes*1e3, 'lp/node', tot_lp/tot_nodes)
