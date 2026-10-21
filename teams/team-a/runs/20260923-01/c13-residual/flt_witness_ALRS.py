# HEURISTIC float discovery: level A+L+RS witness search for a constant pattern
# (T squares avoid occupied band boxes and one chosen core; RS row and column sums on band lines).
import math, random, sys, json
from flt_witness_W import sqv, tax, pen_poly, chord_h, V, s, d, h, g
def energy(T, holes, rowm, colm, extra_cores, NL=12):
    e=0.0
    P=[sqv(*t) for t in T]; AX=[tax(t[2]) for t in T]
    boxes=[[(k*s+d,l*s+d),((k+1)*s,l*s+d),((k+1)*s,(l+1)*s),(k*s+d,(l+1)*s)] for k in range(4) for l in range(4) if (k,l) not in holes]
    cores=[[(p,q),(p+s,q),(p+s,q+s),(p,q+s)] for (p,q) in extra_cores]
    for i in range(len(P)):
        for x,y in P[i]:
            e+=max(0,-x)**2+max(0,x-V)**2+max(0,-y)**2+max(0,y-V)**2
        for j in range(i+1,len(P)):
            e+=pen_poly(P[i],P[j],AX[i]+AX[j])**2
        for B in boxes+cores:
            e+=pen_poly(P[i],B,AX[i]+[(1,0),(0,1)])**2
    for l in range(4):
        for j in range(NL):
            c=l*s+d+h*(j+0.5)/NL
            tot=sum((ch[1]-ch[0]) for ch in (chord_h(Pi,c) for Pi in P) if ch)
            e+=max(0,tot-(g+rowm[l]))**2
            Psw=[[(y,x) for (x,y) in Pi] for Pi in P]
            tot=sum((ch[1]-ch[0]) for ch in (chord_h(Pi,c) for Pi in Psw) if ch)
            e+=max(0,tot-(g+colm[l]))**2
    return e
def run(holes,rowm,colm,core,tlo,thi,init,seed,iters=20000):
    rnd=random.Random(seed)
    T=[(a+rnd.gauss(0,0.03),b+rnd.gauss(0,0.03),math.radians(c)) for a,b,c in init]
    E=energy(T,holes,rowm,colm,[core]); step=0.05
    for it in range(iters):
        i=rnd.randrange(4); x,y,th=T[i]; sg=1 if th>0 else -1
        ta=min(max(abs(math.degrees(th))+rnd.gauss(0,0.2),tlo),thi)
        nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
        NT=list(T); NT[i]=nt; NE=energy(NT,holes,rowm,colm,[core])
        if NE<=E: T,E=NT,NE
        if it%3000==2999: step*=0.7
        if E==0: break
    return E,T
if __name__=='__main__':
    holes={tuple(x) for x in json.loads(sys.argv[1])}
    rowm=[sum(1 for (k,l) in holes if l==r) for r in range(4)]
    colm=[sum(1 for (k,l) in holes if k==c) for c in range(4)]
    core=tuple(json.loads(sys.argv[2])); tlo=float(sys.argv[3]); thi=float(sys.argv[4]); init=json.loads(sys.argv[5])
    best=None
    for sd in range(int(sys.argv[6])):
        r=run(holes,rowm,colm,core,tlo,thi,init,sd)
        print('seed',sd,'E=%.3e'%r[0],flush=True)
        if best is None or r[0]<best[0]: best=r
        if best[0]==0: break
    print(json.dumps({'E':best[0],'T':[[x,y,math.degrees(t)] for x,y,t in best[1]]}))
