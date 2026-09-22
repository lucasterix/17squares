"""Heuristic pair discovery for the enhanced relaxation; never a proof."""
from pathlib import Path
import random, json, math, time
source=Path(__file__).with_name('search_pinned.py').read_text().split('start=time.time();')[0]
exec(compile(source,'single-square-helpers','exec'))

def disjoint(A,D):
    dx=A['centre'][0]-D['centre'][0]; dy=A['centre'][1]-D['centre'][1]
    ca,sa=A['frame']; cb,sb=D['frame']
    for nx,ny in ((ca,sa),(-sa,ca),(cb,sb),(-sb,cb)):
        R=(abs(nx*ca+ny*sa)+abs(-nx*sa+ny*ca)
           +abs(nx*cb+ny*sb)+abs(-nx*sb+ny*cb))/2
        if abs(nx*dx+ny*dy)>R+1e-9: return True
    return False

def chord(Q,x,axis):
    c,t=Q['frame']; t=abs(t); z=Q['centre'][axis]
    if t<1e-14: return float(abs(x-z)<.5)
    return max(0., min(1/c,((c+t)/2-abs(x-z))/(c*t)))

def combined(A,D):
    forced=[]
    for k in range(4):
        f=[v for Q in (A,D) if (v:=Q['forced'][k])]
        forced.append(None if not f else (min(v[0] for v in f),max(v[1] for v in f)))
    # Add the exact piecewise-linear superlevel interval pattern numerically;
    # all returned candidates need rational replay.
    for axis in (0,1):
        knots={0.,V}
        for Q in (A,D):
            c,t=Q['frame']; t=abs(t); z=Q['centre'][axis]
            knots.update(z+v for v in (-(c+t)/2,-(c-t)/2,(c-t)/2,(c+t)/2))
        knots=sorted(knots)
        levels=[]
        for lo,hi in zip(knots,knots[1:]):
            y0=sum(chord(Q,lo+1e-11,axis) for Q in (A,D))
            y1=sum(chord(Q,hi-1e-11,axis) for Q in (A,D))
            if max(y0,y1)>g+1+1e-8: return False
            if min(y0,y1)>g: levels.append((lo,hi))
            elif max(y0,y1)>g:
                x=lo+(hi-lo)*(g-y0)/(y1-y0)
                levels.append((lo,x) if y0>g else (x,hi))
        for k in range(4):
            parts=[v for iv in levels if (v:=intersect(iv,C[k]))]
            if not parts: continue
            if axis==1:
                if k!=A['row']: return False
            else:
                a,b=min(v[0] for v in parts)-k*s,max(v[1] for v in parts)-k*s
                if forced[k]: a,b=min(a,forced[k][0]),max(b,forced[k][1])
                forced[k]=(a,b)
    return not any(forced[k][1]>forced[l][0]+1e-8
                   for k in range(4) for l in range(k+1,4)
                   if forced[k] and forced[l])

start=time.time(); pools={0:[],1:[]}; tested=0
for m in (-20,-15,-10,-5,0,5,10,15,20):
    z=m/50; c=(1-z*z)/(1+z*z); t=2*z/(1+z*z); w=c+abs(t)
    fat=w-g*2*c*abs(t)
    for r in (0,1):
        for ix in range(61):
            px=w/2+(V-w)*ix/60
            for iy in range(31):
                py=r*s+fat/2+(s+d-fat)*iy/30
                if not w/2<=py<=V-w/2: continue
                Q=check(px,py,c,t,r)
                if Q:
                    Q['half_angle_parameter']=z; Q['grid_indices']=[ix,iy]
                    pools[r].append(Q)
random.seed(1722); found=[]; separated=0; compatible=0
for rep in range(400000):
    r=rep%2; A,D=random.sample(pools[r],2); tested+=1
    if not disjoint(A,D): continue
    separated+=1
    f=[]
    for k in range(4):
        vv=[v for Q in (A,D) if (v:=Q['forced'][k])]
        f.append(None if not vv else (min(v[0] for v in vv),max(v[1] for v in vv)))
    if any(f[k][1]>f[l][0]+1e-9 for k in range(4) for l in range(k+1,4) if f[k] and f[l]):
        continue
    compatible+=1
    if combined(A,D):
        found=[A,D]; break
result=dict(status='HEURISTIC_ONLY',pool_sizes={k:len(v) for k,v in pools.items()},
            pair_tests=tested,separated=separated,pinned_compatible=compatible,
            candidate=found,seconds=time.time()-start)
path=Path(__file__).with_name('pair_search.json')
path.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
