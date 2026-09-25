"""Exact new-core pilot at the known failed row, not a global lower bound.

Split only old row 2474. Max depth 8, 24 row evaluations, 25 elapsed seconds.
The original sites, nonnegative charges and global mass budget remain fixed.
"""
import hashlib
import importlib.util
import json
import random
import time
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
KERNEL=ROOT/'research/master/progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py'
CERT=Path('/tmp/17squares-literature-20260924/global-certificate-n17.json')
assert hashlib.sha256(CERT.read_bytes()).hexdigest()=='0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
spec=importlib.util.spec_from_file_location('ext_independent',KERNEL)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
old=mod.load_cert(CERT);A=old[5];target=F(231,50)
a,b,*_=map(F,old[1]['entries'][2474]);mid=(a+b)/2
stack=[(mid,b,1),(a,mid,1)];closed=[];tested=[];start=time.monotonic()
def new_core(a,b):
    t=(a+b)/2
    def width(u):
        den=(1+u*u)*(1+t*t)
        return ((1-u*u)*(1-t*t)+4*u*t+abs(2*(u-t)*(1+u*t)))/den
    B=(A-F(1,10**12))/max(width(a),width(b))
    return [str(a),str(b),str(t),str(B)]
while stack and len(tested)<24 and time.monotonic()-start<25:
    a,b,depth=stack.pop();entry=new_core(a,b)
    c=dict(old[1]);c['entries']=[entry]
    data=list(old);data[1]=c;data[4]=A*target;data=tuple(data)
    row=mod.check_row(0,data,random.Random(2509),nspot=0)
    ok=17*row['min_units']>old[1]['budget_units']
    record=dict(a=str(a),b=str(b),depth=depth,entry=entry,adequate=ok,check=row)
    tested.append(record);print(depth,row['min_units'],ok,flush=True)
    if ok:closed.append(record)
    elif depth==8:
        stack.append((a,b,depth));break
    else:
        mid=(a+b)/2;stack.extend([(mid,b,depth+1),(a,mid,depth+1)])
out=dict(kind='exact_restricted_angle_gate_not_global_proof',target=str(target),
         original_row=2474,complete=not stack,elapsed_seconds=time.monotonic()-start,
         tested=tested,closed=closed,frontier=[[str(a),str(b),d] for a,b,d in stack])
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
