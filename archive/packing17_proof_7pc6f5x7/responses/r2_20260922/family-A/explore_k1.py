"""
FLOAT EXPLORATION ONLY (R2: discovery, not proof).
Search for a unit square Q in [0,L]^2 of class (k=1, r) whose footprint F_x(Q)
satisfies sup F_x(Q) < 2s  (i.e. sup S(Q) < s), refuting Family-A conjecture for k=1.
"""
import math, random, sys
from fractions import Fraction as Fr

L = 11689/2500; s = 3937/4000; d = L-4*s; g = L-4
C = [(k*s+d,(k+1)*s) for k in range(4)]
Bb = [(j+g, j+1) for j in range(4)]

def square(t, xc, yc):
    c, si = math.cos(t), math.sin(t)
    u = (c, si); v = (-si, c)
    P = []
    for a,b in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]:
        P.append((xc + a*u[0] + b*v[0], yc + a*u[1] + b*v[1]))
    return P

def clip_proj(P, lo, hi, axis):
    """x-projection (axis=0) or y-projection (axis=1) of the closed polygon P
    clipped to the closed band lo<=coord[1-axis]<=hi. Returns (min,max) or None."""
    other = 1-axis
    # Sutherland-Hodgman against two half-planes
    def clip(poly, keep):
        out=[]
        n=len(poly)
        for i in range(n):
            A=poly[i]; Bp=poly[(i+1)%n]
            ka=keep(A); kb=keep(Bp)
            if ka: out.append(A)
            if ka!=kb:
                # intersection along edge with the boundary
                # keep is linear: coordinate 'other' equals lo or hi
                pass
        return out
    # simpler: do exact clipping by parametrising edges
    def clip_half(poly, val, sign):
        # keep points with sign*(coord-val) >= 0
        out=[]; n=len(poly)
        for i in range(n):
            A=poly[i]; Bp=poly[(i+1)%n]
            fa=sign*(A[other]-val); fb=sign*(Bp[other]-val)
            if fa>=0: out.append(A)
            if (fa<0 and fb>0) or (fa>0 and fb<0):
                tt = fa/(fa-fb)
                out.append((A[0]+tt*(Bp[0]-A[0]), A[1]+tt*(Bp[1]-A[1])))
        return out
    poly = clip_half(P, lo, +1)
    if not poly: return None
    poly = clip_half(poly, hi, -1)
    if not poly: return None
    xs=[p[axis] for p in poly]
    return (min(xs), max(xs))

def footprint(P, axis):
    """F_x (axis=0): union over y-bands B_j of open projections. Returns list of intervals."""
    other=1-axis
    ys=[p[other] for p in P]; ylo,yhi=min(ys),max(ys)
    ints=[]
    for (lo,hi) in Bb:
        if ylo<hi and yhi>lo:   # open y-range meets open band
            r=clip_proj(P, lo, hi, axis)
            if r: ints.append(r)
    # merge
    ints.sort()
    merged=[]
    for a,b in ints:
        if merged and a<=merged[-1][1]:
            merged[-1]=(merged[-1][0], max(merged[-1][1], b))
        else: merged.append((a,b))
    return merged

def slack(t, xc, yc, k=1):
    P=square(t,xc,yc)
    w=math.cos(t)+math.sin(t)
    sc=min(xc-w/2, L-xc-w/2, yc-w/2, L-yc-w/2)
    Fx=footprint(P,0); Fy=footprint(P,1)
    if len(Fx)!=1 or len(Fy)!=1: return -1.0, None
    fx=Fx[0]; fy=Fy[0]
    # k=1 counterexample: F_x subset (s, 2s) strictly at top
    sx=min(fx[0]-s, 2*s-fx[1])
    best=-9; bestr=None
    for r in range(4):
        sy=min(fy[0]-r*s, (r+1)*s+d-fy[1])
        if sy>best: best=sy; bestr=r
    return min(sc,sx,best), (bestr, fx, fy)

if __name__=="__main__":
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 0)
    best=(-9,None)
    N=int(sys.argv[2]) if len(sys.argv)>2 else 200000
    for it in range(N):
        t=random.uniform(0.15, math.pi/4)
        xc=random.uniform(1.2,1.8); yc=random.uniform(0.7,4.0)
        v,info=slack(t,xc,yc)
        if v>best[0]: best=(v,(t,xc,yc,info))
    print("random best", best)
    # local refine by coordinate descent / Nelder-Mead
    t,xc,yc,_=best[1]
    step=0.05
    cur=best[0]
    for rnd in range(4000):
        improved=False
        for dt,dx,dy in [(step,0,0),(-step,0,0),(0,step,0),(0,-step,0),(0,0,step),(0,0,-step)]:
            tt=min(max(t+dt,1e-6),math.pi/4)
            v,info=slack(tt,xc+dx,yc+dy)
            if v>cur: cur=v; t,xc,yc=tt,xc+dx,yc+dy; improved=True
        if not improved: step*=0.5
        if step<1e-12: break
    v,info=slack(t,xc,yc)
    print("refined: slack=%.9g t=%.9f deg=%.6f xc=%.9f yc=%.9f"%(v,t,math.degrees(t),xc,yc), info)
