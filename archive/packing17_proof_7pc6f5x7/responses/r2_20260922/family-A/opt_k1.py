# FLOAT (discovery only). Many-restart Nelder-Mead on slack(t,xc,yc), k=1.
import math, random, sys
from explore_k1 import slack, L, s, d, g
try:
    from scipy.optimize import minimize
    HAVE=True
except Exception:
    HAVE=False
random.seed(1)
best=[]
def f(p):
    t,xc,yc=p
    if not (0<t<=math.pi/4): return 9
    v,_=slack(t,xc,yc)
    return -v
for trial in range(400):
    p0=[random.uniform(0.3,math.pi/4), random.uniform(1.2,1.8), random.uniform(0.7,4.0)]
    if HAVE:
        r=minimize(f,p0,method='Nelder-Mead',options={'xatol':1e-12,'fatol':1e-14,'maxiter':20000})
        p=r.x; v=-r.fun
    else:
        p=p0; v=-f(p0)
    best.append((v,list(p)))
best.sort(reverse=True)
for v,p in best[:12]:
    sv,info=slack(*p)
    print("slack=%.8g  t=%.9f (%.5f deg) xc=%.9f yc=%.9f r=%s Fx=%s Fy=%s"%(sv,p[0],math.degrees(p[0]),p[1],p[2],info[0],info[1],info[2]))
