"""Rationale Bernsteinbelege: gemischte Aufwärtsachse erzwingt B oberhalb y=1."""
import argparse,hashlib,json
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from poly_core import add,scale,mul,constant as C,variable as V
DX=Q(4,29)
def polynomial(owner,case):
    s,v=V(0),V(1)
    if case=='negative_other':
        a,b=(s,scale(v,-1)) if owner=='A' else (scale(s,-1),v);aa=s;bb=v;box=[Q(2,5),Q(1,2)];rel_sign=1 if owner=='A' else -1
    elif case=='A_ge_B':a,b=add(s,mul(add(C(Q(2,5)),scale(s,-1)),v)),s;aa=a;bb=b;box=[Q(2,5),Q(1)];rel_sign=1
    else:a,b=s,add(s,mul(add(C(Q(1,2)),scale(s,-1)),v));aa=a;bb=b;box=[Q(2,5),Q(1)];rel_sign=-1
    Da,Db=add(C(1),mul(a,a)),add(C(1),mul(b,b));Ca,Cb=add(C(1),scale(mul(a,a),-1)),add(C(1),scale(mul(b,b),-1));Ha,Hb=add(Ca,scale(aa,2)),add(Cb,scale(bb,2));rel=add(mul(Ca,Cb),scale(mul(a,b),4),scale(mul(add(a,scale(b,-1)),add(C(1),mul(a,b))),2*rel_sign));co=Ca if owner=='A' else Cb;Do=Da if owner=='A' else Db;o=a if owner=='A' else b
    p=add(mul(mul(Ha,Db),co),mul(mul(Da,Db),Do),mul(rel,Do),scale(mul(mul(Hb,Da),co),-1),scale(mul(mul(Da,Db),co),-2),scale(mul(mul(o,Da),Db),4*DX))
    return p,box
def record(owner,case):
    p,box=polynomial(owner,case);power=sorted((dict(k).get(0,0),dict(k).get(1,0),v) for k,v in p.items());degree=[max((r[i] for r in power),default=0) for i in [0,1]];bern=[]
    for i in range(degree[0]+1):
        for j in range(degree[1]+1):
            x=sum((v*box[0]**a*box[1]**b*Q(comb(i,a),comb(degree[0],a))*Q(comb(j,b),comb(degree[1],b)) for a,b,v in power if a<=i and b<=j),Q(0));assert x>=0,(owner,case,i,j,x);bern.append([i,j,str(x)])
    return dict(owner=owner,case=case,parameter_upper=list(map(str,box)),degree=degree,power=[[a,b,str(v)] for a,b,v in power],bernstein=bern)
def expected():return dict(type='mixed_vertical_escape_constants_v1',angle_A_bound='2/5',angle_B_bound='1/2',dx_lower=str(DX),cases=[record(o,c) for o in ['A','B'] for c in ['negative_other','A_ge_B','A_le_B']])
def verify(path):
    d=json.loads(Path(path).read_text());assert d==expected();out=dict(status='PASS_EXACT_MIXED_VERTICAL_ESCAPE_CONSTANTS',certificate_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),cases=6,coefficients=sum(len(r['bernstein']) for r in d['cases']));Path(path).with_name(Path(path).stem+'_python_verify.json').write_text(json.dumps(out,indent=2)+'\n');return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--verify');ap.add_argument('--output',default='data/mixed_vertical_escape_constants.json');a=ap.parse_args()
    if not a.verify:Path(a.output).write_text(json.dumps(expected(),indent=2)+'\n')
    print(json.dumps(verify(a.verify or a.output)))
if __name__=='__main__':main()
