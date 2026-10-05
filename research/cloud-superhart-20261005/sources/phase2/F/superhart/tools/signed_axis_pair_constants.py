"""Zwölf Bernsteinbelege der Paarersetzung für beide kleinen Neigungsvorzeichen."""
import argparse,hashlib,json,itertools
from pathlib import Path
from fractions import Fraction as Q
from math import comb
from poly_core import add,scale,constant,variable,mul
E=Q(1,100);CYMAX=Q(3,5)
def numerator(sa,sc,order,owner,cymax=CYMAX):
    s,d=variable(0),variable(1)
    av,cv=((add(s,d),s) if order=='A_ge_C' else (s,add(s,d))) if order!='independent' else (s,d)
    a,c=scale(av,sa),scale(cv,sc);aa,cc=mul(a,a),mul(c,c)
    Da,Dc=add(constant(1),aa),add(constant(1),cc);Ca,Cc=add(constant(1),scale(aa,-1)),add(constant(1),scale(cc,-1))
    Ha,Hc=add(Ca,scale(av,2)),add(Cc,scale(cv,2));o=a if owner=='A' else c;os=sa if owner=='A' else sc;Do=Da if owner=='A' else Dc;ko=add(constant(1),scale(mul(o,o),-1))
    rel=add(mul(Ca,Cc),scale(mul(a,c),4),scale(mul(add(a,scale(c,-1)),add(constant(1),mul(a,c))),2*(sa*(1 if order=='A_ge_C' else -1) if sa==sc else sa)))
    N=add(mul(mul(Hc,Da),ko),scale(mul(mul(o,Hc),Da),2) if os==1 else scale(mul(mul(o,Da),Dc),4*cymax),scale(mul(mul(o,Ha),Dc),-2),mul(add(mul(Da,Dc),rel),Do))
    return add(N,scale(mul(mul(Ca,Dc),ko),2),scale(mul(mul(Da,Dc),ko),-5)) if sa==1 else add(N,scale(mul(mul(Ca,Dc),ko),5),scale(mul(mul(a,Dc),ko),-2),scale(mul(mul(Da,Dc),ko),-8))
def record(sa,sc,order,owner,angle_bound=E,cymax=CYMAX):
    p=numerator(sa,sc,order,owner,cymax);degrees=[max((dict(k).get(i,0) for k in p),default=0) for i in range(2)];power={(dict(k).get(0,0),dict(k).get(1,0)):v for k,v in p.items()};bern=[]
    for i in range(degrees[0]+1):
        for j in range(degrees[1]+1):
            b=sum((v*angle_bound**(a+c)*Q(comb(i,a),comb(degrees[0],a))*Q(comb(j,c),comb(degrees[1],c)) for (a,c),v in power.items() if a<=i and c<=j),Q(0));assert b>=0;bern.append([i,j,str(b)])
    return dict(sign_A=sa,sign_C=sc,order=order,owner=owner,degrees=degrees,power=[[a,c,str(v)] for (a,c),v in sorted(power.items())],bernstein=bern)
def expected(wide=False):return dict(type='signed_axis_pair_dominance_constants_v2' if wide else 'signed_axis_pair_dominance_constants_v1',angle_bound=str(Q(17,100) if wide else E),corner_y_upper=str(Q(4,5) if wide else CYMAX),cases=[record(sa,sc,k,o,Q(17,100) if wide else E,Q(4,5) if wide else CYMAX) for sa,sc in itertools.product([1,-1],repeat=2) for k in (['A_ge_C','A_le_C'] if sa==sc else ['independent']) for o in ['A','C']])
def verify(path):
    d=json.loads(Path(path).read_text());assert d['type'] in ['signed_axis_pair_dominance_constants_v1','signed_axis_pair_dominance_constants_v2'];assert d==expected(d['type']=='signed_axis_pair_dominance_constants_v2')
    out=dict(status='PASS_EXACT_SIGNED_AXIS_PAIR_DOMINANCE_CONSTANTS',certificate_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),cases=12,coefficients=sum(len(r['bernstein']) for r in d['cases']))
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--wide',action='store_true');ap.add_argument('--output',default='data/signed_axis_pair_dominance_constants.json');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    p=Path(a.output);p.write_text(json.dumps(expected(a.wide),indent=2)+'\n');print(json.dumps(verify(p)))
if __name__=='__main__':main()
