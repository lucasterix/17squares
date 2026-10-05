"""Exakte Eliminierung einer bewiesenen Wandkontaktkoordinate.

Bei x=m+kappa*h(t) werden Nenner 1+t² nur positiv multipliziert/dividiert.
Die Transformation ist ausschließlich unter den expliziten Kontakten gültig.
"""
from fractions import Fraction as F
from poly_core import add,scale,constant,variable,mul,vectors

def power(p,n):
    out=constant(1)
    for _ in range(n):out=mul(out,p)
    return out

def divide_denominator(p,index):
    """Genau durch 1+t_index² teilen, falls jedes Restpolynom teilbar ist."""
    if not p:return None
    groups={}
    for key,v in p.items():
        powers=dict(key);degree=powers.pop(index,0);rest=tuple(sorted(powers.items()))
        groups.setdefault(rest,{})[degree]=v
    out={}
    for rest,coefficients in groups.items():
        a=coefficients.copy();q={}
        while a and max(a)>=2:
            k=max(a);v=a[k];q[k-2]=q.get(k-2,F(0))+v
            for degree in [k,k-2]:
                a[degree]=a.get(degree,F(0))-v
                if not a[degree]:del a[degree]
        if a:return None
        for degree,v in q.items():
            if v:out[tuple(sorted(rest+(((index,degree),) if degree else ())))]=v
    return out

def substitute(p,contacts):
    for rec in contacts:
        i=rec['square'];axis=3*i+rec['axis'];max_power=max((dict(key).get(axis,0) for key in p),default=0)
        if not max_power:continue
        den,u,v=vectors(i)
        numerator=add(scale(den,F(rec['m'])),scale(add(u[0],scale(u[1],rec['sigma'])),F(rec['kappa'],2)))
        out={}
        for key,value in p.items():
            powers=dict(key);degree=powers.pop(axis,0)
            term={tuple(sorted(powers.items())):value}
            out=add(out,mul(mul(term,power(numerator,degree)),power(den,max_power-degree)))
        p=out
    for rec in contacts:
        while p:
            q=divide_denominator(p,3*rec['square']+2)
            if q is None:break
            p=q
    return p
