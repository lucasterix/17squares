"""Exakte Obergrenze mit erhaltener negativer quadratischer Krümmung."""
from fractions import Fraction as Q
from poly_core import add,scale,interval

def axis_max(a,b,r):
    if b<0:
        x=-a/(2*b)
        if -r<=x<=r:return -a*a/(4*b)
    return b*r*r+abs(a)*r

def combined_polynomial(jets,weights):
    assert len(jets)==len(weights)
    p={}
    for row,w in zip(jets,weights):
        assert w>=0
        if w:p=add(p,scale(row.p,w))
    return p

def upper(jets,weights,radii,young=False):
    assert all(r>=0 for r in radii)
    p=combined_polynomial(jets,weights);a={};b={};rest={};cross=[];constant=p.get((),Q(0))
    for key,value in p.items():
        if not key:continue
        if len(key)==1 and key[0][1]==1:a[key[0][0]]=value
        elif len(key)==1 and key[0][1]==2:b[key[0][0]]=value
        elif len(key)==2 and all(n==1 for _,n in key):cross.append((key[0][0],key[1][0],value))
        else:rest[key]=value
    extra=Q(0)
    for i,j,value in cross:
        if not radii[i] or not radii[j]:continue
        if young:
            b[i]=b.get(i,Q(0))+abs(value)*radii[j]/(2*radii[i])
            b[j]=b.get(j,Q(0))+abs(value)*radii[i]/(2*radii[j])
        else:extra+=abs(value)*radii[i]*radii[j]
    return constant+extra+sum((axis_max(a.get(i,Q(0)),b.get(i,Q(0)),radii[i]) for i in set(a)|set(b)),Q(0))+interval(rest,radii)[1]
