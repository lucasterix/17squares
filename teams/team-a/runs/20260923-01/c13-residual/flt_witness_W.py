# HEURISTIC float discovery only (never evidence): search for configurations at level W:
# thirteen fixed cores (side s, token positions p in [ks,ks+d], q in [ls,ls+d]) for a constant hole
# pattern, four unit squares T (tilts in a target interval), all pairwise interior-disjoint in [0,V]^2,
# and the anchored line packing on sampled band lines (each core chord extends to a unit interval,
# these intervals pairwise disjoint and disjoint from the T chords, inside [0,V]).
import math, random, sys, json
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4

def sqv(x,y,th):
    c=math.cos(th); sn=math.sin(th)
    return [(x+c*u-sn*v, y+sn*u+c*v) for (u,v) in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
def pen_poly(P,Q,axes):
    best=1e9
    for (nx,ny) in axes:
        a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
        ov=min(max(a),max(b))-max(min(a),min(b))
        if ov<=0: return 0.0
        best=min(best,ov)
    return best
def tax(th):
    c=math.cos(th); sn=math.sin(th); return [(c,sn),(-sn,c)]
def chord_h(P,c):
    # intersection of horizontal line y=c with convex polygon P -> (xlo,xhi) or None
    xs=[]
    n=len(P)
    for i in range(n):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%n]
        if (y1-c)*(y2-c)<0:
            xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    if len(xs)<2: return None
    return (min(xs),max(xs))
def lp_violation(tch, cores):
    # tch: list of open T chords (a,b); cores: list of core chords (p,p+s) on this line
    ev=sorted(tch)
    bounds=[0.0]+[x for ab in ev for x in ab]+[V]
    gaps=[(bounds[2*i],bounds[2*i+1]) for i in range(len(ev)+1)]
    viol=0.0
    for (g0,g1) in gaps:
        inside=sorted(p for (p,q) in cores if g0-1e-9<= (p+q)/2 <=g1+1e-9)
        L=[max(g0,p+s-1) for p in inside]; U=[min(p,g1-1) for p in inside]
        for j in range(len(inside)):
            for jj in range(j,len(inside)):
                viol=max(viol, L[j]+(jj-j)-U[jj])
    return max(0.0,viol)
class Model:
    def __init__(self, holes, tlo, thi, NL=6):
        self.holes=set(holes); self.tlo=tlo; self.thi=thi
        self.cells=[(k,l) for k in range(4) for l in range(4) if (k,l) not in self.holes]
        self.lines=[]
        for l in range(4):
            for j in range(NL):
                self.lines.append((l, l*s+d+h*(j+0.5)/NL))
    def energy(self, T, C):
        e=0.0
        P=[sqv(*t) for t in T]; AX=[tax(t[2]) for t in T]
        coreP={cell:[(p,q),(p+s,q),(p+s,q+s),(p,q+s)] for cell,(p,q) in C.items()}
        for i in range(4):
            for x,y in P[i]:
                e+=max(0,-x)**2+max(0,x-V)**2+max(0,-y)**2+max(0,y-V)**2
            for j in range(i+1,4):
                e+=pen_poly(P[i],P[j],AX[i]+AX[j])**2
            for cp in coreP.values():
                e+=pen_poly(P[i],cp,AX[i]+[(1,0),(0,1)])**2
        # core-core
        items=list(C.items())
        for a in range(len(items)):
            (k,l),(p,q)=items[a]
            for b in range(a+1,len(items)):
                (k2,l2),(p2,q2)=items[b]
                ox=min(p,p2)+s-max(p,p2); oy=min(q,q2)+s-max(q,q2)
                if ox>0 and oy>0: e+=min(ox,oy)**2
        # anchored LP on horizontal and vertical band lines
        for (l,c) in self.lines:
            # horizontal line y=c in C_l: cores of row l
            tch=[ch for ch in (chord_h(Pi,c) for Pi in P) if ch]
            cores=[(p,p+s) for (k,ll),(p,q) in C.items() if ll==l]
            e+=lp_violation(tch,cores)**2
            # vertical line x=c in C_l (column l): swap coordinates
            Psw=[[(y,x) for (x,y) in Pi] for Pi in P]
            tch=[ch for ch in (chord_h(Pi,c) for Pi in Psw) if ch]
            cores=[(q,q+s) for (k,ll),(p,q) in C.items() if k==l]
            e+=lp_violation(tch,cores)**2
        return e
def optimize(model, T, C, iters, rnd, step=0.08):
    E=model.energy(T,C)
    for it in range(iters):
        if rnd.random()<0.35:
            cell=rnd.choice(model.cells); k,l=cell; p,q=C[cell]
            np_=min(max(p+rnd.gauss(0,step/2),k*s),k*s+d); nq=min(max(q+rnd.gauss(0,step/2),l*s),l*s+d)
            NC=dict(C); NC[cell]=(np_,nq); NE=model.energy(T,NC)
            if NE<=E: C,E=NC,NE
        else:
            i=rnd.randrange(4); x,y,th=T[i]
            sg=1 if th>0 else -1
            ta=min(max(abs(math.degrees(th))+rnd.gauss(0,0.2),model.tlo),model.thi)
            nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
            NT=list(T); NT[i]=nt; NE=model.energy(NT,C)
            if NE<=E: T,E=NT,NE
        if it%2000==1999: step*=0.7
        if E==0: break
    return E,T,C
if __name__=='__main__':
    holes=json.loads(sys.argv[1]); tlo=float(sys.argv[2]); thi=float(sys.argv[3]); seeds=int(sys.argv[4])
    init=json.loads(sys.argv[5]) if len(sys.argv)>5 else None
    model=Model([tuple(x) for x in holes],tlo,thi)
    best=None
    for sd in range(seeds):
        rnd=random.Random(sd)
        C={}
        for (k,l) in model.cells:
            C[(k,l)]=(k*s+rnd.uniform(0,d), l*s+rnd.uniform(0,d))
        if init:
            T=[(a+rnd.gauss(0,0.03),b+rnd.gauss(0,0.03),math.radians(c)) for a,b,c in init]
        else:
            T=[(rnd.uniform(1.3,3.4),rnd.uniform(1.3,3.4),rnd.choice([-1,1])*math.radians(rnd.uniform(tlo,thi))) for _ in range(4)]
        r=optimize(model,T,C,14000,rnd)
        print('seed',sd,'energy %.3e'%r[0],flush=True)
        if best is None or r[0]<best[0]: best=r
    E,T,C=best
    print('BEST %.3e'%E)
    print(json.dumps({'T':[[x,y,math.degrees(th)] for x,y,th in T],'C':{'%d,%d'%k:v for k,v in C.items()},'E':E}))
