# DISCOVERY ONLY (floats): certified region for 4 concurrent probe lines (0,45,90,135 deg).
# q certified iff the polygon P = {v: |<v,n_k>| <= Y_k}, Y_k = max(|<q-c,n_k>|, p_k), lies in int Q.
import math, json, sys
from fractions import Fraction as F
import pieces as PC
from geomf import clip, octagon
def cert4(q,sq,dirs=(0,1,2,3),eps=1e-12):
    x,y,c,s=sq; v=(q[0]-x,q[1]-y)
    poly=[(-3,-3),(3,-3),(3,3),(-3,3)]
    for k in dirs:
        n=PC.NS[k]; p,a=PC.plateau(c,s,n)
        e=abs(v[0]*n[0]+v[1]*n[1])
        if a<1e-12:
            if e>=0.5: return False
            Y=0.5
        else: Y=max(e,p)
        for sg in (1,-1):
            poly=clip(poly,(sg*n[0],sg*n[1]),Y)
    for m in ((c,s),(-s,c)):
        for P in poly:
            if abs(P[0]*m[0]+P[1]*m[1])>=0.5-eps: return False
    return True
def in_oct(q,sq):
    x,y,c,s=sq; v=(q[0]-x,q[1]-y)
    for m in ((c,s),(-s,c),(c,-s),(s,c)):
        if abs(v[0]*m[0]+v[1]*m[1])>=0.5: return False
    return True
if __name__=='__main__':
    t=math.radians(float(sys.argv[1])); sq=(0,0,math.cos(t),math.sin(t)); M=200
    n4=no=both=0; extra=[]
    for a in range(M):
        for b in range(M):
            u=-0.5+(a+0.5)/M; w=-0.5+(b+0.5)/M
            q=(sq[2]*u-sq[3]*w, sq[3]*u+sq[2]*w)
            A=cert4(q,sq); B=in_oct(q,sq)
            n4+=A; no+=B; both+=A and B
            if A and not B: extra.append((round(u,3),round(w,3)))
    print('tilt',sys.argv[1],'area frac cert4',n4/M/M,'octagon',no/M/M,'cert4 subset oct?',n4==both,'extra samples',len(extra),extra[:5])
