# HEURISTIC (floats; discovery only, never evidence).  HOME-class search at "level W+": thirteen actual
# cores (side s, positions p in [ks, ks+d], q in [ls, ls+d]) for a constant hole pattern, four unit
# squares T with per-square tilt ranges, pairwise interior-disjoint, inside [0,V]^2, disjoint from the
# cores, and the ANCHORED line packing on horizontal and vertical lines both in the bands and in the
# gaps (every core crossing a line has a chord of length >= 1 containing its core chord; these chords
# pairwise disjoint, disjoint from the T chords and inside (0,V)).  Adapted from c13-residual's
# flt_witness_W.py (read-only input at 061367e; copied logic, own modifications: per-square tilt
# ranges, gap lines, cores crossing a line from both adjacent rows).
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
    xs=[]
    n=len(P)
    for i in range(n):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%n]
        if (y1-c)*(y2-c)<0:
            xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    if len(xs)<2: return None
    return (min(xs),max(xs))
def lp_violation(tch, cores):
    # anchored packing: in each free component (between T chords) the cores inside it need unit chords
    ev=sorted(tch); merged=[]
    for a,b in ev:
        if merged and a<=merged[-1][1]: merged[-1]=(merged[-1][0],max(merged[-1][1],b))
        else: merged.append((a,b))
    bounds=[0.0]+[x for ab in merged for x in ab]+[V]
    comps=[(bounds[2*i],bounds[2*i+1]) for i in range(len(merged)+1)]
    viol=0.0
    cs=sorted(cores)
    for (p,q) in cs:
        if not any(g0-1e-9<=p and q<=g1+1e-9 for g0,g1 in comps):
            # core chord cut by a T chord: penalise the overlap
            for a,b in merged:
                viol=max(viol,min(q,b)-max(p,a))
    for (g0,g1) in comps:
        inside=[(p,q) for (p,q) in cs if g0-1e-9<=p and q<=g1+1e-9]
        L=[max(g0,p+s-1) for p,q in inside]; U=[min(p,g1-1) for p,q in inside]
        for j in range(len(inside)):
            for jj in range(j,len(inside)):
                viol=max(viol, L[j]+(jj-j)-U[jj])
    return max(0.0,viol)
class Model:
    def __init__(self, holes, ranges, NL=5, NG=5):
        self.holes=set(holes); self.ranges=ranges
        self.cells=[(k,l) for k in range(4) for l in range(4) if (k,l) not in self.holes]
        self.lines=[]
        for l in range(4):
            for j in range(NL): self.lines.append(l*s+d+h*(j+0.5)/NL)
        for l in range(5):
            for j in range(NG): self.lines.append(l*s+d*(j+0.5)/NG)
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
        items=list(C.items())
        for a in range(len(items)):
            (k,l),(p,q)=items[a]
            for b in range(a+1,len(items)):
                (k2,l2),(p2,q2)=items[b]
                ox=min(p,p2)+s-max(p,p2); oy=min(q,q2)+s-max(q,q2)
                if ox>0 and oy>0: e+=min(ox,oy)**2
        Psw=[[(y,x) for (x,y) in Pi] for Pi in P]
        for c in self.lines:
            tch=[ch for ch in (chord_h(Pi,c) for Pi in P) if ch]
            cores=[(p,p+s) for (p,q) in C.values() if q<c<q+s]
            e+=lp_violation(tch,cores)**2
            tch=[ch for ch in (chord_h(Pi,c) for Pi in Psw) if ch]
            cores=[(q,q+s) for (p,q) in C.values() if p<c<p+s]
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
            i=rnd.randrange(4); x,y,th=T[i]; lo,hi=model.ranges[i]
            sg=1 if th>0 else -1
            if rnd.random()<0.05: sg=-sg
            ta=min(max(abs(math.degrees(th))+rnd.gauss(0,0.3),lo),hi)
            nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
            NT=list(T); NT[i]=nt; NE=model.energy(NT,C)
            if NE<=E: T,E=NT,NE
        if it%3000==2999: step*=0.7
        if E==0: break
    return E,T,C
if __name__=='__main__':
    holes=json.loads(sys.argv[1]); ranges=json.loads(sys.argv[2]); seeds=int(sys.argv[3]); iters=int(sys.argv[4])
    init=json.loads(sys.argv[5]) if len(sys.argv)>5 else None
    import os
    nl=int(os.environ.get("NL","5")); ng=int(os.environ.get("NG","5"))
    model=Model([tuple(x) for x in holes],ranges,nl,ng)
    best=None
    for sd in range(seeds):
        rnd=random.Random(sd)
        C={(k,l):(k*s+rnd.uniform(0,d), l*s+rnd.uniform(0,d)) for (k,l) in model.cells}
        if init:
            T=[(a+rnd.gauss(0,0.02),b+rnd.gauss(0,0.02),math.radians(c)) for a,b,c in init]
        else:
            T=[(rnd.uniform(0.8,3.9),rnd.uniform(0.8,3.9),rnd.choice([-1,1])*math.radians(rnd.uniform(*ranges[i]))) for i in range(4)]
        r=optimize(model,T,C,iters,rnd)
        print('seed',sd,'energy %.3e'%r[0],[round(math.degrees(t[2]),2) for t in r[1]],flush=True)
        if best is None or r[0]<best[0]: best=r
    E,T,C=best
    print('BEST %.3e'%E)
    print(json.dumps({'T':[[x,y,math.degrees(th)] for x,y,th in T],'C':{'%d,%d'%k:v for k,v in C.items()},'E':E}))
