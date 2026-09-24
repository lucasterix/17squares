# HEURISTIC (floats; discovery only, never evidence).
# Pinned T squares (Lemma PIN): T_j centre = kappa_j + (s/2,s/2) + (i_j s, l_j s) + e_j, e_j = u n1 + v n2,
# |u|,|v| <= r(t_j); kappa a bijection onto the corners of [d,s]^2; sites (i_j,l_j) in {0,1,2}^2 distinct.
# Stage 1: P3 on a phase grid (mod s data only).  Stage 2: sites; disjointness; FOLD (row/column product
# structure of the hole field); line packing LP on band lines (rows and columns).
import math, sys, itertools, time, random
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
CORNERS=[(d,d),(d,s),(s,d),(s,s)]
def frame(t,sg):
    return (math.cos(t),sg*math.sin(t)),(-sg*math.sin(t),math.cos(t))
def inside(px,py,cx,cy,n1,n2):
    x=px-cx; y=py-cy
    return abs(x*n1[0]+y*n1[1])<0.5 and abs(x*n2[0]+y*n2[1])<0.5
def cells_at(a,b,cx,cy,n1,n2):
    out=[]
    for k in range(-1,5):
        for l in range(-1,5):
            if inside(a+k*s,b+l*s,cx,cy,n1,n2): out.append((k,l))
    return out
def chord(cx,cy,n1,n2,y,vertical=False):
    # open chord of the square on line y=const (or x=const)
    if vertical:
        cx,cy=cy,cx; n1=(n1[1],n1[0]); n2=(n2[1],n2[0])
    lo=-1e9; hi=1e9
    for n in (n1,n2):
        off=n[1]*(y-cy)
        if abs(n[0])<1e-15:
            if abs(off)>=0.5: return None
            continue
        a=(-0.5-off)/n[0]; b=(0.5-off)/n[0]
        if a>b: a,b=b,a
        lo=max(lo,a+cx); hi=min(hi,b+cx)
    return (lo,hi) if lo<hi else None
def lp(chs):
    cur=0.0; n=0
    for a,b in sorted(chs):
        if a>cur: n+=math.floor(min(a,V)-cur+1e-12)
        cur=max(cur,b)
    if cur<V: n+=math.floor(V-cur+1e-12)
    return n
def sep(P,Q):
    for R in (P,Q):
        for i in range(4):
            (x1,y1),(x2,y2)=R[i],R[(i+1)%4]
            nx,ny=y2-y1,x1-x2
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            if max(a)<=min(b)+1e-12 or max(b)<=min(a)+1e-12: return True
    return False
def verts(cx,cy,n1,n2):
    return [(cx+p*n1[0]/2+q*n2[0]/2, cy+p*n1[1]/2+q*n2[1]/2) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
