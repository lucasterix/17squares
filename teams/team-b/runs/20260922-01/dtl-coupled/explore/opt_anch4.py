# DISCOVERY ONLY (floats): R_perp + anchored constraints evaluated at all breakpoints (+-eps)
# in all four directions (the exact checker's worst cases are one-sided limits at breakpoints).
import sys, json, math
import opt2
from opt2 import State, search
from geomf import sq_vertices, octagon
S2=math.sqrt(2)
DIRS4=[(0.0,1.0),(1.0,0.0),(1/S2,1/S2),(1/S2,-1/S2)]
AM=2e-4
def seg(poly,u,t):
    d=(-u[1],u[0]); pts=[]; m=len(poly)
    for i in range(m):
        P=poly[i]; Q=poly[(i+1)%m]
        dp=P[0]*u[0]+P[1]*u[1]-t; dq=Q[0]*u[0]+Q[1]*u[1]-t
        if (dp<0<dq) or (dq<0<dp):
            r=dp/(dp-dq); pts.append((P[0]+r*(Q[0]-P[0]),P[1]+r*(Q[1]-P[1])))
    if len(pts)<2: return None
    vs=[p[0]*d[0]+p[1]*d[1] for p in pts]; return (min(vs),max(vs))
def anch_pen(q,L):
    P=[sq_vertices(*x) for x in q]; O=[octagon(*x) for x in q]; box=[(0,0),(L,0),(L,L),(0,L)]
    tot=0.0
    for u in DIRS4:
        bps=sorted(set(p[0]*u[0]+p[1]*u[1] for poly in P+O+[box] for p in poly))
        for t0 in bps:
            for t in (t0-1e-7,t0+1e-7):
                B=seg(box,u,t)
                if B is None: continue
                anch=[]
                for i in range(len(q)):
                    a=seg(O[i],u,t)
                    if a is None: continue
                    s=seg(P[i],u,t)
                    anch.append((a[0],a[1],s[1]-s[0]))
                anch.sort(); cur=B[0]; first=True
                for (a0,a1,Li) in anch:
                    # margin only against pushing by previous items / the section start
                    if cur>a0-(0 if first else AM): tot+=(cur-a0+(0 if first else AM))**2
                    start=max(cur,a1-Li)
                    cur=start+Li; first=False
                if anch and cur>B[1]: tot+=(cur-B[1])**2
    return tot
_orig_total=State.total
State.total=lambda self: _orig_total(self)+anch_pen(self.q,self.L)
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); cur=[tuple(x) for x in d['sq']]; Lprev=d['L']; kinds=d.get('kinds')
    steps=int(sys.argv[2])
    for Lt in [float(a) for a in sys.argv[3:]]:
        s=Lt/Lprev; c=Lprev/2
        start=[(Lt/2+(x-c)*s, Lt/2+(y-c)*s, cc, ss) for (x,y,cc,ss) in cur]
        best=None
        for seed in range(3):
            st,pen=search(start,Lt,steps=steps,seed=seed,margin=3e-4,step0=0.01)
            print(' L',Lt,'seed',seed,'pen',pen,flush=True)
            if best is None or pen<best[1]: best=(st,pen)
            if pen==0: break
        st,pen=best; print('L',Lt,'pen',pen,flush=True)
        json.dump({'L':Lt,'kinds':kinds,'sq':[tuple(x) for x in st.q],'pen':pen},open('anch4_%.3f.json'%Lt,'w'))
        if pen>1e-12: break
        cur=[tuple(x) for x in st.q]; Lprev=Lt
