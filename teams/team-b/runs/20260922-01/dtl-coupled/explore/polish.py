# DISCOVERY ONLY (floats): polish a witness with positive margins on pairs and long lines.
import sys, json
import opt2
from opt2 import *
inp=sys.argv[1]; out=sys.argv[2]; pm=float(sys.argv[3]); lm=float(sys.argv[4])
d=json.load(open(inp)); L=d['L']; sq=[tuple(q) for q in d['sq']]
opt2.LINE_MARGIN=lm
best=None
for seed in range(4):
    st,pen=search(sq,L,steps=6000,seed=seed,margin=pm,step0=0.005)
    print('seed',seed,'pen',pen,flush=True)
    if best is None or pen<best[1]: best=(st,pen)
    if pen==0: break
st,pen=best
d['sq']=[tuple(q) for q in st.q]; d['pen']=pen; d['pm']=pm; d['lm']=lm
json.dump(d,open(out,'w'))
print('final pen',pen)
