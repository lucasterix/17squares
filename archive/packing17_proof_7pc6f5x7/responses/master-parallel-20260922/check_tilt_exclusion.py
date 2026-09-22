"""Exact constants for the analytic two-angle exclusion, not an angle sweep."""
from fractions import Fraction as F
from pathlib import Path
import json
V=F(11689,2500);s=F(3937,4000);d=V-4*s;g=V-4;D=s+d;W=F(121,100)
ell_lower=1-F(1,64)-F(1,2*64**2)-F(1,6*64**3)
f=W-g*(W*W-1)
assert ell_lower>s
assert 4*s<V<5*s and F(4)<V<F(5)
assert g+d==F(7071,5000) and (g+d)**2<2
assert (1+g)**2>2
assert d<f<s<1
assert 2*f-D==F(437863,6250000)>0
assert 1/W-(D-f)==F(152221,3025000000)>0
out=dict(status='EXACT_PASS',L=V,s=s,d=d,gamma=g,D=D,W=W,
         chord_core_margin=ell_lower-s,f_min=f,
         distinct_column_exclusion_margin=2*f-D,
         same_cell_separation_margin=1/W-(D-f),
         theorem='Fifteen tilts <=1/64 force another square to have cos(t)+sin(t)>121/100.',
         scope='Analytic conditional exclusion; not an unrestricted lower bound.')
Path(__file__).with_name('tilt_exclusion_constants.json').write_text(json.dumps(out,indent=2,default=str)+'\n')
print('EXACT_PASS: core radius and both strict margins in the two-angle theorem.')
print('Different-column margin:',2*f-D)
print('Same-cell separation margin:',1/W-(D-f))
