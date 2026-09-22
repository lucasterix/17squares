"""Exact regression certificates for the coordinator's angle-region claims.

These are witnesses about TA1's necessary angle conditions, not square packings.
Only standard-library rational arithmetic is used in decisions.
"""
from fractions import Fraction as F
from pathlib import Path
import json

V=F(11689,2500); s=F(3937,4000); gamma=V-4; D=V-3*s
def audit_pair(u,v):
    c,a=u; e,b=v
    assert c*c+a*a==e*e+b*b==1
    assert 0<=a<=c and 0<=b<=e
    w1,w2=c+a,e+b
    f1=w1-gamma*(w1*w1-1); f2=w2-gamma*(w2*w2-1)
    diff=c*e+a*b+abs(c*b-a*e)
    opposite=abs(c*e-a*b)+c*b+a*e
    assert diff<=opposite
    pmin=(1+diff)/(2*max(w1,w2))
    alt1=D-f1-f2; alt2=2*D-f1-f2-2*pmin
    weakened=2*D-f1-f2-2/max(w1,w2)
    return dict(frames=[u,v],widths=[w1,w2],fat_widths=[f1,f2],
                exact_min_pair_bound=pmin,
                alt1_slack=alt1,alt2_slack=alt2,weakened_alt2_slack=weakened,
                survives_TA1=alt1>=0 or alt2>=0,
                smaller_width_below_121_over_100=min(w1,w2)<F(121,100))

A=audit_pair((F(99,101),F(20,101)),(F(4,5),F(3,5)))
assert A['alt1_slack']==F(282946313,5100500000)>0
assert A['smaller_width_below_121_over_100']

B=audit_pair((F(14399,14401),F(240,14401)),(F(21,29),F(20,29)))
assert B['alt1_slack']<0<B['alt2_slack']
assert B['smaller_width_below_121_over_100']
# Its smaller tilt is 2 atan(1/120)>1/64; thus the witness also respects
# the previously proved requirement that both unselected tilts exceed 1/64.
assert 2*(F(1,120)-F(1,3*120**3))>F(1,64)

C=audit_pair((F(1),F(0)),(F(4,5),F(3,5)))
assert C['alt1_slack']<0 and C['alt2_slack']==-F(35017,1750000)<0
assert C['weakened_alt2_slack']>0

# Analytic all-angle axis-partner argument uses sqrt(2)/2 > q.
q=F(35355339,50000000)
assert q>0 and 2*q*q<1
axis_alt1_margin_lower=1+2*q-gamma-D
axis_alt2_margin_lower=2+3*q-gamma-2*D
assert axis_alt1_margin_lower>0
assert axis_alt2_margin_lower==F(1017,50000000)>0
assert 2*gamma>1

out=dict(status='EXACT_PASS',scope='necessary angle filter only; no packing claimed',
    constants=dict(V=V,s=s,gamma=gamma,D=D),
    below_cutoff_survives_alt1=A,below_cutoff_survives_alt2=B,
    loose_filter_false_survivor=C,
    axis_partner_all_angles=dict(inverse_sqrt2_lower=q,
        alt1_margin_lower=axis_alt1_margin_lower,
        alt2_margin_lower=axis_alt2_margin_lower))
Path(__file__).with_name('surviving_region_certificate.json').write_text(
    json.dumps(out,indent=2,default=str)+'\n')
print('EXACT_PASS: two asymmetric below-cutoff pairs survive TA1, one via each alternative.')
print('EXACT_PASS: the free-relative-angle relaxation admits an exactly excluded axis pair.')
print('EXACT_PASS: rational margins for excluding every axis-parallel partner pair.')
