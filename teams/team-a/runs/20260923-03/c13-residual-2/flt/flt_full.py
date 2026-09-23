# HEURISTIC float discovery only (never evidence).
# Search the full-core relaxation R_full of R-C: thirteen open axis cores of side s (lower-left (p,q) in
# [iota, V-s-iota]^2), four closed unit squares T (tilts in [tlo, thi] deg), pairwise interior-disjoint,
# T inside [0,V]^2, and the anchored line packing on sampled lines (every core chord extends to a unit
# interval; these and the T chords pairwise disjoint in (0,V)).
# Mode 'A' replaces the cores by actual axis-parallel unit squares (then a zero energy is an actual packing
# candidate, to be verified exactly elsewhere).
import math, random, sys, json
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4; iota=(1-s)/2

def sqv(x,y,th,side=1.0):
    c=math.cos(th)*side/2; sn=math.sin(th)*side/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def axes(th):
    c=math.cos(th); sn=math.sin(th); return [(c,sn),(-sn,c)]
def pen(P,Q,ax):
    best=1e9
    for (nx,ny) in ax:
        a0=a1=nx*P[0][0]+ny*P[0][1]
        for x,y in P[1:]:
            v=nx*x+ny*y
            if v<a0:a0=v
            if v>a1:a1=v
        b0=b1=nx*Q[0][0]+ny*Q[0][1]
        for x,y in Q[1:]:
            v=nx*x+ny*y
            if v<b0:b0=v
            if v>b1:b1=v
        ov=min(a1,b1)-max(a0,b0)
        if ov<=0: return 0.0
        if ov<best: best=ov
    return best
def chord(P,c,vert=False):
    xs=[]
    n=len(P)
    for i in range(n):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%n]
        if vert: x1,y1,x2,y2=y1,x1,y2,x2
        if (y1-c)*(y2-c)<0:
            xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    if len(xs)<2: return None
    return (min(xs),max(xs))
def lp_viol(tch, cch, unit=1.0):
    # tch: T chords; cch: core chords (lo,hi); each core chord extends to a unit interval
    ev=sorted(tch)
    bnd=[0.0]; 
    for a,b in ev: bnd+= [a,b]
    bnd.append(V)
    viol=0.0
    for gi in range(len(ev)+1):
        g0,g1=bnd[2*gi],bnd[2*gi+1]
        ins=sorted(p for (p,q) in cch if g0-1e-12<=(p+q)/2<=g1+1e-12)
        L=[max(g0,p+s-unit) for p in ins]; U=[min(p,g1-unit) for p in ins]
        for j in range(len(ins)):
            for jj in range(j,len(ins)):
                v=L[j]+(jj-j)*unit-U[jj]
                if v>viol: viol=v
    return viol
class Model:
    def __init__(self, tlo, thi, mode='F', NL=40):
        self.tlo=tlo; self.thi=thi; self.mode=mode
        self.lines=[(i+0.5)*V/NL for i in range(NL)]
        # extra lines inside each band
        for k in range(4):
            for j in range(5):
                self.lines.append(k*s+d+h*(j+0.5)/5)
        self.lines.sort()
    def polys(self, T, C):
        P=[sqv(x,y,th) for x,y,th in T]
        if self.mode=='A':
            Cp=[[(p-iota,q-iota),(p+s+iota,q-iota),(p+s+iota,q+s+iota),(p-iota,q+s+iota)] for p,q in C]
        else:
            Cp=[[(p,q),(p+s,q),(p+s,q+s),(p,q+s)] for p,q in C]
        return P,Cp
    def energy(self, T, C, detail=False):
        e=0.0; P,Cp=self.polys(T,C)
        AX=[axes(t[2]) for t in T]
        for i in range(4):
            for x,y in P[i]:
                e+=max(0,-x)**2+max(0,x-V)**2+max(0,-y)**2+max(0,y-V)**2
            for j in range(i+1,4):
                e+=pen(P[i],P[j],AX[i]+AX[j])**2
            for cp in Cp:
                e+=pen(P[i],cp,AX[i]+[(1,0),(0,1)])**2
        side = 1.0 if self.mode=='A' else s
        for a in range(13):
            p,q=C[a]
            e+=max(0,iota-p)**2+max(0,p-(V-s-iota))**2+max(0,iota-q)**2+max(0,q-(V-s-iota))**2
            for b in range(a+1,13):
                p2,q2=C[b]
                ox=min(p,p2)+s-max(p,p2); oy=min(q,q2)+s-max(q,q2)
                if self.mode=='A': ox+=2*iota; oy+=2*iota
                if ox>0 and oy>0: e+=min(ox,oy)**2
        e0=e
        if self.mode!='A':
            for c in self.lines:
                tch=[ch for ch in (chord(Pi,c) for Pi in P) if ch]
                cch=[(p,p+s) for (p,q) in C if q<c<q+s]
                e+=lp_viol(tch,cch)**2
                tch=[ch for ch in (chord(Pi,c,True) for Pi in P) if ch]
                cch=[(q,q+s) for (p,q) in C if p<c<p+s]
                e+=lp_viol(tch,cch)**2
        if detail: return e, e0
        return e
