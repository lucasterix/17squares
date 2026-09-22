"""Strengthen two checks in the independent typed-cell auditor's replay.

This deliberately reuses the AUDITOR'S kernel, and therefore is not a third
independent trigonometric kernel. It checks the auditor's conclusions with
the right inequality directions, and never writes into the auditor's files.
"""
import importlib.util
import json
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
kernel=ROOT/'responses/r2_20260922/audit-typed-cell/my_kernel.py'
spec=importlib.util.spec_from_file_location('audit_kernel_readonly',kernel)
K=importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
masters=json.loads((ROOT/'responses/master-parallel-20260922/typed_cell_replay.json').read_text())
producers=json.loads((ROOT/'responses/master22-coupled-lp/certificate.json').read_text())
names={'alpha':'alpha','beta':'beta','gamma':'q','opposite':'rho','epsilon':'eps'}
checked=[]
for mc,pc in zip(masters['certificates'],producers['certificates']):
    assert mc['name']==pc['name']
    Q=K.quantities(F(pc['delta']),F(pc['a']),F(pc['b']))
    margins={key:Q[names[key]]-F(value) for key,value in mc['rational_lower_bounds'].items()}
    # A purported lower bound <= an upper enclosure does NOT verify it.
    # Here each reported number is below the independent LOWER enclosure.
    assert all(x>=0 for x in margins.values())
    checked.append({'name':mc['name'],'all_reported_lower_bounds_below_independent_lower_enclosures':True})

# N6 in the auditor's replay compared endpoint upper with a minimum lower.
# That comparison alone cannot certify overstatement. Instead compare the
# smaller-angle point's UPPER bound against endpoint's LOWER bound.
def beta_interval(delta,t):
    n=K.w_enclosure(t-delta); w=K.w_enclosure(t)
    return ((1+n[0])/(2*w[1]),(1+n[1])/(2*w[0]))
left=beta_interval(F(18),F(20))
right=beta_interval(F(18),F(45,2))
margin=right[0]-left[1]
assert margin>F(1,2000)
derivative_numerator_lower=2*K.sin_deg(18)[0]-K.cos_deg(20)[1]+K.sin_deg(20)[0]
assert derivative_numerator_lower>0
out={'status':'PASS','reported_lower_bounds':checked,
     'N6_strict_overstatement_certified':True,'N6_minimum_location':'a=20 degrees (positive derivative throughout)',
     'N6_endpoint_minus_left_point_rational_lower':str(K.floor_den(margin,10**9)),
     'N6_derivative_numerator_rational_lower':str(K.floor_den(derivative_numerator_lower,10**9)),
     'scope':'Audit of inequality directions using the existing independent auditor kernel.'}
Path(__file__).with_name('auditor_bounds_certificate.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
