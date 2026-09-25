"""Exact finite controls; the continuum theorem uses the analytic proof."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import random

BASE = Path(__file__).resolve().parent

def frame(q):
    return ((1-q*q)/(1+q*q), 2*q/(1+q*q))

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def support(q,n):
    c,s=frame(q)
    return (abs(n[0]*c+n[1]*s)+abs(-n[0]*s+n[1]*c))/2

def separated(p,a,q,b):
    d=[q[k]-p[k] for k in range(2)]
    ca,sa=frame(a);cb,sb=frame(b)
    return any(abs(dot(d,n))>=support(a,n)+support(b,n)
               for n in [(ca,sa),(-sa,ca),(cb,sb),(-sb,cb)])

def rows(x,y,z,t,q,r):
    w=(1+q*r)*(1+q*r+abs(r-q))
    return [x*(1+q*q)-(1+abs(q)),
            x*(1-q*q)+2*y*q-(1+abs(q)),
            t*(1+r*r)-(1+abs(r)),
            t*(1-r*r)-2*z*r-(1+abs(r)),
            ((x-z)*(1-q*q)+2*(y-t)*q)*(1+r*r)-w,
            ((x-z)*(1-r*r)+2*(y-t)*r)*(1+q*q)-w]

def physical_rows(x,y,z,t,q,r):
    cq,sq=frame(q);cr,sr=frame(r)
    hq=(1+cq+abs(sq))/2;hr=(1+cr+abs(sr))/2
    d=(x-z,y-t)
    return [x-hq, x*cq+y*sq-hq,t-hr,t*cr-z*sr-hr,
            dot(d,(cq,sq))-support(q,(cq,sq))-support(r,(cq,sq)),
            dot(d,(cr,sr))-support(q,(cr,sr))-support(r,(cr,sr))]

def main():
    rng=random.Random(25092503)
    checks=0; owner_hits=0
    for _ in range(1200):
        x=1+F(rng.randrange(0,120),1000)
        t=1+F(rng.randrange(0,120),1000)
        y=F(rng.randrange(1,500),1000)
        z=F(rng.randrange(1,500),1000)
        q=F(rng.randrange(-160,161),1000)
        r=F(rng.randrange(-160,161),1000)
        a=rows(x,y,z,t,q,r);b=physical_rows(x,y,z,t,q,r)
        scales=[1+q*q,1+q*q,1+r*r,1+r*r,
                (1+q*q)*(1+r*r),(1+q*q)*(1+r*r)]
        assert all(aa==bb*scale for aa,bb,scale in zip(a,b,scales))
        checks+=6
        if a[1]>=0 and a[4]>=0:
            assert x*t-y*z>=t+z*(t-y)/(2*t+1)
            owner_hits+=1
    controls=[]
    for name,points in [
        ('sharp_common_frame',[(0,0),(1,0),(F(1,2),1)]),
        ('repeated_owner',[(0,0),(F(11,10),F(1,10)),(F(1,10),F(11,10))])]:
        pts=[tuple(map(F,p)) for p in points]
        d2=[]
        for i in range(3):
            for j in range(i):
                assert separated(pts[i],F(0),pts[j],F(0))
                ds=sum((pts[i][k]-pts[j][k])**2 for k in range(2))
                assert 1<=ds<=2
                d2.append(str(ds))
        x,y=pts[1];z,t=pts[2]
        det=x*t-y*z
        controls.append(dict(name=name,points=[[str(v) for v in p] for p in pts],
                             squared_distances=d2,twice_area=str(det)))
        if name=='repeated_owner':
            aa=rows(x,y,z,t,F(0),F(0))
            assert aa[1]>=0 and aa[4]>=0
            assert t+z*(t-y)/(2*t+1)==F(181,160)<det==F(6,5)
    assert F(1)-3*F(4,25)-F(4,25)**2-F(4,25)**3==F(7661,15625)>0
    assert F(609,641)/2-F(9,8)*F(200,641)==F(159,1282)>0
    assert F(255625,410881)>F(3,5)
    assert (1-F(4,25))/(1+F(4,25)**2)>F(4,5)
    assert 2/(1-F(4,25))==F(50,21)
    assert F(50,21)*F(5,16)==F(125,168)<1
    assert F(11689-2500,2500)**2==F(84437721,6250000)<14
    for _ in range(500):
        x=1+F(rng.randrange(0,120),1000)
        t=1+F(rng.randrange(0,120),1000)
        y=F(rng.randrange(1,500),1000)
        z=F(rng.randrange(1,500),1000)
        e=x-1;K=F(50,21);D=x*t-y*z
        assert z-e*(1+K*(t-y))==(1-K*y)*(z-e)+K*(t-D)
        u=F(rng.randrange(1,161),1000)
        c,s=frame(u)
        assert c*(1+c+s)/2-1==u*(1-3*u-u*u-u**3)/(1+u*u)**2
    out=dict(status='PASS_EXACT_FORMULAS_AND_CONTROLS_ANALYTIC_THEOREM_AWAITING_AUDIT',
             randomized_rational_row_identities=checks,
             random_repeated_owner_instances=owner_hits,
             controls=controls,additional_algebraic_identities=1000,
             unresolved_geometric_branches_in_author_proof=0,
             continuum_proof='TRIANGLE_PORTS.tex; non-author audit pending',
             author_proof_complete=True,independent_audit_complete=False,
             global_bound_change=None,
             code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (BASE/'CHECKS.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
