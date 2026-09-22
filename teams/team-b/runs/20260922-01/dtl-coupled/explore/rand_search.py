# DISCOVERY ONLY (floats): R_perp witness search from random starts for a given tilt vector at L.
import sys, json, random, math
from opt2 import *
def half_tan(t): return ((1-t*t)/(1+t*t), 2*t/(1+t*t))
def run(tilts, L, tag, restarts=6, steps=12000):
    best=None
    for r in range(restarts):
        random.seed(100+r)
        start=[]
        for (c,s) in tilts:
            w=abs(c)+abs(s)
            start.append((random.uniform(w/2,L-w/2),random.uniform(w/2,L-w/2),c,s))
        st,pen=search(start,L,steps=steps,seed=r,margin=2e-4,step0=0.3)
        print(tag,'restart',r,'pen',pen,flush=True)
        if best is None or pen<best[1]: best=(st,pen)
        if pen==0: break
    st,pen=best
    json.dump({'L':L,'sq':[tuple(q) for q in st.q],'pen':pen},open('rand_%s.json'%tag,'w'))
    return pen
if __name__=='__main__':
    which=sys.argv[1]; L=float(sys.argv[2])
    if which=='mid':
        tilts=[half_tan(1/5)]*17          # 2*atan(1/5): cos 12/13, sin 5/13 -> 22.62 deg
    elif which=='mixmid':
        tilts=[half_tan(1/5)]*9+[half_tan(-1/5)]*8
    elif which=='large8':
        tilts=[(1.0,0.0)]*9+[half_tan(37/79)]*8
    run(tilts,L,which+'_%s'%sys.argv[2])
