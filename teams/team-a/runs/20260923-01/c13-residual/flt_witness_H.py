# HEURISTIC float discovery: level R2D (A + RS rows/cols + disjoint + container) for a constant
# pattern with per-square tilt ranges (e.g. HOME-class 'three covers + one hider').
import math, random, sys, json
from flt_witness_ALRS import energy
from flt_witness_W import V, s, d, h, g
holes={tuple(x) for x in json.loads(sys.argv[1])}
rowm=[sum(1 for (k,l) in holes if l==r) for r in range(4)]
colm=[sum(1 for (k,l) in holes if k==c) for c in range(4)]
ranges=json.loads(sys.argv[2]); init=json.loads(sys.argv[3]); seeds=int(sys.argv[4])
best=None
for sd in range(seeds):
    rnd=random.Random(sd)
    T=[(a+rnd.gauss(0,0.05),b+rnd.gauss(0,0.05),math.radians(c)) for a,b,c in init]
    E=energy(T,holes,rowm,colm,[]); step=0.06
    for it in range(25000):
        i=rnd.randrange(4); x,y,th=T[i]; sg=1 if th>=0 else -1
        if rnd.random()<0.03: sg=-sg
        lo,hi=ranges[i]
        ta=min(max(abs(math.degrees(th))+rnd.gauss(0,0.5),lo),hi)
        nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
        NT=list(T); NT[i]=nt; NE=energy(NT,holes,rowm,colm,[])
        if NE<=E: T,E=NT,NE
        if it%4000==3999: step*=0.7
        if E==0: break
    print('seed',sd,'E=%.3e'%E,[(round(x,3),round(y,3),round(math.degrees(t),2)) for x,y,t in T],flush=True)
    if best is None or E<best[0]: best=(E,T)
print(json.dumps({'E':best[0],'T':[[x,y,math.degrees(t)] for x,y,t in best[1]]}))
