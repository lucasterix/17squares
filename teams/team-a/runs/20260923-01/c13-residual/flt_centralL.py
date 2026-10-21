# HEURISTIC float discovery only: central L-tromino, T centres in the label box, core (2,1) free.
import math, random, sys
from flt_geom import sq_vertices, pen, core_poly, V, s, d, h, g
def f_of(t):
    w=math.cos(t)+math.sin(t); return w-g*(w*w-1)
def energy(T, pq):
    e=0.0
    polys=[sq_vertices(*t) for t in T]
    lo=s; hi=3*s+d
    for (x,y,th) in T:
        f=f_of(abs(th))
        for z in (x,y):
            e+=max(0,lo+f/2-z)**2+max(0,z-(hi-f/2))**2
    core=core_poly(*pq)
    for i in range(4):
        for j in range(i+1,4):
            e+=pen(polys[i],polys[j])**2
        e+=pen(polys[i],core)**2
    return e
def run(tlo,thi,seed,iters=15000):
    rnd=random.Random(seed)
    T=[(rnd.uniform(1.4,3.3),rnd.uniform(1.4,3.3),rnd.choice([-1,1])*math.radians(rnd.uniform(tlo,thi))) for _ in range(4)]
    pq=(2*s+d,s)
    E=energy(T,pq); step=0.15
    for it in range(iters):
        if rnd.random()<0.1:
            npq=(min(max(pq[0]+rnd.gauss(0,step/3),2*s),2*s+d), min(max(pq[1]+rnd.gauss(0,step/3),s),s+d))
            NE=energy(T,npq)
            if NE<=E: pq,E=npq,NE
            continue
        i=rnd.randrange(4); x,y,th=T[i]
        sg=1 if th>0 else -1
        if rnd.random()<0.05: sg=-sg
        ta=min(max(abs(math.degrees(th))+rnd.gauss(0,0.3),tlo),thi)
        nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
        NT=list(T); NT[i]=nt; NE=energy(NT,pq)
        if NE<=E: T,E=NT,NE
        if it%3000==2999: step*=0.6
    return E,T,pq
tlo,thi=float(sys.argv[1]),float(sys.argv[2])
best=None
for sd in range(int(sys.argv[3]) if len(sys.argv)>3 else 16):
    r=run(tlo,thi,sd)
    if best is None or r[0]<best[0]: best=r
print('tilts',tlo,thi,'best energy %.6f'%best[0], 'core', [round(v,4) for v in best[2]])
for t in best[1]: print('  ',round(t[0],4),round(t[1],4),round(math.degrees(t[2]),3))
