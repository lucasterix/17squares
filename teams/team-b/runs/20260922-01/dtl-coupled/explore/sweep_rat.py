# DISCOVERY ONLY (floats): R_perp witness search for the E1 tilt class with rational (Pythagorean) tilts.
import sys, json
from opt2 import *
def half_tan(t):  # rational t -> (cos,sin) floats of angle 2*atan(t)
    return ((1-t*t)/(1+t*t), 2*t/(1+t*t))
TILT={'A':(1.0,0.0),'B':half_tan(37/79),'C':half_tan(43/130)}
U,e1=load_e1()
def kind(c,s):
    if abs(s)<1e-9: return 'A'
    return 'B' if c<0.7 else 'C'
kinds=[kind(c,s) for (_,_,c,s) in e1]
print(kinds)
cur=[(x,y)+TILT[k] for (x,y,_,_),k in zip(e1,kinds)]
Lprev=U
Ls=[float(a) for a in sys.argv[1:]]
for Lt in Ls:
    s=Lt/Lprev; c=Lprev/2
    start=[(Lt/2+(x-c)*s, Lt/2+(y-c)*s, cc, ss) for (x,y,cc,ss) in cur]
    best=None
    for seed in range(4):
        st,pen=search(start,Lt,steps=8000,seed=seed,margin=2e-4)
        if best is None or pen<best[1]: best=(st,pen)
        if pen==0: break
    st,pen=best
    print('L',Lt,'pen',pen,'lineworst',st.line_pen()[1], flush=True)
    if pen>1e-12: break
    cur=[tuple(q) for q in st.q]; Lprev=Lt
    json.dump({'L':Lt,'kinds':kinds,'sq':cur},open('rat_%.3f.json'%Lt,'w'))
