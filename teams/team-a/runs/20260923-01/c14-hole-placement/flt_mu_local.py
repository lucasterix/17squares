"""HEURISTIC discovery only (floats). Restricted minima of area(T cap G_per):
 mu_row: T meets band boxes (positive area) in only ONE band row;
 mu_box: T meets only ONE band box.
Periodic grid, all centres (superset of container positions)."""
import math, sys
from flt_mu_scan import clip, area
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
def square(cx,cy,t):
    c,sn=math.cos(t),math.sin(t)
    return [(cx+u*c-v*sn, cy+u*sn+v*c) for (u,v) in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def pieces(P):
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    out={}
    for k in range(math.floor((min(xs)-s)/s),math.floor(max(xs)/s)+1):
        Q=clip(clip(P,0,k*s+d,True),0,(k+1)*s,False)
        if len(Q)<3: continue
        for l in range(math.floor((min(ys)-s)/s),math.floor(max(ys)/s)+1):
            R=clip(clip(Q,1,l*s+d,True),1,(l+1)*s,False)
            if len(R)>=3:
                a=area(R)
                if a>1e-13: out[(k,l)]=a
    return out
def val(P,mode):
    pc=pieces(P)
    tot=sum(pc.values())
    if mode=='row':
        rows={l for (k,l) in pc}
        return tot if len(rows)<=1 else 9.0
    if mode=='box':
        return tot if len(pc)<=1 else 9.0
    return tot
def mu(t,mode,N=60):
    best=(9,None)
    for i in range(N):
        for j in range(N):
            cx=s*i/N; cy=s*j/N
            a=val(square(cx,cy,t),mode)
            if a<best[0]: best=(a,(cx,cy))
    a,(cx,cy)=best; st=s/N
    while st>1e-6:
        imp=False
        for dx,dy in ((st,0),(-st,0),(0,st),(0,-st),(st,st),(-st,-st),(st,-st),(-st,st)):
            b=val(square(cx+dx,cy+dy,t),mode)
            if b<a: a,cx,cy,imp=b,cx+dx,cy+dy,True
        if not imp: st/=2
    return a,(cx%s,cy%s)
if __name__=='__main__':
    mode=sys.argv[1]
    for deg in [float(x) for x in sys.argv[2:]]:
        a,c=mu(math.radians(deg),mode)
        print(f"{mode} {deg:6.2f} {a:.6f} at ({c[0]:.4f},{c[1]:.4f})",flush=True)
