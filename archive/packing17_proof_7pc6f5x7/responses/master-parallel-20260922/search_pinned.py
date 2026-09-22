"""Heuristic discovery only. No positive result from this search is a proof.

Look for a SINGLE square satisfying pinned gaps, M+, one constant missing
row and monotone missing columns, yet missing every midpoint-phase probe.
Any found configuration must be replayed with exact arithmetic separately.
"""
import math, json, time
from pathlib import Path
V=11689/2500; s=3937/4000; d=V-4*s; g=V-4
I=(d,s); mid=(d+s)/2
C=[(k*s+d,(k+1)*s) for k in range(4)]
B=[(k+g,k+1) for k in range(4)]
tol=1e-10

def intersect(a,b):
    lo,hi=max(a[0],b[0]),min(a[1],b[1])
    return (lo,hi) if hi-lo>tol else None

def footprint(poly,bands,axis):
    out=[]
    for lo,hi in bands:
        values=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            if lo<=a[axis]<=hi: values.append(a[1-axis])
            for edge in (lo,hi):
                if (a[axis]<edge<b[axis]) or (b[axis]<edge<a[axis]):
                    t=(edge-a[axis])/(b[axis]-a[axis])
                    values.append(a[1-axis]+t*(b[1-axis]-a[1-axis]))
        if values and max(values)-min(values)>tol:
            out.append((min(values),max(values)))
    return out

def check(px,py,c,t,r):
    w=c+abs(t)
    P=[(px+a*c-b*t,py+a*t+b*c)
       for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    # Constant missing row, pinned gaps and individual M+.
    fy=w-g*2*c*abs(t)
    Y=footprint(P,B,0)+[(py-fy/2,py+fy/2)]
    if any(intersect(iv,C[l]) for l in range(4) if l!=r for iv in Y):
        return None
    X=footprint(P,B,1)+[(px-fy/2,px+fy/2)]
    forced=[]
    for k in range(4):
        pieces=[v for iv in X if (v:=intersect(iv,C[k]))]
        forced.append(None if not pieces else
                      (min(v[0] for v in pieces)-k*s,
                       max(v[1] for v in pieces)-k*s))
    if any(forced[k][1]>forced[l][0]+tol
           for k in range(4) for l in range(k+1,4)
           if forced[k] and forced[l]):
        return None
    hit=[]
    for k in range(4):
        dx,dy=mid+k*s-px,mid+r*s-py
        if max(abs(c*dx+t*dy),abs(-t*dx+c*dy)) < .5-tol:
            hit.append(k)
    return dict(centre=[px,py],frame=[c,t],row=r,forced=forced,midpoint_hits=hit)

start=time.time(); tested=0; feasible=0; bad=[]; ranges={}
for m in range(-20,21):
    # Rational half-angle parametrization, |t_angle| <= about 44 degrees.
    z=m/50; c=(1-z*z)/(1+z*z); t=2*z/(1+z*z); w=c+abs(t)
    for r in (0,1):
        for ix in range(91):
            px=w/2+(V-w)*ix/90
            for iy in range(41):
                fat=w-g*2*c*abs(t)
                py=r*s+ fat/2 +(s+d-fat)*iy/40
                if not w/2<=py<=V-w/2: continue
                tested+=1
                result=check(px,py,c,t,r)
                if result is not None:
                    feasible+=1
                    if not result['midpoint_hits']:
                        result['half_angle_parameter']=z
                        result['grid_indices']=[ix,iy]
                        bad.append(result)
                        if len(bad)>=5: break
            if len(bad)>=5: break
        if len(bad)>=5: break
    if len(bad)>=5: break
result=dict(status="HEURISTIC_ONLY",tested=tested,feasible=feasible,
            counterexample_candidates=bad,seconds=time.time()-start)
path=Path(__file__).with_name('pinned_search.json')
path.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
