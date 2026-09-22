"""HEURISTIC (floats): size/location of the single-square feasible region S(t) for the
poke constraints + fat containment, interior cell k=1, r=1, over a grid of (x,y)."""
import math
V=11689/2500; s=3937/4000; d=V-4*s; g=V-4; h=s-d; D=s+d
def geom(t):
    c,sn=math.cos(t),math.sin(t); a=abs(sn); w=c+a; f=w-2*g*c*a; sg=1 if t>=0 else -1
    return c,a,w,f,sg
def poke_ok(P_other, p, alpha_minus, alpha_plus, ms):
    lo=P_other-p*alpha_minus; hi=P_other+p*alpha_plus
    return any(m<=lo+1e-12 and hi<=m+g+1e-12 for m in ms)
def feasible(x,y,t,XL,XR,YB,YT,walls):
    c,a,w,f,sg=geom(t)
    if x-f/2<XL-1e-12 or x+f/2>XR+1e-12 or y-f/2<YB-1e-12 or y+f/2>YT+1e-12: return False
    tan=a/c; cot=c/a if a>1e-15 else 1e30
    ms=range(0,5)
    # left
    p=XL-(x-w/2)
    if p>0:
        if 'L' in walls: return False
        PLy=y+sg*(c-a)/2
        am,ap=(cot,tan) if sg>0 else (tan,cot)
        if not poke_ok(PLy,p,am,ap,ms): return False
    p=(x+w/2)-XR
    if p>0:
        if 'R' in walls: return False
        PRy=y-sg*(c-a)/2
        am,ap=(tan,cot) if sg>0 else (cot,tan)
        if not poke_ok(PRy,p,am,ap,ms): return False
    p=YB-(y-w/2)
    if p>0:
        if 'B' in walls: return False
        PBx=x-sg*(c-a)/2
        am,ap=(tan,cot) if sg>0 else (cot,tan)
        if not poke_ok(PBx,p,am,ap,ms): return False
    p=(y+w/2)-YT
    if p>0:
        if 'T' in walls: return False
        PTx=x+sg*(c-a)/2
        am,ap=(cot,tan) if sg>0 else (tan,cot)
        if not poke_ok(PTx,p,am,ap,ms): return False
    return True
def region(t,k,r,N=400):
    XL,XR=k*s,(k+1)*s+d; YB,YT=r*s,(r+1)*s+d
    walls=''.join(ch for ch,cond in (('L',k==0),('R',k==3),('B',r==0),('T',r==3)) if cond)
    c,a,w,f,sg=geom(t)
    xs=[XL+f/2+(XR-XL-f)*i/N for i in range(N+1)]
    ys=[YB+f/2+(YT-YB-f)*i/N for i in range(N+1)]
    pts=[(x,y) for x in xs for y in ys if feasible(x,y,t,XL,XR,YB,YT,walls)]
    if not pts: return None
    return (min(p[0] for p in pts),max(p[0] for p in pts),min(p[1] for p in pts),max(p[1] for p in pts),len(pts))
for k,r in ((1,1),(0,1),(1,0),(0,0),(0,3),(3,3)):
    print("cell",k,r)
    for deg in (0,2,5,10,15,20,25,30,35,40,44,45,-45,-30,-15,-5):
        t=math.radians(deg); c,a,w,f,sg=geom(t)
        R=region(t,k,r)
        print(f"  t={deg:4d} w={w:.4f} f={f:.4f} nopoke-box side={D-w:.4f} region:", None if R is None else f"x[{R[0]:.4f},{R[1]:.4f}] y[{R[2]:.4f},{R[3]:.4f}] n={R[4]}")
