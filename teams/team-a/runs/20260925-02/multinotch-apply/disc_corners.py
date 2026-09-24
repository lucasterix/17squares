# DISCOVERY ONLY (floats). Not a certificate. Grid scan of the six two-notch corner domains
# (intersections of run-20 premise sub-boxes for the same T) for: min over centres of the
# multi-notch hull distance, and of each single-notch segment distance, and of the per-notch
# rows at the actual si12 tilt arc. Labelled HEURISTIC.
import json, math
from fractions import Fraction as F
P='teams/team-a/runs/20260924-20/notch-consumer/premise_check_output.json'
d=json.load(open(P))
items=d['centre_premise_subboxes']['items']
s=F(3937,4000); dd=F(3693,5000)
def edge(axis,band,side):
    lo=band*s+dd; hi=(band+1)*s
    return (hi if side=='+' else lo)
def box(it):
    a=[F(v) for v in it['across']]; b=[F(v) for v in it['along']]
    return (a,b) if it['axis']=='v' else (b,a)   # (xrange,yrange)
def inter(b1,b2):
    x=[max(b1[0][0],b2[0][0]),min(b1[0][1],b2[0][1])]; y=[max(b1[1][0],b2[1][0]),min(b1[1][1],b2[1][1])]
    return (x,y) if x[0]<x[1] and y[0]<y[1] else None
def vecs(it,x,y):
    e=edge(it['axis'],it['band'],it['side']); w=[F(v) for v in it['window']]
    if it['axis']=='v':
        if it['side']=='+':   # obstacle band to the LEFT (W)
            dj=x-e; al=w[1]-y; be=y-w[0]; return [(al,dj),(dj,be)]
        else:                 # obstacle to the RIGHT (E)
            dj=e-x; al=w[1]-y; be=y-w[0]; return [(be,dj),(dj,al)]
    else:
        if it['side']=='+':   # obstacle BELOW (S)
            dj=y-e; al=w[1]-x; be=x-w[0]; return [(be,dj),(dj,al)]
        else:                 # obstacle ABOVE (N)
            dj=e-y; al=w[1]-x; be=x-w[0]; return [(al,dj),(dj,be)]
def segd(v,w):
    vx,vy=v; wx,wy=w; dx,dy=vx-wx,vy-wy; n=dx*dx+dy*dy
    t=0 if n==0 else max(0,min(1,-(wx*dx+wy*dy)/n))
    px,py=t*vx+(1-t)*wx,t*vy+(1-t)*wy; return math.hypot(px,py)
def hull(V): return min(segd(V[i],V[j]) for i in range(len(V)) for j in range(i,len(V)))
out=[]
for i in range(len(items)):
    for j in range(i+1,len(items)):
        a,b=items[i],items[j]
        if a['T']!=b['T']: continue
        I=inter(box(a),box(b))
        if not I: continue
        N=60; mh=9; m1=9; m2=9; cnt_split=0; cnt_ex=0
        for p in range(N+1):
            for q in range(N+1):
                x=float(I[0][0])+(float(I[0][1])-float(I[0][0]))*p/N
                y=float(I[1][0])+(float(I[1][1])-float(I[1][0]))*q/N
                va=[(float(u),float(v)) for u,v in vecs(a,F(x),F(y))]
                vb=[(float(u),float(v)) for u,v in vecs(b,F(x),F(y))]
                h1=segd(*va); h2=segd(*vb); h=hull(va+vb)
                mh=min(mh,h); m1=min(m1,h1); m2=min(m2,h2)
                if h<0.5: cnt_ex+=1
                if h<0.5 and h1>=0.5 and h2>=0.5: cnt_split+=1
        out.append(dict(T=a['T'],n1=(a['axis'],a['band'],a['side']),n2=(b['axis'],b['band'],b['side']),
            box=[[float(v) for v in I[0]],[float(v) for v in I[1]]],min_hull=mh,min_seg1=m1,min_seg2=m2,
            grid_excluded=cnt_ex,grid_split_only=cnt_split,grid=(N+1)**2))
for o in out: print(json.dumps(o))
