"""Independent rational replay and direct edge-intersection checks.

No imports from the producer, old chord modules, trig libraries or optimizers.
Finite geometric cases supplement the written continuum proof; they do not replace it.
"""
from fractions import Fraction as F
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
j=json.loads((HERE/'certificate.json').read_text());c=j['certificate']
V=F(11689,2500);W=F(2289,2000);b=F(2000,2289)
q=F(7916471,8000000);eps=F(1,10**6);E=(W-1)**2/2
G=V-2-2*b;w0=1/G;D=V-1-F(5,2)*b-q;T=W*W-1
assert q==1-E-eps and D>=G/2
assert F(1)<W and W*W<2 and b<G<1 and 1<w0<W
assert 0<q<1-E and 2*D<W
assert 2*q>V-1-2*b and 2*q>V-2-b
# Multiply out denominators, independently of producer margin calculations.
assert W+G>2*D*(1+G*W)
assert (W+G-2*D*(1+G*W))/G==F(c['margins']['width_comparison'])
N=6*W-2*V+4*q-(4*V-14)*T
assert N>0 and 20*N>T
assert N/T==F(c['margins']['mass_surplus'])
assert 4*W*W-3>0 and (4*W*W-3)**2>5
for key,val in dict(V=V,W=W,b=b,q=q,E=E,G=G,w0=w0,D=D,T=T,epsilon=eps,
                    pinned_mass_lower=(6*W-2*V+4*q)/T).items():
    assert F(c[key])==val,key

# Four vertices of the ordered-slack simplex 0<=z1<=z2<=z3<=V-2-3b,
# plus its barycentre. Actual five-chains belong to this continuum simplex.
slack=V-2-3*b
assert slack>0
zrows=[(F(0),F(0),F(0)),(F(0),F(0),slack),(F(0),slack,slack),(slack,slack,slack)]
zrows.append(tuple(sum(z[i] for z in zrows)/4 for i in range(3)))

def polygon(t,sign=1,p=F(0)):
    cs=(1-t*t)/(1+t*t);sn=sign*2*t/(1+t*t)
    return [(p+(x*cs-y*sn)/2,(x*sn+y*cs)/2)
            for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]

def chord(P,x):
    if not min(v[0] for v in P)<x<max(v[0] for v in P):return F(0)
    ys=[]
    for a,bp in zip(P,P[1:]+P[:1]):
        if a[0]==bp[0]:continue
        r=(x-a[0])/(bp[0]-a[0])
        if 0<=r<=1:ys.append(a[1]+r*(bp[1]-a[1]))
    assert ys
    return max(ys)-min(ys)

params=list(map(F,['0','1/128','1/64','1/32','3/64','1/16','3/40','789/10000']))
mass_cases=0;pin_cases=0
for z in zrows:
    u=[1+F(2*k-1,2)*b+z[k-1] for k in (1,2,3)]
    probes=[q,(u[0]+u[1])/2,(u[1]+u[2])/2,V-q]
    assert all(0<probes[i+1]-probes[i]<q for i in range(3))
    offsets=[u[0]-q,(u[1]-u[0])/2,(u[1]-u[0])/2,
             (u[2]-u[1])/2,(u[2]-u[1])/2,V-q-u[2]]
    assert all(b/2<=d<=D for d in offsets)
    assert sum(offsets)==V-2*q
    for t in params:
        cs=(1-t*t)/(1+t*t);sn=2*t/(1+t*t);w=cs+sn
        assert cs*cs+sn*sn==1 and 1<=w<=W
        lo=w/2;hi=V-w/2
        positions={lo,hi}
        # All profile and unit-chord-window breakpoints, then interior controls.
        for x in probes:
            for a in [w/2,(cs-sn)/2,(w-(w*w-1))/2]:
                for p in (x-a,x+a):
                    if lo<=p<=hi:positions.add(p)
        points=sorted(positions)
        points += [(a+bp)/2 for a,bp in zip(points,points[1:])]
        for sign in (-1,1):
            for p in points:
                P=polygon(t,sign,p)
                assert sum(chord(P,x) for x in probes)>=1,(t,p,probes)
                mass_cases+=1
            if w>=w0:
                for d in offsets:
                    assert chord(polygon(t,sign),d)>=(W-2*d)/T
                    pin_cases+=1

# Negative control 1: the pinned lower-width hypothesis cannot be omitted.
assert D>F(1,2)
h=(W-2*D)/T
assert h>0 and chord(polygon(F(0)),D)==0
# Negative control 2: omitting the gap bound lets an axis square escape all probes.
bad_probes=list(map(F,['99/100','11/5','33/10','37/10']))
assert sum(chord(polygon(F(0),p=F(8,5)),x) for x in bad_probes)==0

# Replay the rejected numerical criterion examples without trusting their flags.
control_results=[]
for row in j['negative_controls']:
    v,w,e=map(F,[row['V'],row['W'],row['epsilon']])
    bb=1/w;ee=(w-1)**2/2;qq=1-ee-e;gg=v-2-2*bb;ww0=1/gg
    dd=max(v-1-F(5,2)*bb-qq,gg/2)
    tests={'widths':1<w and w*w<2,'epsilon':e>0,'q':0<qq<1-ee,
           'pin_range':bb<gg<1,'gaps':2*qq>v-1-2*bb and 2*qq>v-2-bb,
           'profile_positive':2*dd<w,'profile_comparison':w+gg>2*dd*(1+gg*w),
           'mass':6*w-2*v+4*qq>(4*v-14)*(w*w-1)}
    assert not all(tests.values())
    control_results.append({'W':str(w),'V':str(v),'epsilon':str(e),
                            'rejected_by':[k for k,ok in tests.items() if not ok]})
out={'status':'PASS','rational_constant_replay':'PASS','exact_nine_degree_comparison':'PASS',
     'direct_mass_geometry_cases':mass_cases,'direct_pin_geometry_cases':pin_cases,
     'geometric_negative_controls':2,'numerical_negative_controls':control_results,
     'pin_profile_counterexample_if_width_lower_bound_omitted':{'width':'1','offset':str(D),'actual_chord':'0','invalid_claimed_lower_bound':str(h)},
     'scope':'Rational replay plus finitely many exact geometry cases; standalone analytic proof covers the continuum and awaits independent author audit.'}
(HERE/'replay.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
