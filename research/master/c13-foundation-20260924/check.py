"""Rational bounds and eight-root input reconciliation only; no search replay.

This does not verify recorded CLOSED outcomes or admit C13-T135.
Use Python without -O. All proof decisions use integers and Fraction.
"""
import hashlib
import itertools
import json
from fractions import Fraction as F
from pathlib import Path

if not __debug__:
    raise SystemExit('Run without -O.')

HERE = Path(__file__).resolve().parent
s,d = F(3937,4000),F(3693,5000)
h,x = s-d,F(3,10)
cl = 1-x*x/2
cu = cl+x**4/24
su = x-x**3/6+x**5/120
W = cu+su
r = (s*W-1)/2
R = r*W
assert W == F(5003431,4000000)
assert F(3,2)**2 > 2
margins = {
    '17_degrees_below_3_over_10':x-F(17,180)*F(22,7),
    'free_condition':cl-x-(F(3,2)-1/s),
    'adjacent_corners':1-d*cu-s*su,
    'mixed_expression_increasing':s*cl-d*x,
    'diagonal_corners':h-2*r,
    'single_translate_squared':s*s-2*(2*r+h)**2,
    'distinct_sites':1-2*(h+2*R)**2,
    'offset_inside_nearest_cell':s/2-R,
    'lower_tilt_cut':1-s*(1+F(11,700)),
    'noncorner_lattice_points_outside':s*s-F(1,2),
    'near_axis_core_containment':1-s*F(65,64),
}
assert all(v>0 for v in margins.values())
# Polynomial division underlying integral = 22/7 - pi.
q = [F(4),0,F(-4),0,F(5),F(-4),F(1)]
product = [F(0)]*9
for i,a in enumerate(q):
    product[i] += a
    product[i+2] += a
product[0] -= 4
assert product == [0,0,0,0,1,-4,6,-4,1]
assert sum(a/F(i+1) for i,a in enumerate(q)) == F(22,7)

inputs=json.loads((HERE/'INPUTS.json').read_text())
for e in inputs['archived_inputs']:
    assert hashlib.sha256((HERE/e['local_path']).read_bytes()).hexdigest()==e['sha256']

files=sorted((HERE/'inputs').glob('root-*.json'))
assert len(files)==8
roots=[json.loads(f.read_text()) for f in files]
assert sorted(j['root'] for j in roots)==list(range(8))
patterns=set()
for j in roots:
    assert j['box']=='9/10:27/2,9/10:27/2,9/10:27/2,9/10:27/2'
    assert j['n_roots']==8 and j['mode']=='fold' and j['grid']=='A'
    assert j['minexp']==9 and j['tmin']=='1/16000'
    assert j['status']=='CLOSED' and j['n_leaves']==0 and j['leaves']==[]
    assert len(j['root_node'])==4
    sig=[]
    for k,o in enumerate(j['root_node']):
        assert len(o)==8 and o[3]==k and o[2] in [-1,1]
        assert F(0)<F(o[0])<F(o[1])<F(17,120)
        assert o[0]=='2158930423/274877906944'
        assert o[1]=='32533944237/274877906944'
        sig.append(o[2])
    assert sig[0]==1
    patterns.add(tuple(sig[1:]))
    # These are source bindings, not verification of the recorded outcome.
    assert j['code']==inputs['independent_kernel_hashes']
assert patterns==set(itertools.product([1,-1],repeat=3))
out={'status':'PASS','margins':{k:str(v) for k,v in margins.items()},
     'uniform_width_upper':str(W),'uniform_free_halfside_upper':str(r),
     'uniform_offset_upper':str(R),'root_count':len(roots),'option_count':32,
     'recorded_nodes':sum(j['nodes'] for j in roots),
     'root_sign_patterns_complete':True,
     'fresh_search_nodes_replayed':0,
     'limitation':'Geometric PIN17 admission and root inputs only; CLOSED summaries are not proof objects. C13-T135 remains pending.'}
print(json.dumps(out,indent=2,sort_keys=True))
