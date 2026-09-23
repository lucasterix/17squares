"""HEURISTIC discovery only (floats): mu(t) = min over positions of area(T cap G),
G = union of the 16 band boxes C_k x C_l, T a unit square of tilt t inside [0,V]^2."""
import math, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; gam=V-4
bands=[(k*s+d,(k+1)*s) for k in range(4)]
def square(cx,cy,t):
    c,sn=math.cos(t),math.sin(t)
    pts=[]
    for (u,v) in ((.5,.5),(-.5,.5),(-.5,-.5),(.5,-.5)):
        pts.append((cx+u*c-v*sn, cy+u*sn+v*c))
    return pts
def clip(poly,axis,val,keep_ge):
    out=[]; n=len(poly)
    for i in range(n):
        P=poly[i]; Q=poly[(i+1)%n]
        pin=(P[axis]>=val) if keep_ge else (P[axis]<=val)
        qin=(Q[axis]>=val) if keep_ge else (Q[axis]<=val)
        if pin: out.append(P)
        if pin!=qin:
            tt=(val-P[axis])/(Q[axis]-P[axis])
            out.append((P[0]+tt*(Q[0]-P[0]),P[1]+tt*(Q[1]-P[1])))
    return out
def area(poly):
    a=0
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        a+=x1*y2-x2*y1
    return abs(a)/2
def band_area(cx,cy,t):
    P=square(cx,cy,t); tot=0
    for (x0,x1) in bands:
        Q=clip(clip(P,0,x0,True),0,x1,False)
        if len(Q)<3: continue
        for (y0,y1) in bands:
            R=clip(clip(Q,1,y0,True),1,y1,False)
            if len(R)>=3: tot+=area(R)
    return tot
def mu(t,N=120):
    w=math.cos(t)+math.sin(t)
    lo=w/2; hi=V-w/2
    best=(9,None)
    # period s: search one period plus walls: use full grid
    for i in range(N+1):
        cx=lo+(hi-lo)*i/N
        for j in range(N+1):
            cy=lo+(hi-lo)*j/N
            a=band_area(cx,cy,t)
            if a<best[0]: best=(a,(cx,cy))
    # refine
    a,(cx,cy)=best; step=(hi-lo)/N
    for _ in range(40):
        imp=False
        for dx,dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
            nx,ny=min(hi,max(lo,cx+dx)),min(hi,max(lo,cy+dy))
            b=band_area(nx,ny,t)
            if b<a: a,cx,cy,imp=b,nx,ny,True
        if not imp: step/=2
    return a,(cx,cy)
if __name__=='__main__':
    print("2h^2=",2*h*h," h^2=",h*h," (2/3)h^2*... 2h^2/3=",2*h*h/3)
    for deg in [0,0.9,1.28,2,3,4,5,6,8,8.03,10,12,14,16,18,20,22,25,28,30,35,40,45]:
        t=math.radians(deg)
        a,c=mu(t,int(sys.argv[1]) if len(sys.argv)>1 else 60)
        print(f"{deg:6.2f} mu~{a:.5f} at ({c[0]:.4f},{c[1]:.4f})")
