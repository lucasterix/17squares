"""Third enumeration of the support maxima: ALL pairwise LINE intersections of the arrangement (box lines + polygon edge
lines), filtered to closed box and uncovered — compared exactly with myreplay's segment-based candidates on random leaves.
Guards against a shared blind spot in extreme-point enumeration. Exact Fractions."""
import json, random, sys
from fractions import Fraction as F
import myreplay as M
def lines_of(R):
    lox,hix,loy,hiy=R.box
    L=[((F(1),F(0)),hix),((F(-1),F(0)),-lox),((F(0),F(1)),hiy),((F(0),F(-1)),-loy)]
    for P in R.polys:
        m=len(P)
        for i in range(m):
            a=P[i]; b=P[(i+1)%m]; n=(b[1]-a[1],a[0]-b[0]); L.append((n,n[0]*a[0]+n[1]*a[1]))
    return L
def isect(l1,l2):
    (a1,b1),c1=l1; (a2,b2),c2=l2; det=a1*b2-a2*b1
    if det==0: return None
    return ((c1*b2-c2*b1)/det,(a1*c2-a2*c1)/det)
def support_arr(R,n):
    L=lines_of(R); pts=set()
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            p=isect(L[i],L[j])
            if p is not None and R.inbox(p) and not any(M.strictly_inside(P,p) for P in R.polys): pts.add(p)
    if not pts: return None
    return max(n[0]*p[0]+n[1]*p[1] for p in pts)
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 3); N=int(sys.argv[2]) if len(sys.argv)>2 else 60
leaves=[]
for k in range(4):
    for r in range(4):
        for l in open(f'../family-B/cert_k{k}r{r}.jsonl'):
            L=json.loads(l)
            if L['status']=='OK': leaves.append(L)
random.shuffle(leaves); mism=0; done=0; comps=0
for L in leaves[:N]:
    k,r=L['k'],L['r']
    for u in (L['u1'],L['u2']):
        lo,hi=F(u[0]),F(u[1]); uc,e,wmin,wmax,fmin,fmax=M.angle_data(lo,hi)
        R=M.Region(k,r,uc,e,wmin,wmax,fmin)
        if R.empty: continue
        c,sn=R.c,R.sn
        for n in ((c,sn),(-sn,c),(c,sn),(-c,-sn),(sn,-c),(-sn,c),(F(1),F(0)),(F(0),F(-1))):
            a=support_arr(R,n); b=R.support(n); comps+=1
            if a!=b: mism+=1; print("MISMATCH",k,r,u,n,a,b)
    done+=1
print(f"XCHECK arrangement-vs-segments: leaves {done}/{N}, support comparisons {comps}, mismatches {mism}")
