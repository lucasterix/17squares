"""Vier rationale Bernsteinbelege einer lokalen Zweiquadrat-Normalform."""
import argparse,hashlib,json
from pathlib import Path
from fractions import Fraction as Q
from math import comb
from poly_core import add,scale,constant,variable,mul
E=Q(1,100)
def numerator(owner,order):
    s,d=variable(0),variable(1)
    a,c=(add(s,d),s) if order=='A_ge_C' else (s,add(s,d))
    aa,cc=mul(a,a),mul(c,c);Da,Dc=add(constant(1),aa),add(constant(1),cc)
    ca,ccos=add(constant(1),scale(aa,-1)),add(constant(1),scale(cc,-1))
    ha,hc=add(ca,scale(a,2)),add(ccos,scale(c,2))
    o=a if owner=='A' else c;Do=Da if owner=='A' else Dc;ko=add(constant(1),scale(mul(o,o),-1))
    cosdiff=add(mul(ca,ccos),scale(mul(a,c),4))
    sindiff=scale(mul(add(a,scale(c,-1)),add(constant(1),mul(a,c))),2)
    rel=add(cosdiff,scale(sindiff,1 if order=='A_ge_C' else -1))
    return add(mul(mul(hc,Da),ko),scale(mul(mul(o,hc),Da),2),scale(mul(mul(o,ha),Dc),-2),
               mul(add(mul(Da,Dc),rel),Do),scale(mul(mul(ca,Dc),ko),2),scale(mul(mul(Da,Dc),ko),-5))
def record(owner,order):
    p=numerator(owner,order);degrees=[max((dict(k).get(i,0) for k in p),default=0) for i in range(2)]
    power={(dict(k).get(0,0),dict(k).get(1,0)):v for k,v in p.items()}
    bern=[]
    for i in range(degrees[0]+1):
        for j in range(degrees[1]+1):
            b=sum((v*E**(a+c)*Q(comb(i,a),comb(degrees[0],a))*Q(comb(j,c),comb(degrees[1],c)) for (a,c),v in power.items() if a<=i and c<=j),Q(0))
            bern.append([i,j,str(b)])
    assert all(Q(v)>=0 for i,j,v in bern),('negative Bernstein coefficient',owner,order,min(Q(v) for i,j,v in bern))
    return dict(owner=owner,order=order,degrees=degrees,power=[[a,c,str(v)] for (a,c),v in sorted(power.items())],bernstein=bern)
def expected():return dict(type='axis_pair_dominance_constants_v1',angle_bound=str(E),cases=[record(o,k) for o in ['A','C'] for k in ['A_ge_C','A_le_C']])
def verify(path):
    d=json.loads(Path(path).read_text());assert d==expected()
    out=dict(status='PASS_EXACT_AXIS_PAIR_DOMINANCE_CONSTANTS',certificate_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),cases=4,coefficients=sum(len(r['bernstein']) for r in d['cases']))
    Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--output',default='data/axis_pair_dominance_constants.json');a=ap.parse_args()
    if a.verify:print(json.dumps(verify(a.verify)));return
    p=Path(a.output);p.write_text(json.dumps(expected(),indent=2)+'\n');print(json.dumps(verify(p)))
if __name__=='__main__':main()
