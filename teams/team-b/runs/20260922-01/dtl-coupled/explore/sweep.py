import sys, json
from opt2 import *
U,e1=load_e1()
cur=e1; Lprev=U
for Lt in [4.67,4.66,4.65,4.64,4.63,4.62,4.61,4.60,4.59,4.58,4.57,4.56]:
    s=Lt/Lprev; c=Lprev/2
    start=[(Lt/2+(x-c)*s, Lt/2+(y-c)*s, cc, ss) for (x,y,cc,ss) in cur]
    best=None
    for seed in range(3):
        st,pen=search(start,Lt,steps=6000,seed=seed,margin=1e-4)
        if best is None or pen<best[1]: best=(st,pen)
    st,pen=best
    lw=st.line_pen()[1]
    print('L',Lt,'pen',pen,'lineworst',lw, flush=True)
    if pen>1e-12: break
    cur=[tuple(q) for q in st.q]; Lprev=Lt
    json.dump({'L':Lt,'sq':cur},open('sweep_%.2f.json'%Lt,'w'))
