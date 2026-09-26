import sys, time, math
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine')
from engine import *
tests = {
 'n6_3x0_3x45': [0,0,0,45,45,45],
 'n6_4x0_2x30': [0,0,0,0,30,30],
 'n7_4x0_3x30': [0,0,0,0,30,30,30],
 'n8_4x0_4x45': [0,0,0,0,45,45,45,45],
 'n8_5x0_3x20': [0,0,0,0,0,20,20,20],
 'n8_rand': [0, 7.3, 13.1, 21.7, 28.9, 33.3, 39.2, 44.0],
}
for name, ang in tests.items():
    t=time.process_time()
    Lopt, xp, log = profile_optimum(ang, 4.0, name, max_nodes=300000, time_limit=90, verbose=False)
    print(name, 'Lopt', Lopt, 'log', [(round(a,6) if isinstance(a,float) else a, b, c, d) if len(l)==4 else l for l in log for (a,b,c,d) in [l if len(l)==4 else (0,0,0,0)]][-3:], 'cpu', round(time.process_time()-t,1), flush=True)
