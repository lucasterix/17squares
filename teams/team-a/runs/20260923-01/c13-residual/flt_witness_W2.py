# HEURISTIC float discovery: level-W search with structured core initialisation and energy breakdown.
import math, random, sys, json
from flt_witness_W import Model, optimize, sqv, tax, pen_poly, chord_h, lp_violation, V, s, d, h, g
def breakdown(model,T,C):
    P=[sqv(*t) for t in T]; AX=[tax(t[2]) for t in T]
    tt=sum(pen_poly(P[i],P[j],AX[i]+AX[j])**2 for i in range(4) for j in range(i+1,4))
    tc=sum(pen_poly(P[i],[(p,q),(p+s,q),(p+s,q+s),(p,q+s)],AX[i]+[(1,0),(0,1)])**2 for i in range(4) for (p,q) in C.values())
    lp=0.0
    for (l,c) in model.lines:
        tch=[ch for ch in (chord_h(Pi,c) for Pi in P) if ch]
        lp+=lp_violation(tch,[(p,p+s) for (k,ll),(p,q) in C.items() if ll==l])**2
        Psw=[[(y,x) for (x,y) in Pi] for Pi in P]
        tch=[ch for ch in (chord_h(Pi,c) for Pi in Psw) if ch]
        lp+=lp_violation(tch,[(q,q+s) for (k,ll),(p,q) in C.items() if k==l])**2
    return dict(tt=tt,tc=tc,lp=lp)
holes=[tuple(x) for x in json.loads(sys.argv[1])]; tlo=float(sys.argv[2]); thi=float(sys.argv[3]); seeds=int(sys.argv[4])
iters=int(sys.argv[6]) if len(sys.argv)>6 else 30000
init=json.loads(sys.argv[5])
model=Model(holes,tlo,thi)
best=None
for sd in range(seeds):
    rnd=random.Random(100+sd)
    C={}
    for (k,l) in model.cells:
        p=k*s+(0 if k==0 else d if k==3 else rnd.uniform(0,d)); q=l*s+(0 if l==0 else d if l==3 else rnd.uniform(0,d))
        C[(k,l)]=(p,q)
    T=[(a+rnd.gauss(0,0.05),b+rnd.gauss(0,0.05),math.radians(c)) for a,b,c in init]
    r=optimize(model,T,C,iters,rnd,0.05)
    print('seed',sd,'energy %.3e'%r[0],breakdown(model,r[1],r[2]),flush=True)
    if best is None or r[0]<best[0]: best=r
E,T,C=best
print('BEST %.3e'%E)
print(json.dumps({'T':[[x,y,math.degrees(th)] for x,y,th in T],'C':{'%d,%d'%k:v for k,v in C.items()},'E':E}))
