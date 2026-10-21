# HEURISTIC float discovery only: 1D row-sum LP feasibility for four T squares.
# Variables y_i (centre heights). Constraints: container; y-footprint (chord>gamma) avoids full bands;
# for every line c in band C_l: sum_i chord_i(c) <= V - n_l, n_l = 4 - m_l.
import math, random, sys, itertools
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
def chord(t,u):
    c=math.cos(t); sn=math.sin(t); u=abs(u); w=c+sn
    if u<=(c-sn)/2: return 1/c
    if u>=w/2: return 0.0
    return (w/2-u)/(sn*c)
def viol(ts, ys, m, NL=25):
    v=0.0
    for i,(t,y) in enumerate(zip(ts,ys)):
        w=math.cos(t)+math.sin(t)
        v=max(v, w/2-y, y-(V-w/2))
    for l in range(4):
        cap=V-4+m[l]
        for j in range(NL+1):
            c=l*s+d+h*(j+0.5)/(NL+1)
            tot=sum(chord(t,c-y) for t,y in zip(ts,ys))
            v=max(v,tot-cap)
    return v
def search(tdeg, m, iters=4000, restarts=30, seed=1):
    rnd=random.Random(seed); ts=[math.radians(x) for x in tdeg]
    best=(9,None)
    for r in range(restarts):
        ys=[rnd.uniform(0.5,V-0.5) for _ in ts]; cur=viol(ts,ys,m); step=0.3
        for it in range(iters):
            i=rnd.randrange(4); ny=list(ys); ny[i]+=rnd.gauss(0,step)
            nv=viol(ts,ny,m)
            if nv<=cur: ys,cur=ny,nv
            if it%500==499: step*=0.6
        if cur<best[0]: best=(cur,ys)
    return best
if __name__=='__main__':
    tdeg=[float(x) for x in sys.argv[1].split(',')]
    for m in [(3,0,0,0),(0,3,0,0),(2,1,0,0),(1,2,0,0),(0,2,1,0),(2,0,1,0),(2,0,0,1),(0,2,0,1),(1,1,1,0),(1,1,0,1),(1,0,1,1),(0,1,1,1)[::-1]]:
        b=search(tdeg,m)
        print(m, 'minviol %.5f'%b[0], [round(y,3) for y in b[1]])
