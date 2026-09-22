"""Second arithmetic implementation; executed by master, not a third-party proof audit."""
from fractions import Fraction as F
from pathlib import Path
import importlib.util
import json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('hutton',ROOT/'verification/kernels/hutton_lagrange.py')
K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
V=F(11689,2500)

def width(value,unit):
    if unit=='deg':return K.w_enclosure(F(value))
    s=K.sin_enclosure(F(value));c=K.cos_enclosure(F(value))
    return s[0]+c[0],s[1]+c[1]

def verify(row):
    wa=width(row['delta'],row['delta_unit']);wb=width(row['beta_degrees'],'deg')
    assert wa[1]<wb[0]
    H,R,J,a,b,S,E,eps,lr,lj=(F(row[k]) for k in
           ('H','R','J','a','b','S','E','epsilon','ell_R_lower','ell_J_lower'))
    assert 0<H<=1 and 5*H>V and a>=b>0 and 0<eps<1-E
    assert R==V-4*H and J==(V-3*H)/2 and F(1,2)<R<J<H
    assert a<=1/wa[1] and b<=1/wb[1]
    assert 0<S<=min(F(1),*(w-H*(w*w-1) for w in wa))
    assert E>=max(F(0),*(1-w+H*(w*w-1)/2 for w in wa))
    assert 0<lr<=min(F(1),*(w-R*(w*w-1) for w in wb))
    assert 0<lj<=min(F(1),*(w-J*(w*w-1) for w in wb))
    G=V-2-2*b;M=(V-2-b)/2
    assert G==F(row['gap_max']) and M==F(row['gap_average_max'])
    margins={'chain':2+a+2*b-V,'outer_probe_positive':1-E-eps,
        'outer_gap_coverage':S-G-E-eps,'middle_gap_coverage':S-M,
        'outer_T_chord':lr/2-(V-2-F(5,2)*b+E+eps),
        'weak_middle_T_chord':lr-G,
        'strong_middle_chords':lj-(G if row['conclusion_min_T']==7 else M)}
    assert {k:str(v) for k,v in margins.items()}==row['margins']
    assert row['certified']==all(v>0 for v in margins.values())
    if row['certified']:
        # Independent endpoint bounds for the three-dimensional pin polytope.
        low=[1+(2*k-1)*b/2 for k in (1,2,3)]
        high=[V-1-(7-2*k)*b/2 for k in (1,2,3)]
        assert all(l<=h for l,h in zip(low,high))
        q0=1-E-eps;q3=V-1+E+eps
        assert 0<q0<1-E and V-1+E<q3<V
        assert high[0]-q0<lr/2 and q3-low[2]<lr/2
        assert (high[0]+high[1])/2-q0<S
        assert q3-(low[1]+low[2])/2<S
        assert (high[2]-low[0])/2<S
        assert high[1]-low[0]==G and high[2]-low[1]==G
        assert high[2]-low[0]==2*M
        # If both gaps were >=lj in the six-T case, their sum would exceed 2M.
        if row['conclusion_min_T']==6:assert 2*lj>2*M
        else:assert lj>G
        assert 4*H+R==V and 3*H+2*J==V
        assert 17-(11 if row['conclusion_min_T']==6 else 10)==row['conclusion_min_T']
    return {'name':row['name'],'accepted':row['certified'],
            'failed_conditions':[k for k,v in margins.items() if v<=0]}

data=json.loads((HERE/'certificate.json').read_text())
rows=[verify(row) for row in data['certificates']+data['negative_controls']]
assert all(r['accepted'] for r in rows[:4])
assert all(not r['accepted'] for r in rows[4:])
# Adversarial failure of the tempting but invalid old first-probe restriction:
# the valid near-axis MP6a first probe exceeds its A-core lower bound.
r=data['certificates'][0]
assert 1-F(r['E'])-F(r['epsilon'])>F(r['S'])
# Thus the new two-wall coverage lemma, not q0<S, is load-bearing.
out={'status':'PASS','positive_domains':4,'negative_controls':3,'results':rows,
     'boundary_note':'Strict consecutive gaps and two wall endpoint bounds replace generic phases.',
     'audit_scope':'Second arithmetic kernel and exact pin/gap formulas; independent analytic audit pending.'}
(HERE/'replay.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
