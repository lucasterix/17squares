"""HEURISTIC discovery only (floats). Periodic band grid G_per (period s): minimal
area(T cap G_per) over ALL centres (superset of container positions) for signed tilt t."""
import math, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
from flt_mu_scan import clip, area
def square(cx,cy,t):
    c,sn=math.cos(t),math.sin(t)
    return [(cx+u*c-v*sn, cy+u*sn+v*c) for (u,v) in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5))]
def garea(P):
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    tot=0
    kx0=math.floor((min(xs)-d)/s)-1; kx1=math.floor(max(xs)/s)+1
    ky0=math.floor((min(ys)-d)/s)-1; ky1=math.floor(max(ys)/s)+1
    for k in range(kx0,kx1+1):
        Q=clip(clip(P,0,k*s+d,True),0,(k+1)*s,False)
        if len(Q)<3: continue
        for l in range(ky0,ky1+1):
            R=clip(clip(Q,1,l*s+d,True),1,(l+1)*s,False)
            if len(R)>=3: tot+=area(R)
    return tot
def mu_per(t,N=50):
    best=(9,None)
    for i in range(N):
        for j in range(N):
            cx=s*i/N; cy=s*j/N
            a=garea(square(cx,cy,t))
            if a<best[0]: best=(a,(cx,cy))
    a,(cx,cy)=best; st=s/N
    while st>1e-6:
        imp=False
        for dx,dy in ((st,0),(-st,0),(0,st),(0,-st),(st,st),(-st,-st),(st,-st),(-st,st)):
            b=garea(square(cx+dx,cy+dy,t))
            if b<a: a,cx,cy,imp=b,cx+dx,cy+dy,True
        if not imp: st/=2
    return a,(cx%s,cy%s)
if __name__=='__main__':
    print("h^2=%.6f 2h^2/3=%.6f h^2/2=%.6f"%(h*h,2*h*h/3,h*h/2))
    degs=[float(x) for x in sys.argv[1:]] or [0,2,4,5,5.5,6,7,8,9,10,10.5,11,11.5,12,13,14,16,18,20,22,24,25,26,27,28]
    for deg in degs:
        a,c=mu_per(math.radians(deg))
        print(f"{deg:6.2f} mu_per~{a:.6f} at ({c[0]:.4f},{c[1]:.4f})",flush=True)
