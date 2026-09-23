# HEURISTIC float discovery only (not evidence): minimal band-grid area of a unit square
# of tilt t under box-set restrictions: ALL (M), LINE (row pair), L3 (three boxes of a 2x2 block), HOME.
import math, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
def clip(poly, a,b,c):  # keep a*x+b*y<=c
    out=[]; n=len(poly)
    for i in range(n):
        P=poly[i]; Q=poly[(i+1)%n]
        fp=a*P[0]+b*P[1]-c; fq=a*Q[0]+b*Q[1]-c
        if fp<=0: out.append(P)
        if (fp<0<fq) or (fq<0<fp):
            t=fp/(fp-fq); out.append((P[0]+t*(Q[0]-P[0]),P[1]+t*(Q[1]-P[1])))
    return out
def area(poly):
    return abs(sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly))))/2 if len(poly)>=3 else 0.0
def sq(t,x,y):
    c=math.cos(t); sn=math.sin(t)
    return [(x+c*u-sn*v, y+sn*u+c*v) for (u,v) in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
def boxareas(P):
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    res={}
    for k in range(math.floor(min(xs)/s)-1, math.floor(max(xs)/s)+1):
        for l in range(math.floor(min(ys)/s)-1, math.floor(max(ys)/s)+1):
            x0=k*s+d; x1=(k+1)*s; y0=l*s+d; y1=(l+1)*s
            Q=clip(P,-1,0,-x0); Q=clip(Q,1,0,x1); Q=clip(Q,0,-1,-y0); Q=clip(Q,0,1,y1)
            A=area(Q)
            if A>1e-13: res[(k,l)]=A
    return res
def scan(tdeg, N=120):
    t=math.radians(tdeg)
    best={'ALL':9,'LINE':9,'L3':9,'HOME':9}
    # centres over one period [0,s)^2 plus margin
    for i in range(N):
        for j in range(N):
            x=s*i/N; y=s*j/N
            A=boxareas(sq(t,x,y)); S=set(A); tot=sum(A.values())
            best['ALL']=min(best['ALL'],tot)
            ks={k for k,l in S}; ls={l for k,l in S}
            if len(ks)<=1 or len(ls)<=1: best['LINE']=min(best['LINE'],tot)
            if len(ks)<=2 and len(ls)<=2 and len(S)<=3: best['L3']=min(best['L3'],tot)
            if len(S)==1 or (len(S)==2 and len(ks)==2 and len(ls)==2): best['HOME']=min(best['HOME'],max(A.values()))
    return best
for td in [float(a) for a in sys.argv[1:]]:
    b=scan(td)
    print(td, {k:round(v/h/h,4) for k,v in b.items()})
