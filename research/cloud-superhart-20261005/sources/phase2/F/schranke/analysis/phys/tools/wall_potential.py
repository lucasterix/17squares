"""Rationaler Identitäts- und Bernsteinprüfer eines globalen Wandpotentials."""
from fractions import Fraction as F
from pathlib import Path
import json,hashlib,time
from poly_core import add,mul,scale,constant as C,variable as V
from corner_band_cert import bernstein_upper
H=F(20711,50000)
TERMS=[[(3,3,-23),(3,2,30),(3,1,7),(2,3,-10),(2,2,-33),(2,1,40),(2,0,17),(1,3,-33),(1,2,40),(1,1,17),(1,0,-10),(0,2,-23),(0,1,30),(0,0,7)],
       [(3,3,3),(3,2,-10),(3,1,-7),(2,3,-30),(2,2,-7),(2,1,-20),(2,0,3),(1,3,13),(1,2,-20),(1,1,23),(1,0,-30),(0,2,23),(0,1,-10),(0,0,13)]]
def powp(p,n):
    q=C(1)
    for _ in range(n):q=mul(q,p)
    return q
def poly(terms):return {tuple((i,n) for i,n in enumerate([a,b]) if n):F(c) for a,b,c in terms}
def data():
    a,b=V(0),V(1);da,db=add(C(1),powp(a,2)),add(C(1),powp(b,2));Da,Db=add(C(1),scale(powp(a,4),-1)),add(C(1),scale(powp(b,4),-1));ca,cb=add(C(1),scale(powp(a,2),-1)),add(C(1),scale(powp(b,2),-1));sa,sb=scale(a,2),scale(b,2)
    def N(t):return add(C(5),scale(t,-3),scale(powp(t,2),20),scale(powp(t,3),-13),scale(powp(t,4),5))
    hs=add(mul(da,db),mul(ca,cb),mul(sa,sb),mul(sa,cb),scale(mul(ca,sb),-1));ns=add(mul(N(a),Db),mul(N(b),Da));Y=add(scale(db,8),scale(cb,-5),scale(sb,-5));records=[]
    for owner in range(2):
        cx,sx=(ca,sa) if owner==0 else (cb,sb);rx=mul(da,powp(db,2)) if owner==0 else mul(powp(da,2),db);ry=mul(da,db) if owner==0 else powp(da,2)
        lhs=add(scale(mul(mul(mul(hs,da),db),mul(Da,Db)),5),scale(mul(mul(cx,ns),rx),-1),scale(mul(mul(mul(sx,Y),ry),mul(Da,Db)),-1))
        P=poly(TERMS[owner]);rhs=mul(mul(add(a,scale(b,-1)),P),mul(Da,powp(db,2)) if owner==0 else mul(powp(da,2),Db));assert lhs==rhs,'algebra identity'
        lower=-bernstein_upper(scale(P,-1),[[F(0),H],[F(0),H]]);assert lower>0
        records.append(dict(owner=owner,quotient_terms=TERMS[owner],bernstein_lower=str(lower)))
    delta=add(C(13),scale(a,-30),scale(powp(a,2),3));dlo=-bernstein_upper(scale(delta,-1),[[F(0),H],[F(0),H]]);assert dlo>0 and H<F(6,13)
    return dict(type='global_wall_interval_potential_v1',D='4/5',half_angle_padding=str(H),potential_numerator_coefficients=['5','-3','20','-13','5'],potential_denominator='10*(1-t^4)',records=records,delta_factor_lower=str(dlo),q_lower='2/5',whole_test_node_closed=False)
def main():
    start=time.process_time();p=Path('data/wall_potential.json');d=data();p.write_text(json.dumps(d,indent=2));r=dict(status='PASS_EXACT_GLOBAL_WALL_POTENTIAL_ALGEBRA',sha256=hashlib.sha256(p.read_bytes()).hexdigest(),cpu=time.process_time()-start,whole_test_node_closed=False);p.with_name('wall_potential_python_verify.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
if __name__=='__main__':main()
