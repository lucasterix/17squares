# FLOAT (discovery only). Random-direction pattern search with restarts, k=1.
import math, random, sys
from explore_k1 import slack, L, s, d, g
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 7)
def polish(p, iters=6000):
    t,xc,yc=p
    cur,_=slack(t,xc,yc)
    step=0.02
    stall=0
    for it in range(iters):
        a=random.gauss(0,1);b=random.gauss(0,1);c=random.gauss(0,1)
        n=math.sqrt(a*a+b*b+c*c)
        tt=min(max(t+step*a/n,1e-6),math.pi/4); xx=xc+step*b/n; yy=yc+step*c/n
        v,_=slack(tt,xx,yy)
        if v>cur: cur=v;t,xc,yc=tt,xx,yy;stall=0
        else:
            stall+=1
            if stall>40: step*=0.6; stall=0
        if step<1e-13: break
    return cur,(t,xc,yc)
res=[]
for trial in range(int(sys.argv[2]) if len(sys.argv)>2 else 60):
    p0=[random.uniform(0.3,math.pi/4), random.uniform(1.25,1.75), random.uniform(0.7,4.0)]
    v,p=polish(p0)
    res.append((v,p))
res.sort(reverse=True)
for v,p in res[:8]:
    sv,info=slack(*p)
    print("slack=%.8g  t=%.9f (%.6f deg) xc=%.9f yc=%.9f r=%s Fx=%s Fy=%s"%(sv,p[0],math.degrees(p[0]),p[1],p[2],info[0],info[1],info[2]))
