# DISCOVERY ONLY (floats): continue lowering L from a feasible R_perp witness.
import sys, json
import opt2
from opt2 import *
d=json.load(open(sys.argv[1])); cur=[tuple(q) for q in d['sq']]; Lprev=d['L']; kinds=d.get('kinds')
Ls=[float(a) for a in sys.argv[2:]]
for Lt in Ls:
    s=Lt/Lprev; c=Lprev/2
    start=[(Lt/2+(x-c)*s, Lt/2+(y-c)*s, cc, ss) for (x,y,cc,ss) in cur]
    best=None
    for seed in range(10):
        st,pen=search(start,Lt,steps=15000,seed=seed,margin=2e-4,step0=0.05)
        print(' L',Lt,'seed',seed,'pen',pen,flush=True)
        if best is None or pen<best[1]: best=(st,pen)
        if pen==0: break
    st,pen=best
    print('L',Lt,'pen',pen,flush=True)
    if pen>1e-12: break
    cur=[tuple(q) for q in st.q]; Lprev=Lt
    json.dump({'L':Lt,'kinds':kinds,'sq':cur},open('low_%.3f.json'%Lt,'w'))
