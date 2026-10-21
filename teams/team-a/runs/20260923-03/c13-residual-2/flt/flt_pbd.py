# HEURISTIC float discovery only (never evidence).
# Projection ("push apart") solver for R-C style configurations:
#   mode A : 13 axis-parallel unit squares + 4 unit squares with tilts in [tlo,thi]  (actual packing test)
#   mode F0: 13 open axis cores of side s (lower-left in [iota,V-s-iota]^2) + 4 T squares, disjointness only
#   mode F : F0 + anchored line packing on sampled lines (penalty measured, pushed by T moves)
# Output: residual max penetration and line-packing violation.
import math, random, sys, json
import os
NH=int(os.environ.get("NH","3"))
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4; iota=(1-s)/2

def verts(o):
    x,y,th,side=o
    c=math.cos(th)*side/2; sn=math.sin(th)*side/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def sat(P,Q,thP,thQ):
    best=None
    for th in (thP,thQ):
        c=math.cos(th); sn=math.sin(th)
        for (nx,ny) in ((c,sn),(-sn,c)):
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            a0,a1=min(a),max(a); b0,b1=min(b),max(b)
            ov=min(a1,b1)-max(a0,b0)
            if ov<=0: return None
            # direction to push P away from Q
            sgn = -1.0 if (a0+a1)<(b0+b1) else 1.0
            if best is None or ov<best[0]: best=(ov,nx*sgn,ny*sgn)
    return best
def chord(P,c,vert=False):
    xs=[]
    for i in range(4):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%4]
        if vert: x1,y1,x2,y2=y1,x1,y2,x2
        if (y1-c)*(y2-c)<0: xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    if len(xs)<2: return None
    return (min(xs),max(xs))
def lp_need(tch, cch):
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
    # T chords must not overlap core chords either
    for (a,b) in tch:
        for (p,q) in cch:
            viol=max(viol,min(b,q)-max(a,p))
    return viol
