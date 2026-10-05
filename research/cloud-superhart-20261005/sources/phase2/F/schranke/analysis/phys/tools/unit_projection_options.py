"""Exakte quadratische Projektionsschranke vor dem Taylor-Optionstest."""
from fractions import Fraction as Q
from axis_pair_normalform import possible as taylor_possible
from monotone_wall_push import boxes

def maximum(coeff,lo,hi):
    c0,c1,c2=coeff;xs=[lo,hi]
    if c2<0:
        x=-c1/(2*c2)
        if lo<=x<=hi:xs.append(x)
    value,x=max((c0+c1*x+c2*x*x,x) for x in xs)
    return dict(at=str(x),upper=str(value))
def projection_proof(b,i,j,opt):
    own=i if opt<4 else j;other=j if opt<4 else i;edge=opt%4;sigma=1 if edge%2==0 else -1
    dx=[b[other][0][0]-b[own][0][1],b[other][0][1]-b[own][0][0]];dy=[b[other][1][0]-b[own][1][1],b[other][1][1]-b[own][1][0]];records=[]
    for x in dx:
        for y in dy:
            coeff=[sigma*x-1,2*sigma*y,-sigma*x-1] if edge<2 else [sigma*y-1,-2*sigma*x,-sigma*y-1]
            m=maximum(coeff,*b[own][2]);records.append(dict(delta=[str(x),str(y)],coefficients=[str(c) for c in coeff],**m))
    if all(Q(r['upper'])<0 for r in records):return dict(option=opt,kind='unit_projection_quadratic',owner=own,parameter_interval=[str(v) for v in b[own][2]],vertices=records)
def possible(d,i,j):
    b=boxes(d);old=taylor_possible(d,i,j);oe={v['option']:v for v in old['excluded']};allowed=[];excluded=[]
    for opt in range(8):
        rec=projection_proof(b,i,j,opt)
        if rec is not None:excluded.append(rec)
        elif opt in oe:excluded.append(oe[opt])
        else:allowed.append(opt)
    return dict(pair=[i,j],allowed=allowed,excluded=excluded)
