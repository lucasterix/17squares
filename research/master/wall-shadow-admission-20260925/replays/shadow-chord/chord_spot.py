# Exact Fraction spot check of Lemma lem:chord (WALL_SHADOWS.tex @0f87e23). Non-author, sanity only.
from fractions import Fraction as F
import random, itertools
random.seed(20260925)
def chord(V, H):
    xs=[]
    for i in range(4):
        (x1,y1),(x2,y2)=V[i],V[(i+1)%4]
        if (y1-H)*(y2-H)<=0:
            if y1==y2: xs+= [x1,x2]
            else: xs.append(x1+(x2-x1)*(H-y1)/(y2-y1))
    return (min(xs),max(xs)) if xs else None
trip=[(1,0),(0,1),(3,4),(4,3),(5,12),(12,5),(8,15),(15,8),(7,24),(24,7),(20,21),(21,20),(119,120),(120,119),(1,0)]
worst=F(-10); n=0; A=F(1)
for (a,bb) in trip:
    cc=F(a,(a*a+bb*bb)**0.5 and int(round((a*a+bb*bb)**0.5))); ss=F(bb,int(round((a*a+bb*bb)**0.5)))
    for sgn in (1,-1):
        c,s=cc,ss*sgn
        for _ in range(150):
            b=F(random.randint(0,40),200); r=F(random.randint(0,100),50)
            # bottom vertex at (r,b) with edges A(c,s'),A(-s',c) where s'>=0 else reflected
            if s>=0: V=[(r,b),(r+A*c,b+A*s),(r+A*c-A*s,b+A*s+A*c),(r-A*s,b+A*c)]
            else: V=[(r,b),(r-A*c,b-A*s),(r-A*c-A*s,b-A*s+A*c),(r-A*s,b+A*c)]  # mirror frame (fixed: edges (-c,|s|),(|s|,c))
            h=F(random.randint(1,50),100)
            if b>h: continue
            beta=h/(A-h)
            for y in [b, h, b+(h-b)*F(random.randint(0,97),97)]:
                l,u=chord(V,y); L2,U2=chord(V,h)
                for x in (l,u,(l+u)/2):
                    d=max(L2-x,x-U2,F(0)); n+=1
                    worst=max(worst,d-beta*(h-y))
                    assert d<=beta*(h-y),(c,s,b,h,x,y)
print("checks",n,"max(dist-bound)",worst)
# boundary: vertex at height h=A/2, theta s.t. turning point exactly at h
