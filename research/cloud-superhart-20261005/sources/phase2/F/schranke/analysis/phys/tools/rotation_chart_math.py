"""Rationale globale Koordinatendrehung; individuelle Vierteldrehung ist
nur eine andere Darstellung desselben Einheitsquadrats, keine Posenänderung.
"""
from fractions import Fraction as Q
from poly_core import add,scale,constant,variable,mul,vectors

def reconstruct(rec,n,T):
    assert set(rec)=={'type','p','physical_center','physical_radii','quarterturns'}
    assert rec['type']=='rational_coordinate_rotation_v1'
    p=Q(rec['p']);assert 0<p<Q(1,2)
    c=list(map(Q,rec['physical_center']));r=list(map(Q,rec['physical_radii']))
    assert len(c)==len(r)==3*n and min(r)>=0 and len(rec['quarterturns'])==n
    cp=(1-p*p)/(1+p*p);sp=2*p/(1+p*p);out=[]
    for i,q in enumerate(rec['quarterturns']):
        assert type(q) is int and q in [0,1]
        b=[[c[3*i+k]-r[3*i+k],c[3*i+k]+r[3*i+k]] for k in range(3)]
        assert -Q(1,2)<=b[2][0]<=b[2][1]<=Q(1,2)
        pts=[(cp*(x-T/2)+sp*(y-T/2),-sp*(x-T/2)+cp*(y-T/2)) for x in b[0] for y in b[1]]
        def tilt(t):
            a,b=(t,Q(1)) if q==0 else (t+1,1-t)
            assert b>0 and b+p*a>0
            return (a-p*b)/(b+p*a)
        a,b=map(tilt,b[2]);assert -Q(1,2)<=a<=b<=Q(1,2)
        out.append([[min(v[k] for v in pts),max(v[k] for v in pts)] for k in range(2)]+[[a,b]])
    center=[sum(axis)/2 for b in out for axis in b];radii=[(axis[1]-axis[0])/2 for b in out for axis in b]
    return center,radii

def context(i,rec,T):
    p=Q(rec['p']);cp=(1-p*p)/(1+p*p);sp=2*p/(1+p*p)
    X,Y=variable(3*i),variable(3*i+1)
    coords=[add(constant(T/2),scale(X,cp),scale(Y,-sp)),add(constant(T/2),scale(X,sp),scale(Y,cp))]
    d,u,v=vectors(i)
    U=[add(scale(u[0],cp),scale(u[1],-sp)),add(scale(u[0],sp),scale(u[1],cp))]
    V=[add(scale(v[0],cp),scale(v[1],-sp)),add(scale(v[0],sp),scale(v[1],cp))]
    rows=[]
    for sigma in [-1,1]:
        for tau in [-1,1]:
            for axis in [0,1]:
                corner=scale(add(scale(U[axis],sigma),scale(V[axis],tau)),Q(1,2))
                rows.extend([add(mul(coords[axis],d),corner),add(mul(add(constant(T),scale(coords[axis],-1)),d),scale(corner,-1))])
    for axis in [0,1]:
        c=Q(rec['physical_center'][3*i+axis]);r=Q(rec['physical_radii'][3*i+axis])
        rows.extend([add(coords[axis],constant(-c+r)),add(constant(c+r),scale(coords[axis],-1))])
    return rows