def optimize(model, T, C, iters, rnd, step=0.1):
    E=model.energy(T,C)
    for it in range(iters):
        if rnd.random()<0.5:
            a=rnd.randrange(13); p,q=C[a]
            NC=list(C); NC[a]=(p+rnd.gauss(0,step/2), q+rnd.gauss(0,step/2)); NE=model.energy(T,NC)
            if NE<=E: C,E=NC,NE
        else:
            i=rnd.randrange(4); x,y,th=T[i]
            sg=1 if th>=0 else -1
            if rnd.random()<0.05: sg=-sg
            ta=min(max(abs(math.degrees(th))+rnd.gauss(0,1.0*step/0.1),model.tlo),model.thi)
            nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(ta))
            NT=list(T); NT[i]=nt; NE=model.energy(NT,C)
            if NE<=E: T,E=NT,NE
        if it%3000==2999: step=max(step*0.7,2e-4)
        if E<1e-14: break
    return E,T,C
def rand_init(rnd, tlo, thi):
    cells=[(k,l) for k in range(4) for l in range(4)]
    rnd.shuffle(cells)
    holes=cells[:3]; occ=cells[3:]
    C=[(k*s+rnd.uniform(0,s) if k<3 else k*s+rnd.uniform(0,d), l*s+rnd.uniform(0,s) if l<3 else l*s+rnd.uniform(0,d)) for (k,l) in occ]
    C=[(min(max(p,iota),V-s-iota),min(max(q,iota),V-s-iota)) for p,q in C]
    T=[]
    for j in range(4):
        k,l=holes[j%3]
        T.append((k*s+d+h/2+rnd.gauss(0,0.3), l*s+d+h/2+rnd.gauss(0,0.3), rnd.choice([-1,1])*math.radians(rnd.uniform(tlo,thi))))
    return T,C
if __name__=='__main__':
    mode=sys.argv[1]; tlo=float(sys.argv[2]); thi=float(sys.argv[3]); seeds=[int(x) for x in sys.argv[4].split(',')]; iters=int(sys.argv[5])
    out=sys.argv[6] if len(sys.argv)>6 else None
    model=Model(tlo,thi,mode)
    res=[]
    for sd in seeds:
        rnd=random.Random(sd)
        T,C=rand_init(rnd,tlo,thi)
        E,T,C=optimize(model,T,C,iters,rnd)
        e,e0=model.energy(T,C,True)
        print('seed',sd,'E %.3e  (overlap part %.3e)'%(e,e0),'tilts',[round(abs(math.degrees(t[2])),2) for t in T],flush=True)
        res.append({'seed':sd,'E':e,'T':[[x,y,math.degrees(th)] for x,y,th in T],'C':C})
    if out:
        json.dump(res,open(out,'w'))
