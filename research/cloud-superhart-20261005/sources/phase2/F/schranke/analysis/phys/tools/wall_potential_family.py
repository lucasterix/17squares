"""Exakte Endpunktidentitäten für Wandtiefen D∈[4/5,5/4]."""
from pathlib import Path
from fractions import Fraction as F
import json,hashlib,time
from wall_potential import TERMS,poly,powp,H
from poly_core import add,mul,scale,constant as C,variable as V
from corner_band_cert import bernstein_upper
def produce():
    a,b=V(0),V(1);da,db=add(C(1),powp(a,2)),add(C(1),powp(b,2));Da,Db=add(C(1),scale(powp(a,4),-1)),add(C(1),scale(powp(b,4),-1));ca,cb=add(C(1),scale(powp(a,2),-1)),add(C(1),scale(powp(b,2),-1));sa,sb=scale(a,2),scale(b,2);D=F(5,4);K=mul(mul(da,db),add(C(1),mul(a,b)))
    def N(t):return add(C(5),scale(t,5-10*D),scale(powp(t,2),20),scale(powp(t,3),-5-10*D),scale(powp(t,4),5))
    hs=add(mul(da,db),mul(ca,cb),mul(sa,sb),mul(sa,cb),scale(mul(ca,sb),-1));ns=add(mul(N(a),Db),mul(N(b),Da));Y=add(scale(db,10*D),scale(cb,-5),scale(sb,-5));records=[]
    for owner in range(2):
        P=add(poly(TERMS[owner]),scale(K,F(9,2)*(-1 if owner==0 else 1)))
        cx,sx=(ca,sa) if owner==0 else (cb,sb);rx=mul(da,powp(db,2)) if owner==0 else mul(powp(da,2),db);ry=mul(da,db) if owner==0 else powp(da,2)
        lhs=add(scale(mul(mul(mul(hs,da),db),mul(Da,Db)),5),scale(mul(mul(cx,ns),rx),-1),scale(mul(mul(mul(sx,Y),ry),mul(Da,Db)),-1));rhs=mul(mul(add(a,scale(b,-1)),P),mul(Da,powp(db,2)) if owner==0 else mul(powp(da,2),Db));assert lhs==rhs
        lo=-bernstein_upper(scale(P,-1),[[F(0),H]]*2);assert lo>0;terms=[]
        for powers,v in sorted(P.items()):d=dict(powers);terms.append([d.get(0,0),d.get(1,0),str(v)])
        records.append(dict(owner=owner,quotient_terms=terms,bernstein_lower=str(lo)))
    numerator=add(N(a),scale(Da,-4));bins=[]
    for k in range(16):
        lo,hi=H*k/16,H*(k+1)/16;lower=-bernstein_upper(scale(numerator,-1),[[lo,hi],[F(0),F(0)]]);assert lower>0;bins.append(dict(lo=str(lo),hi=str(hi),lower=str(lower)))
    old=Path('data/wall_potential.json');return dict(type='global_wall_interval_potential_family_v1',D_min='4/5',D_max='5/4',half_angle_padding=str(H),base_certificate=str(old),base_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),records=records,q_lower='2/5',q_positive_bins=bins,whole_test_node_closed=False)
def main():
    start=time.process_time();d=produce();p=Path('data/wall_potential_family.json');p.write_text(json.dumps(d,indent=2));r=dict(status='PASS_EXACT_GLOBAL_WALL_POTENTIAL_FAMILY_ALGEBRA',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),cpu=time.process_time()-start,whole_test_node_closed=False);p.with_name(p.stem+'_python_verify.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
if __name__=='__main__':main()
