"""Independent exact replay of the family-A endpoint counterexample.

No imports from the producer: separation uses SAT, footprint projections use
edge-line intersections (not polygon clipping). Every decision uses Fraction.
The reflected pair is a regression for necessary conditions, NOT a packing.
"""
from fractions import Fraction as F
import json
from pathlib import Path

V, s, d, gamma = F(11689,2500), F(3937,4000), F(3693,5000), F(1689,2500)
C = [(k*s+d,(k+1)*s) for k in range(4)]
B = [(j+gamma,F(j+1)) for j in range(4)]
assert V == 4*s+d and gamma == V-4

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def square(z,u,v):
    assert dot(u,u)==dot(v,v)==1 and dot(u,v)==0
    return [tuple(z[i]+a*u[i]/2+b*v[i]/2 for i in range(2))
            for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def rect(x,y): return [(x[0],y[0]),(x[1],y[0]),(x[1],y[1]),(x[0],y[1])]
def separation(P,Q,axes):
    gaps=[]
    for n in axes:
        p=[dot(t,n) for t in P]; q=[dot(t,n) for t in Q]
        gaps.append(max(min(q)-max(p),min(p)-max(q)))
    i=max(range(len(axes)),key=lambda i:gaps[i])
    return gaps[i],axes[i]
def band_projection(P,axis,band):
    other=1-axis; lo,hi=band
    if not (min(p[other] for p in P)<hi and max(p[other] for p in P)>lo):
        return None
    pts=[p for p in P if lo<=p[other]<=hi]
    for a,b in zip(P,P[1:]+P[:1]):
        if a[other]==b[other]: continue
        for h in (lo,hi):
            t=(h-a[other])/(b[other]-a[other])
            if 0<=t<=1:
                pts.append(tuple(a[i]+t*(b[i]-a[i]) for i in range(2)))
    assert pts
    z=[p[axis] for p in pts]
    return min(z),max(z)
def footprint(P,axis):
    intervals=sorted(t for band in B if (t:=band_projection(P,axis,band)) is not None)
    joined=[]
    for lo,hi in intervals:
        assert lo<hi
        if joined and lo<joined[-1][1]:
            joined[-1]=(joined[-1][0],max(joined[-1][1],hi))
        else: joined.append((lo,hi))
    assert len(joined)==1
    return joined[0]
def chord(P,axis,level):
    other=1-axis; out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        if a[other]==b[other]:
            if a[other]==level: out.extend((a[axis],b[axis]))
        else:
            t=(level-a[other])/(b[other]-a[other])
            if 0<=t<=1: out.append(a[axis]+t*(b[axis]-a[axis]))
    return (min(out),max(out)) if out else None
def audit(z,u,v,k,r):
    P=square(z,u,v)
    assert all(0<=t<=V for p in P for t in p)
    axes=[(F(1),F(0)),(F(0),F(1)),u,v]
    certificates=[]
    for i in range(4):
        for j in range(4):
            tests=[]
            if i!=k: tests.append(('C x B',rect(C[i],B[j])))
            if j!=r: tests.append(('B x C',rect(B[i],C[j])))
            for name,R in tests:
                gap,axis=separation(P,R,axes)
                assert gap>=0,(name,i,j,gap)
                certificates.append({'rectangle':name,'indices':[i,j],'gap':gap,'axis':axis})
    assert len(certificates)==24
    fx,fy=footprint(P,0),footprint(P,1)
    classes=lambda z:[i for i,(a,b) in enumerate(C) if z[0]<b and z[1]>a]
    assert classes(fx)==[k] and classes(fy)==[r]
    S=(max(fx[0],C[k][0])-k*s,min(fx[1],C[k][1])-k*s)
    assert d<=S[0]<S[1]<=s
    return P,{'centre':z,'u':u,'v':v,'class':[k,r],'Fx':fx,'Fy':fy,'S':S,
              'pinned_rectangles':certificates}

u=(F(21,29),F(20,29)); v=(-u[1],u[0])
z=(F(4556719,3364000),F(112277907,33640000))
P,audit1=audit(z,u,v,1,3)
assert audit1['S']==(d,F(592633,800000))
assert audit1['S'][1]<s
# Reflect horizontally: class 2 and the same row 3.
z2=(V-z[0],z[1]); u2=(u[0],-u[1]); v2=(-u2[1],u2[0])
Q,audit2=audit(z2,u2,v2,2,3)
assert audit2['S']==(s+d-audit1['S'][1],s)
gap,axis=separation(P,Q,[(F(1),F(0)),(F(0),F(1)),u,v,u2,v2])
assert gap>0
cutoff=(s+d)/2
assert audit1['S'][1]<cutoff<audit2['S'][0]
# Thus kappa=1 before cutoff and kappa=2 after cutoff is compatible
# with both pinned conditions, and the squares have disjoint interiors.
# It does NOT pass the joint horizontal chord budget on a full row.
level=F(59,20)
assert C[2][0]<level<C[2][1]
ch1,ch2=chord(P,0,level),chord(Q,0,level)
assert ch1 and ch2
total=(ch1[1]-ch1[0])+(ch2[1]-ch2[0])
assert total>gamma
data={'status':'PASS','single':audit1,'reflected':audit2,
      'endpoint_conjecture_deficit':s-audit1['S'][1],
      'separation':{'gap':gap,'axis':axis},'monotone_kappa_cutoff':cutoff,
      'joint_budget_failure':{'row':2,'y':level,'chords':[ch1,ch2],
                              'total_length':total,'budget':gamma,'excess':total-gamma},
      'scope':'Single endpoint counterexample and pinned/phase pair witness; NOT M+ or packing.'}
encoded=json.dumps(data,default=str,indent=2)+'\n'
Path(__file__).with_name('phase_witness_certificate.json').write_text(encoded)
print(json.dumps({k:v for k,v in data.items() if k not in ('single','reflected')},default=str,indent=2))
