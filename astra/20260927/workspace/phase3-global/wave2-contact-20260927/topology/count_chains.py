"""Exact local chain catalogue in Q(sqrt(2)); no floating acceptance."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from functools import cmp_to_key
import json,hashlib,time,math
P=Path(__file__).resolve().parent
t0,w0=time.process_time(),time.monotonic()
V=F(4675531,1000000); B=F(466001,100000)

def sg(x):return (x>0)-(x<0)
def sign(a,b):
    a,b=F(a),F(b)
    if not b:return sg(a)
    if not a:return sg(b)
    if sg(a)==sg(b):return sg(a)
    return sg(a*a-2*b*b) if a>0 else sg(2*b*b-a*a)
def cmp(x,y):return sign(x[0]-y[0],x[1]-y[1])
def arr(x):return [str(y) for y in x]
def minimum_side(w):
    k=len(w);a=w.count('A');b=k-a;e=int(w[0]=='A')+int(w[-1]=='A')
    if k==1:return (F(1),F(0))
    if w=='AA':return (F(2),F(0))
    return (F(b),F(a,2)+F(e,4))

records=[];accepted=[]
for k in range(1,8):
    for letters in product('AD',repeat=k):
        w=''.join(letters);side=minimum_side(w);ok=cmp(side,(V,F(0)))<=0
        r={'word':w,'a':w.count('A'),'b':w.count('D'),
           'end_A':int(w[0]=='A')+int(w[-1]=='A'),
           'min_isolated_square_side':arr(side),'contained_at_V':ok}
        records.append(r)
        if ok:accepted.append(w)
orbits=sorted({min(w,w[::-1]) for w in accepted},key=lambda w:(len(w),w))
lengths=sorted({(F(w.count('A')),F(w.count('D'))) for w in accepted},key=cmp_to_key(cmp))
spectra=[]
for a in range(18):
    for b in range(18-a):
        if a+b==0:continue
        for mode,value in [('axis',(F(a),F(b))),('diagonal',(F(b),F(a,2)))]:
            spectra.append({'a':a,'b':b,'mode':mode,'side':arr(value),
                            'inside_open_closed_window':cmp(value,(B,F(0)))>0 and cmp(value,(V,F(0)))<=0})
hits=[x for x in spectra if x['inside_open_closed_window']]
below=[(F(x['side'][0]),F(x['side'][1])) for x in spectra if cmp(tuple(map(F,x['side'])),(B,F(0)))<=0]
above=[(F(x['side'][0]),F(x['side'][1])) for x in spectra if cmp(tuple(map(F,x['side'])),(V,F(0)))>0]
res={'scope':'Exact isolated positive two-force chain catalogue; not a global topology count',
     'lower_side':str(B),'upper_side':str(V),
     'counts_by_length':{str(k):sum(len(w)==k for w in accepted) for k in range(1,8)},
     'oriented_nonempty_count':len(accepted),'oriented_with_empty_count':len(accepted)+1,
     'reversal_nonempty_count':len(orbits),'reversal_with_empty_count':len(orbits)+1,
     'length_count_nonempty':len(lengths),'length_count_with_zero':len(lengths)+1,
     'accepted_words':accepted,'reversal_representatives':orbits,'lengths':[arr(x) for x in lengths],
     'records':records,'wall_spectrum':{'checked':len(spectra),'hits':hits,
         'nearest_below':arr(max(below,key=cmp_to_key(cmp))),
         'nearest_above':arr(min(above,key=cmp_to_key(cmp))),'records':spectra},
     'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,
     'task_sha256':hashlib.sha256((P/'TASK.md').read_bytes()).hexdigest(),
     'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
assert len(accepted)==46 and len(orbits)==31 and not hits
assert max(map(len,accepted))==5
(P/'CHAIN_CATALOG.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({k:res[k] for k in ('counts_by_length','oriented_nonempty_count','reversal_nonempty_count','length_count_nonempty','cpu_s','wall_s')}))
print(json.dumps({k:res['wall_spectrum'][k] for k in ('checked','hits','nearest_below','nearest_above')}))