class Conf:
    def __init__(self, mode, tlo, thi, rnd):
        self.mode=mode; self.tlo=math.radians(tlo); self.thi=math.radians(thi); self.rnd=rnd
        self.side = 1.0 if mode=='A' else s
        self.lines=sorted([(i+0.5)*V/60 for i in range(60)]+[k*s+d+h*(j+0.5)/6 for k in range(4) for j in range(6)])
    def init(self):
        rnd=self.rnd
        cells=[(k,l) for k in range(4) for l in range(4)]; rnd.shuffle(cells)
        holes=cells[:NH]; occ=cells[NH:]
        self.A=[]
        for (k,l) in occ:
            cx=k*s+d/2+s/2+rnd.uniform(-d/2,d/2)*1.3; cy=l*s+d/2+s/2+rnd.uniform(-d/2,d/2)*1.3
            self.A.append([cx,cy,0.0,self.side])
        self.T=[]
        for j in range(4):
            k,l=holes[j%NH]
            self.T.append([k*s+d+h/2+rnd.gauss(0,0.35), l*s+d+h/2+rnd.gauss(0,0.35), rnd.choice([-1,1])*rnd.uniform(self.tlo,self.thi), 1.0])
    def clamp(self):
        lo_c = 0.5 if self.mode=='A' else iota+s/2
        for o in self.A:
            o[0]=min(max(o[0],lo_c),V-lo_c); o[1]=min(max(o[1],lo_c),V-lo_c)
        for o in self.T:
            a=abs(o[2]); sg=1 if o[2]>=0 else -1
            a=min(max(a,self.tlo),self.thi); o[2]=sg*a
            w=(math.cos(a)+math.sin(a))/2
            o[0]=min(max(o[0],w),V-w); o[1]=min(max(o[1],w),V-w)
    def step(self, rate=1.0, rot=True):
        objs=self.A+self.T; n=len(objs); NA=len(self.A)
        P=[verts(o) for o in objs]
        tot=0.0; mx=0.0
        for i in range(n):
            for j in range(i+1,n):
                oi,oj=objs[i],objs[j]
                if abs(oi[0]-oj[0])>1.5 or abs(oi[1]-oj[1])>1.5: continue
                r=sat(P[i],P[j],oi[2],oj[2])
                if r is None: continue
                ov,nx,ny=r; tot+=ov*ov; mx=max(mx,ov)
                m=(ov*0.5+1e-7)*rate
                oi[0]+=nx*m; oi[1]+=ny*m; oj[0]-=nx*m; oj[1]-=ny*m
                if rot and (i>=NA or j>=NA):
                    for k in (i,j):
                        if k>=NA and self.rnd.random()<0.3:
                            objs[k][2]+=self.rnd.gauss(0,0.01*rate)
        self.clamp()
        return tot,mx
    def lp_residual(self):
        P=[verts(o) for o in self.T]
        worst=0.0
        for c in self.lines:
            tch=[ch for ch in (chord(Q,c) for Q in P) if ch]
            cch=[(o[0]-s/2,o[0]+s/2) for o in self.A if abs(o[1]-c)<s/2]
            worst=max(worst,lp_need(tch,cch))
            tch=[ch for ch in (chord(Q,c,True) for Q in P) if ch]
            cch=[(o[1]-s/2,o[1]+s/2) for o in self.A if abs(o[0]-c)<s/2]
            worst=max(worst,lp_need(tch,cch))
        return worst
    def lp_push(self, rate):
        # crude: for lines with violation, jiggle T squares crossing them
        P=[verts(o) for o in self.T]
        for c in self.lines:
            for vert in (False,True):
                tch=[chord(Q,c,vert) for Q in P]
                tcl=[t for t in tch if t]
                if vert: cch=[(o[1]-s/2,o[1]+s/2) for o in self.A if abs(o[0]-c)<s/2]
                else: cch=[(o[0]-s/2,o[0]+s/2) for o in self.A if abs(o[1]-c)<s/2]
                v=lp_need(tcl,cch)
                if v>1e-9:
                    for k,t in enumerate(tch):
                        if t:
                            o=self.T[k]
                            if vert: o[0]+= (1 if o[0]>c else -1)*v*0.3*rate
                            else: o[1]+= (1 if o[1]>c else -1)*v*0.3*rate
                            o[2]+=self.rnd.gauss(0,0.01*rate)
        self.clamp()
def run(mode,tlo,thi,seed,iters):
    rnd=random.Random(seed); C=Conf(mode,tlo,thi,rnd); C.init()
    best=(1e9,None)
    for it in range(iters):
        rate=1.0 if it<iters*0.7 else 0.5
        if it%50==0:
            for o in C.A+C.T:
                o[0]+=rnd.gauss(0,0.002); o[1]+=rnd.gauss(0,0.002)
        tot,mx=C.step(rate)
        if mode=='F' and it%5==0: C.lp_push(rate)
        if it%100==99 or it==iters-1:
            lp=C.lp_residual() if mode=='F' else 0.0
            sc=max(mx,lp)
            if sc<best[0]: best=(sc,json.loads(json.dumps({'A':C.A,'T':C.T,'mx':mx,'lp':lp})))
            if sc<1e-9: break
    return best
if __name__=='__main__':
    mode=sys.argv[1]; tlo=float(sys.argv[2]); thi=float(sys.argv[3]); seeds=[int(x) for x in sys.argv[4].split(',') if x]; iters=int(sys.argv[5])
    out=sys.argv[6] if len(sys.argv)>6 else None
    res=[]
    for sd in seeds:
        sc,b=run(mode,tlo,thi,sd,iters)
        print('seed %d best residual %.3e (pen %.2e lp %.2e) tilts %s'%(sd,sc,b['mx'],b['lp'],[round(math.degrees(abs(o[2])),2) for o in b['T']]),flush=True)
        b['seed']=sd; b['score']=sc; res.append(b)
    if out: json.dump(res,open(out,'w'))
