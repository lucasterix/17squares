# DISCOVERY ONLY (floats): anchored per-line constraint on sampled lines.
# On a line, each square crossing it must receive a disjoint interval of its actual chord
# length that contains its octagon-chord segment (anchor). Feasibility test via greedy
# (items sorted by anchor; free items = squares whose octagon misses the line, need gap space).
import sys, json, math
from fractions import Fraction as F
from geomf import sq_vertices, octagon, chord
S2=math.sqrt(2)
DIRS=[(0.0,1.0),(1.0,0.0),(1/S2,1/S2),(1/S2,-1/S2)]
def seg(poly,u,t):
    d=(-u[1],u[0]); pts=[]; m=len(poly)
    for i in range(m):
        P=poly[i]; Q=poly[(i+1)%m]
        dp=P[0]*u[0]+P[1]*u[1]-t; dq=Q[0]*u[0]+Q[1]*u[1]-t
        if (dp<0<dq) or (dq<0<dp):
            r=dp/(dp-dq); pts.append((P[0]+r*(Q[0]-P[0]),P[1]+r*(Q[1]-P[1])))
    if len(pts)<2: return None
    vs=[p[0]*d[0]+p[1]*d[1] for p in pts]; return (min(vs),max(vs))
d=json.load(open(sys.argv[1])); L=float(F(d['L']))
sq=[(float(F(q['x'])),float(F(q['y'])),float(F(q['cos'])),float(F(q['sin']))) for q in d['squares']]
P=[sq_vertices(*q) for q in sq]; O=[octagon(*q) for q in sq]
box=[(0,0),(L,0),(L,L),(0,L)]
fails=0; tested=0
for u in DIRS:
    lo=min(p[0]*u[0]+p[1]*u[1] for p in box); hi=max(p[0]*u[0]+p[1]*u[1] for p in box)
    N=4000
    for k in range(1,N):
        t=lo+(hi-lo)*k/N
        B=seg(box,u,t)
        if B is None: continue
        anch=[]; free=0.0
        for i in range(len(sq)):
            s=seg(P[i],u,t)
            if s is None: continue
            L_i=s[1]-s[0]
            a=seg(O[i],u,t)
            if a is None: free+=L_i
            else: anch.append((a[0],a[1],L_i))
        anch.sort()
        # greedy left-to-right: place each anchored interval as far left as possible
        cur=B[0]; ok=True; gaps=0.0
        for (a0,a1,Li) in anch:
            start=max(cur,a1-Li)
            if start>a0+1e-12: ok=False; break
            gaps+=start-cur; cur=start+Li
        if ok:
            if cur>B[1]+1e-12: ok=False
            else: gaps+=B[1]-cur
        # free items need total gap space (necessary only)
        if ok and free>gaps+1e-9: ok=False
        tested+=1
        if not ok: fails+=1
print('sampled lines',tested,'anchored-infeasible lines',fails)
# report failing line ranges (float)
