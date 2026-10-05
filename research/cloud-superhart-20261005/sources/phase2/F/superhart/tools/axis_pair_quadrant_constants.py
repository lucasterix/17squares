"""Bernsteinbelege der Nordost-Stützdominanz mit beiden Höhenobergrenzen."""
import argparse, hashlib, itertools, json
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from poly_core import add,scale,constant,mul,variable
from signed_axis_pair_constants import numerator
E=Q(17,100);Y=Q(4,5)
def polynomials(sa,sc,order,owner):
    s,d=variable(0),variable(1)
    av,cv=((add(s,d),s) if order=='A_ge_C' else (s,add(s,d))) if order!='independent' else (s,d)
    a,c=scale(av,sa),scale(cv,sc)
    Da,Dc=add(constant(1),mul(a,a)),add(constant(1),mul(c,c));Ca=add(constant(1),scale(mul(a,a),-1));Ha=add(Ca,scale(av,2));o=a if owner=='A' else c;os=sa if owner=='A' else sc;ko=add(constant(1),scale(mul(o,o),-1))
    N=numerator(sa,sc,order,owner,Y)
    if sa==1:N=add(N,scale(mul(mul(Ca,Dc),ko),-2),scale(mul(mul(Da,Dc),ko),5))
    else:N=add(N,scale(mul(mul(Ca,Dc),ko),-5),scale(mul(mul(a,Dc),ko),2),scale(mul(mul(Da,Dc),ko),8))
    def at_ymax(base):return add(base,scale(mul(mul(o,Ha),Dc),2),scale(mul(mul(o,Da),Dc),-4*Y))
    Nx=at_ymax(N) if os==1 else N
    east=add(Nx,mul(mul(Ha,Dc),ko),scale(mul(mul(Da,Dc),ko),-4))
    if sa==1:
        Nf=at_ymax(N) if owner=='C' and sc==1 and order=='A_le_C' else N
        face=add(mul(Ca,Nf),scale(mul(mul(mul(Ca,Da),Dc),ko),-4),scale(mul(mul(mul(a,Ha),Dc),ko),2),scale(mul(mul(mul(a,Da),Dc),ko),-4),mul(mul(mul(Da,Da),Dc),ko))
        # If y_A=Y is used, replace the s_A*h_A contribution by s_A*Y.
        if owner=='C' and sc==1 and order=='A_le_C':face=add(face,scale(mul(mul(mul(a,Ha),Dc),ko),-2),scale(mul(mul(mul(a,Da),Dc),ko),4*Y))
    else:
        face=add(scale(mul(a,N),-2),scale(mul(mul(mul(a,Da),Dc),ko),8),mul(mul(mul(Ca,Ha),Dc),ko),scale(mul(mul(mul(Ca,Da),Dc),ko),-2),mul(mul(mul(Da,Da),Dc),ko))
    return {'east':east,'positive_face':face}
def record(sa,sc,order,owner,kind,p,angle_bound=E):
    power=sorted((dict(k).get(0,0),dict(k).get(1,0),v) for k,v in p.items());degrees=[max((r[i] for r in power),default=0) for i in [0,1]];bern=[]
    for i in range(degrees[0]+1):
        for j in range(degrees[1]+1):
            b=sum((v*angle_bound**(a+c)*Q(comb(i,a),comb(degrees[0],a))*Q(comb(j,c),comb(degrees[1],c)) for a,c,v in power if a<=i and c<=j),Q(0))
            assert b>=0,(sa,sc,order,owner,kind,i,j,b)
            bern.append([i,j,str(b)])
    return dict(sign_A=sa,sign_C=sc,order=order,owner=owner,kind=kind,degrees=degrees,power=[[a,c,str(v)] for a,c,v in power],bernstein=bern)
def expected(large=False):
    e=Q(2,5) if large else E
    cases=[]
    for sa,sc in itertools.product([1,-1],repeat=2):
        for order in (['A_ge_C','A_le_C'] if sa==sc else ['independent']):
            for owner in ['A','C']:
                for kind,p in polynomials(sa,sc,order,owner).items():cases.append(record(sa,sc,order,owner,kind,p,e))
    return dict(type='axis_pair_quadrant_dominance_constants_v2' if large else 'axis_pair_quadrant_dominance_constants_v1',angle_bound=str(e),both_y_upper=str(Y),cases=cases)
def verify(path):
    d=json.loads(Path(path).read_text());assert d['type'] in ['axis_pair_quadrant_dominance_constants_v1','axis_pair_quadrant_dominance_constants_v2'];assert d==expected(d['type']=='axis_pair_quadrant_dominance_constants_v2')
    out=dict(status='PASS_EXACT_AXIS_PAIR_QUADRANT_DOMINANCE_CONSTANTS',certificate_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),polynomials=len(d['cases']),coefficients=sum(len(r['bernstein']) for r in d['cases']))
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--large',action='store_true');ap.add_argument('--output',default='data/axis_pair_quadrant_dominance_constants.json');a=ap.parse_args()
    if not a.verify:Path(a.output).write_text(json.dumps(expected(a.large),indent=2)+'\n')
    print(json.dumps(verify(a.verify or a.output)))
if __name__=='__main__':main()
