import sys, time
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
from engine import *
cases=[('n6_3x0_3x45_e3',[0,0,0,45,45,45],3.022689270621825),('n5_mix_e3',[0,0,20,20,40],2.805549064045969-1e-3),
       ('n7_6x0_1x45_e3',[0,0,0,0,0,0,45],3.0606601717798214-1e-3),('n7_4x0_3x30_e3',[0,0,0,0,30,30,30],3.1461143170299737)]
for name,ang,L in cases:
    for br in ['failfirst','failfirst_viol']:
        E=Engine(Profile(ang,L),branch=br)
        t=time.process_time(); r=E.dfs(stop_on_packing=True, max_nodes=2000000, time_limit=200)
        print(name, br, 'nodes', r['nodes'], 'complete', r['complete'], 'packing', r['packing'] is not None, 'cpu %.1f'%(time.process_time()-t), 'ms/node %.3f'%((time.process_time()-t)/r['nodes']*1e3), flush=True)
