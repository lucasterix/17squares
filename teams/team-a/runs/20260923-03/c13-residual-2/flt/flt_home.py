# HEURISTIC float discovery only (never evidence).
# HOME class, constant pattern (holes given): thirteen FIXED cores (p in [ks,ks+d], q in [ls,ls+d]) and four
# unit squares T (T1 tilt in [t1lo,45], others in [tlo,thi]); levels:
#   'R2D' : T disjoint, avoid the 13 occupied band boxes, RS row/col caps on sampled band lines (cores unused)
#   'CORE': T disjoint, avoid the 13 actual cores (positions optimised), anchored LP on sampled lines
# Reports the smallest penalty found (max violation).
import math, random, sys, json
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4; iota=(1-s)/2
def sqv(x,y,th):
    c=math.cos(th)/2; sn=math.sin(th)/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def pen(P,Q,ax):
    best=1e9
    for (nx,ny) in ax:
        a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
        ov=min(max(a),max(b))-max(min(a),min(b))
        if ov<=0: return 0.0
        best=min(best,ov)
    return best
def axes(th):
    c=math.cos(th); sn=math.sin(th); return [(c,sn),(-sn,c)]
def chord(P,c,vert=False):
    xs=[]
    for i in range(4):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%4]
        if vert: x1,y1,x2,y2=y1,x1,y2,x2
        if (y1-c)*(y2-c)<0: xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    if len(xs)<2: return None
    return (min(xs),max(xs))
def lp_viol(tch, cch):
    ev=sorted(tch); bnd=[0.0]
    for a,b in ev: bnd+=[a,b]
    bnd.append(V); viol=0.0
    for gi in range(len(ev)+1):
        g0,g1=bnd[2*gi],bnd[2*gi+1]
        ins=sorted(p for (p,q) in cch if g0-1e-12<=(p+q)/2<=g1+1e-12)
        L=[max(g0,p+s-1) for p in ins]; U=[min(p,g1-1) for p in ins]
        for j in range(len(ins)):
            for jj in range(j,len(ins)):
                viol=max(viol,L[j]+(jj-j)-U[jj])
    for (a,b) in tch:
        for (p,q) in cch: viol=max(viol,min(b,q)-max(a,p))
    return viol
class M:
    def __init__(self,holes,level,t1lo,tlo,thi,NL=10):
        self.holes=set(holes); self.level=level; self.t1lo=t1lo; self.tlo=tlo; self.thi=thi
        self.cells=[(k,l) for k in range(4) for l in range(4) if (k,l) not in self.holes]
        self.rowm=[sum(1 for (k,l) in holes if l==r) for r in range(4)]
        self.colm=[sum(1 for (k,l) in holes if k==c) for c in range(4)]
        self.lines=[(l,l*s+d+h*j/(NL-1)) for l in range(4) for j in range(NL)]
        self.glines=[(i+0.5)*V/50 for i in range(50)]
    def E(self,T,C):
        P=[sqv(*t) for t in T]; AX=[axes(t[2]) for t in T]; e=0.0
        for i in range(4):
            for x,y in P[i]: e=max(e,-x,x-V,-y,y-V)
            for j in range(i+1,4): e=max(e,pen(P[i],P[j],AX[i]+AX[j]))
        if self.level=='R2D':
            for (k,l) in self.cells:
                B=[(k*s+d,l*s+d),((k+1)*s,l*s+d),((k+1)*s,(l+1)*s),(k*s+d,(l+1)*s)]
                for i in range(4): e=max(e,pen(P[i],B,AX[i]+[(1,0),(0,1)]))
            for (l,c) in self.lines:
                sm=sum((ch[1]-ch[0]) for ch in (chord(Q,c) for Q in P) if ch); e=max(e,sm-g-self.rowm[l])
                sm=sum((ch[1]-ch[0]) for ch in (chord(Q,c,True) for Q in P) if ch); e=max(e,sm-g-self.colm[l])
        else:
            for cell,(p,q) in C.items():
                B=[(p,q),(p+s,q),(p+s,q+s),(p,q+s)]
                for i in range(4): e=max(e,pen(P[i],B,AX[i]+[(1,0),(0,1)]))
            for c in self.glines+[c for (l,c) in self.lines]:
                tch=[ch for ch in (chord(Q,c) for Q in P) if ch]
                cch=[(p,p+s) for (p,q) in C.values() if q<c<q+s]
                e=max(e,lp_viol(tch,cch))
                tch=[ch for ch in (chord(Q,c,True) for Q in P) if ch]
                cch=[(q,q+s) for (p,q) in C.values() if p<c<p+s]
                e=max(e,lp_viol(tch,cch))
        return e
def opt(m,T,C,iters,rnd,step=0.01):
    E=m.E(T,C)
    for it in range(iters):
        if m.level=='CORE' and rnd.random()<0.4:
            cell=rnd.choice(m.cells); k,l=cell; p,q=C[cell]
            NC=dict(C); NC[cell]=(min(max(p+rnd.gauss(0,step/2),k*s),k*s+d),min(max(q+rnd.gauss(0,step/2),l*s),l*s+d))
            NE=m.E(T,NC)
            if NE<=E: C,E=NC,NE
        else:
            i=rnd.randrange(4); x,y,th=T[i]; sg=1 if th>=0 else -1
            lo,hi=(m.t1lo,45.0) if i==0 else (m.tlo,m.thi)
            a=min(max(abs(math.degrees(th))+rnd.gauss(0,step*10),lo),hi)
            NT=list(T); NT[i]=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(a))
            NE=m.E(NT,C)
            if NE<=E: T,E=NT,NE
        if it%2000==1999: step=max(step*0.6,1e-6)
    return E,T,C
if __name__=='__main__':
    level=sys.argv[1]; seeds=[int(x) for x in sys.argv[2].split(',') if x]; iters=int(sys.argv[3])
    holes=[(0,0),(1,1),(2,2)]
    m=M(holes,level,28.0,0.9,28.0)
    W=[(16643/5000,2081/625,-2*math.atan(183/500)),(9571/10000,481/625,-2*math.atan(61/500)),(14823/10000,107/50,2*math.atan(4/125)),(24851/10000,24621/10000,2*math.atan(3/200))]
    for sd in seeds:
        rnd=random.Random(sd)
        T=list(W)
        C={(k,l):(k*s+rnd.uniform(0,d),l*s+rnd.uniform(0,d)) for (k,l) in m.cells}
        E,T,C=opt(m,T,C,iters,rnd)
        print(level,'seed',sd,'maxviol %.3e'%E,[(round(x,4),round(y,4),round(math.degrees(t),2)) for x,y,t in T],flush=True)
        json.dump({'T':T,'C':{'%d,%d'%k:v for k,v in C.items()},'E':E},open('home_%s_%d.json'%(level,sd),'w'))
