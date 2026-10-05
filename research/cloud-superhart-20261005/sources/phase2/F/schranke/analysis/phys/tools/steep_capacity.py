"""Exakte rationale Konstanten eines globalen neigungsbewussten Zählsatzes."""
from fractions import Fraction as F
from pathlib import Path
import hashlib,json

T=F('4675530093604551/1000000000000000');D=F(4,5);LO=F(193,500);R=F(8529,5000)
def verify():
    p=Path('data/corner_band_steep.json');d=json.loads(p.read_text());raw=p.read_bytes()
    for suffix in ['python','js']:
        v=json.loads(p.with_name(p.stem+'_'+suffix+'_verify.json').read_text());assert v['status']=='PASS_EXACT_FULL_CORNER_BAND' and v['sha256']==hashlib.sha256(raw).hexdigest()
    assert F(d['lo'])==LO and F(d['radius'])==R and d['open_leaves']==0
    c=(1-LO*LO)/(1+LO*LO);s=2*LO/(1+LO*LO);h=(c+s)/2
    X=T-2*R;Y=D-h;U=c*X+s*Y
    # sin(theta) <= sqrt(2)/2 < 707107/1000000; cos(theta)<=c.
    V=F(707107,1000000)*X+c*Y
    assert 0<Y<X and 0<s<c and 2*F(707107,1000000)**2>1 and U<1 and V<1
    # d/dtheta (X cos(theta)+Y sin(theta)) < 0 on the band.
    assert s*X>c*Y
    out=dict(type='steep_central_wall_capacity_v1',evidence='BEWIESEN; Konstanten rational geprüft, geometrischer Beweis in ECKENABSTAND_BEWEIS.md',T=str(T),D=str(D),half_angle_lo=str(LO),corner_radius=str(R),cos_lo=str(c),sin_lo=str(s),halfwidth_lo=str(h),horizontal_span=str(X),vertical_span=str(Y),u_projection_upper=str(U),v_projection_upper=str(V),wing_radius='171/100',wing_diagonal_square='9181/10000',corner_band_sha256=hashlib.sha256(raw).hexdigest(),central_capacity_per_physical_wall=1,global_mid_steep_count_bound='4+2*(4-c)-h',whole_test_node_closed=False)
    Path('data/steep_capacity.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':print(json.dumps(verify()))
