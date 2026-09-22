"""ADVERSARIAL CROSS-CHECK of the C interval routines (distlow, always_overlap) against a
completely independent float implementation based on explicit polygon vertices."""
import numpy as np, subprocess, sys
def sq(a,b,m):
    C=(1-m*m)/(1+m*m); S=2*m/(1+m*m); w=C+S
    c=np.array([a+w/2,b+w/2])
    e1=np.array([C,S])/2; e2=np.array([-S,C])/2
    V=np.array([c+e1+e2,c+e1-e2,c-e1-e2,c-e1+e2])
    return c,V,C,S
def dist_poly(V):
    best=1e18
    for k in range(4):
        P,Q=V[k],V[(k+1)%4]; d=Q-P; s=np.clip(-(P@d)/(d@d),0,1); pt=P+s*d
        best=min(best,float(np.hypot(*pt)))
    # inside?
    inside=True
    for k in range(4):
        P,Q=V[k],V[(k+1)%4]; d=Q-P
        if d[0]*(-P[1])-d[1]*(-P[0])<0: inside=False
    return 0.0 if inside else best
def disjoint_sat(V1,V2):
    """independent SAT over all 8 edge normals of the two polygons, with vertex projections"""
    for V in (V1,V2):
        for k in range(4):
            e=V[(k+1)%4]-V[k]; n=np.array([-e[1],e[0]]); n=n/np.linalg.norm(n)
            p1=V1@n; p2=V2@n
            if p1.max()<=p2.min()+1e-15 or p2.max()<=p1.min()+1e-15: return True
    return False
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 0)
bad=0; N=int(sys.argv[2]) if len(sys.argv)>2 else 400
maxdd=0.0
for it in range(N):
    z=[rng.uniform(0,1.1),rng.uniform(0,1.1),rng.uniform(0,1),
       rng.uniform(0,1.1),rng.uniform(0,1.1),rng.uniform(0,1)]
    out=subprocess.run(['./corner_bnb','eval']+[repr(x) for x in z],capture_output=True,text=True).stdout
    t=out.split('\n')[0]
    d1=float(t.split('dist1=[')[1].split(',')[0]); d2=float(t.split('dist2=[')[1].split(',')[0])
    ov=int(t.split('always_overlap=')[1])
    c1,V1,_,_=sq(z[0],z[1],z[2]); c2,V2,_,_=sq(z[3],z[4],z[5])
    D1=dist_poly(V1); D2=dist_poly(V2); dj=disjoint_sat(V1,V2)
    maxdd=max(maxdd,abs(d1-D1),abs(d2-D2))
    if abs(d1-D1)>1e-9 or abs(d2-D2)>1e-9: print("DIST MISMATCH",z,d1,D1,d2,D2); bad+=1
    if ov==1 and dj: print("OVERLAP CLAIM BUT INDEPENDENTLY DISJOINT",z); bad+=1
print(f"cross-check: {N} random configs, mismatches={bad}, max |dist difference| = {maxdd:.3e}")
