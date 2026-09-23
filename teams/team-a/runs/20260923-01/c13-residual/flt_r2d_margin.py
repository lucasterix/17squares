# HEURISTIC float discovery: R2D witness search with margin (closed bands, dense lines incl. ends).
import math, random, sys, json
from flt_witness_W import sqv, tax, pen_poly, chord_h, V, s, d, h, g
def viol(T, holes, rowm, colm, ranges, margin, NL=40):
    P=[sqv(*t) for t in T]; AX=[tax(t[2]) for t in T]
    e=0.0
    boxes=[[(k*s+d,l*s+d),((k+1)*s,l*s+d),((k+1)*s,(l+1)*s),(k*s+d,(l+1)*s)] for k in range(4) for l in range(4) if (k,l) not in holes]
    for i in range(4):
        for x,y in P[i]:
            e+=max(0,margin-x)**2+max(0,x-V+margin)**2+max(0,margin-y)**2+max(0,y-V+margin)**2
        for j in range(i+1,4):
            # inflate: penetration of slightly enlarged squares
            Pi=sqv(T[i][0],T[i][1],T[i][2]); 
            e+=(pen_poly(P[i],P[j],AX[i]+AX[j])+0)**2
            # margin via centre distance along separating axes: approximate by requiring pen of scaled squares
        for B in boxes:
            e+=pen_poly(P[i],B,AX[i]+[(1,0),(0,1)])**2
    Psw=[[(y,x) for (x,y) in Pi] for Pi in P]
    for l in range(4):
        for j in range(NL+1):
            c=l*s+d+h*j/NL
            tot=sum((ch[1]-ch[0]) for ch in (chord_h(Pi,c) for Pi in P) if ch)
            e+=max(0,tot-(g+rowm[l])+margin)**2
            tot=sum((ch[1]-ch[0]) for ch in (chord_h(Pi,c) for Pi in Psw) if ch)
            e+=max(0,tot-(g+colm[l])+margin)**2
    return e
def grow(T, eps):
    return T
if __name__=='__main__':
    holes={tuple(x) for x in json.loads(sys.argv[1])}
    rowm=[sum(1 for (k,l) in holes if l==r) for r in range(4)]
    colm=[sum(1 for (k,l) in holes if k==c) for c in range(4)]
    ranges=json.loads(sys.argv[2]); init=json.loads(sys.argv[3]); seeds=int(sys.argv[4]); margin=float(sys.argv[5])
    if len(sys.argv)>6 and sys.argv[6]=='full':
        rowm=[m if m==0 else 50 for m in rowm]; colm=[m if m==0 else 50 for m in colm]
    best=None
    for sd in range(seeds):
        rnd=random.Random(sd)
        T=[(a+rnd.gauss(0,0.02),b+rnd.gauss(0,0.02),math.radians(c)) for a,b,c in init]
        E=viol(T,holes,rowm,colm,ranges,margin); step=0.04
        for it in range(20000):
            i=rnd.randrange(4); x,y,th=T[i]; sg=1 if th>=0 else -1
            lo,hi=ranges[i]
            ta=min(max(abs(math.degrees(th))+rnd.gauss(0,0.3),lo),hi)
            nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
            NT=list(T); NT[i]=nt; NE=viol(NT,holes,rowm,colm,ranges,margin)
            if NE<=E: T,E=NT,NE
            if it%4000==3999: step*=0.7
            if E==0: break
        print('seed',sd,'E=%.3e'%E,flush=True)
        if best is None or E<best[0]: best=(E,T)
        if E==0: break
    print(json.dumps([[x,y,math.degrees(t)] for x,y,t in best[1]]))
