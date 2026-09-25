"""Inspect the actual parent at a failed enlarged-domain core witness.

An exact low charge is an obstruction to the frozen uniform-charge method,
not to other weights, collective arguments, or the packing conjecture.
One named row only; no global sweep.
"""
import hashlib
import importlib.util
import json
import random
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
KERNEL=ROOT/'research/master/progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py'
CERT=Path('/tmp/17squares-literature-20260924/global-certificate-n17.json')
assert hashlib.sha256(CERT.read_bytes()).hexdigest()=='0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
spec=importlib.util.spec_from_file_location('ext_independent',KERNEL)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
old=mod.load_cert(CERT)
direct=mod.direct_charge
captured=[]
def record(*args):
    captured.append(args)
    return direct(*args)
mod.direct_charge=record
out=[]
for target in [F(231,50),F(23099,5000),F(577474,125000),F(46197911,10000000)]:
    new=list(old);new[4]=old[5]*target;new=tuple(new)
    captured.clear()
    row=mod.check_row(2474,new,random.Random(0),nspot=0)
    if not captured:
        out.append(dict(target=str(target),row=row,witness='not located'));continue
    X,Y,*_=captured[0]
    a,b,_,_=map(F,old[1]['entries'][2474])
    parent=[]
    for t in [a,(a+b)/2,b]:
        p,q=t.numerator,t.denominator;C,S,R=q*q-p*p,2*p*q,q*q+p*p
        H=new[4]/2-old[5]*F(C+S,R)/2
        val=direct(X,Y,old[5],C,S,R,*old[2:4],*old[6:])
        parent.append(dict(half_angle=str(t),contained=abs(X)<=H and abs(Y)<=H,
                           charge=val,adequate_for_17=17*val>old[1]['budget_units']))
    out.append(dict(target=str(target),X=str(X),Y=str(Y),row=row,parent=parent))
    print(target,row['min_units'],[(p['contained'],p['charge']) for p in parent],flush=True)
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(kind='exact_named_row_probe_not_global_proof',records=out),indent=2)+'\n')
