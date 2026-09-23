# HEURISTIC: pointwise probe budget P3 alone.  Four unit squares (tilts given, signs free) with centres
# on the torus R^2/sZ^2; N_j(a,b) = number of points of (a,b)+sZ^2 inside int T_j.  P3: for all (a,b) in
# I^2, sum_j N_j <= 3.  Minimise the number of violating grid phases (and total excess).
import math, random, sys
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
def count(u,v,t,sg):
    # lattice points of sZ^2 in open unit square centred (u,v), rotation sg*t
    c=math.cos(t); sn=sg*math.sin(t); n=0
    for i in range(-2,3):
        for j in range(-2,3):
            px=i*s-u; py=j*s-v
            a=px*c+py*sn; b=-px*sn+py*c
            if abs(a)<0.5 and abs(b)<0.5: n+=1
    return n
def score(C,tl,N=16):
    ph=[d+h*(i+0.5)/N for i in range(N)]
    bad=0; exc=0
    for a in ph:
        for b in ph:
            tot=sum(count(u-a,v-b,t,sg) for (u,v,sg),t in zip(C,tl))
            if tot>3: bad+=1; exc+=tot-3
    return bad,exc
if __name__=='__main__':
    tl=[math.radians(float(x)) for x in sys.argv[1].split(',')]; seeds=int(sys.argv[2]); iters=int(sys.argv[3])
    best=None
    for sd in range(seeds):
        rnd=random.Random(sd)
        C=[(rnd.uniform(0,s),rnd.uniform(0,s),rnd.choice((-1,1))) for _ in range(4)]
        cur=score(C,tl); step=0.1
        for it in range(iters):
            j=rnd.randrange(4); u,v,sg=C[j]
            if rnd.random()<0.1: sg=-sg
            NC=list(C); NC[j]=((u+rnd.gauss(0,step))%s,(v+rnd.gauss(0,step))%s,sg)
            sc=score(NC,tl)
            if sc<=cur: C,cur=NC,sc
            if it%300==299: step=max(step*0.7,0.005)
            if cur[0]==0: break
        print('seed',sd,'bad',cur,[(round(u,3),round(v,3),sg) for u,v,sg in C],flush=True)
        if best is None or cur<best[0]: best=(cur,C)
    print('BEST',best)
