"""xaudit-family-B: INDEPENDENT exact replay of family-B's same-cell certificate.
Imports nothing from family-B. Own derivation of every quantity; different geometry:
  * octagons R (+) rho*Q_theta_c are built as the convex hull (monotone chain) of the 16 corner sums, not as half-planes;
  * 'strictly inside an open polygon' is tested by strict cross products (CCW hull);
  * region vertices = box corners + polygon vertices + pairwise edge-segment crossings (own seg_isect);
  * Lemma-2 quadrants modelled as open rectangles clipped to a bounding box (uniform treatment);
  * tiling verified by ELEMENTARY STRIPS (for every elementary u1-strip the u2-intervals must exactly partition [-U,U]).
Per-leaf verdict: EXCLUDED (with my own status) or FAIL. Prints done/total per cell; exit 1 on any failure."""
import sys, json, time
from fractions import Fraction as F
from math import isqrt
from multiprocessing import Pool

V=F(11689,2500); s=F(3937,4000); d=V-4*s; g=V-4; D=s+d
UMAX=F(41422,10**5); U45=F(41421,10**5)
Q2LO=F(141421356,10**8); Q2HI=F(141421357,10**8)
assert Q2LO**2<2<Q2HI**2 and 2*UMAX/(1-UMAX**2)>1 and 2*U45/(1-U45**2)<1 and 2*g>1
BIG=V+10; SMALL=F(-10)

def frame(u):
    den=1+u*u; return ((1-u*u)/den, 2*u/den)
def wid(u):
    c,sn=frame(u); return abs(c)+abs(sn)
def fofw(w): return w-g*(w*w-1)
def sqrt_up(q):
    q=F(q); return F(isqrt(q.numerator*q.denominator)+1, q.denominator)

def angle_data(lo,hi):
    """theta=2atan u. eps >= sup|theta-theta_c|; w in [wmin,wmax]; f in [fmin,fmax] on the u-interval."""
    uc=(lo+hi)/2
    assert 1+hi*uc>0 and 1+lo*uc>0
    eps=2*max((hi-uc)/(1+hi*uc),(uc-lo)/(1+uc*lo))     # atan x <= x, atan b - atan a = atan((b-a)/(1+ab))
    wmin=F(1) if lo<=0<=hi else min(wid(lo),wid(hi))     # w concave in theta on [0,pi/2], min at endpoint / at 0
    if max(abs(lo),abs(hi))>=U45: wmax=Q2HI; fmin=Q2LO-g   # w<=sqrt2, f>=sqrt2-gamma
    else: wmax=max(wid(lo),wid(hi)); fmin=fofw(wmax)      # w monotone in |theta| on [0,pi/4], f decreasing in w
    fmax=fofw(wmin)
    return uc,eps,wmin,wmax,fmin,fmax

def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
def hull(pts):
    pts=sorted(set(pts))
    if len(pts)<=2: return pts
    lo=[]
    for p in pts:
        while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0: lo.pop()
        lo.append(p)
    up=[]
    for p in reversed(pts):
        while len(up)>=2 and cross(up[-2],up[-1],p)<=0: up.pop()
        up.append(p)
    return lo[:-1]+up[:-1]          # CCW, no repeated / collinear points

def strictly_inside(poly,p):
    m=len(poly)
    for i in range(m):
        if cross(poly[i],poly[(i+1)%m],p)<=0: return False
    return True

def seg_isect(p1,p2,q1,q2):
    r=(p2[0]-p1[0],p2[1]-p1[1]); q=(q2[0]-q1[0],q2[1]-q1[1])
    den=r[0]*q[1]-r[1]*q[0]
    if den==0: return None
    w=(q1[0]-p1[0],q1[1]-p1[1])
    t=(w[0]*q[1]-w[1]*q[0])/den; u=(w[0]*r[1]-w[1]*r[0])/den
    if 0<=t<=1 and 0<=u<=1: return (p1[0]+t*r[0],p1[1]+t*r[1])
    return None

def rects(k,r):
    C=[(i*s+d,(i+1)*s) for i in range(4)]; B=[(i+g,F(i+1)) for i in range(4)]
    out=[]
    for kp in range(4):
        if kp==k: continue
        for i in range(4): out.append((C[kp][0],C[kp][1],B[i][0],B[i][1]))
    for i in range(4):
        for l in range(4):
            if l==r: continue
            out.append((B[i][0],B[i][1],C[l][0],C[l][1]))
    assert len(out)==24
    return out

def octagon(rect,c,sn,rho):
    x1,x2,y1,y2=rect
    sq=[]
    for a in (F(-1,2),F(1,2)):
        for b in (F(-1,2),F(1,2)):
            sq.append((rho*(a*c-b*sn), rho*(a*sn+b*c)))
    pts=[(px+qx,py+qy) for (px,py) in ((x1,y1),(x2,y1),(x2,y2),(x1,y2)) for (qx,qy) in sq]
    return hull(pts)

class Region:
    def __init__(self,k,r,uc,eps,wmin,wmax,fmin):
        self.c,self.sn=frame(uc); rho=1/(1+eps)
        lox=max(wmin/2,k*s+fmin/2); hix=min(V-wmin/2,(k+1)*s+d-fmin/2)
        loy=max(wmin/2,r*s+fmin/2); hiy=min(V-wmin/2,(r+1)*s+d-fmin/2)
        self.box=(lox,hix,loy,hiy); self.empty=(lox>hix) or (loy>hiy)
        self.polys=[]
        if self.empty: return
        for rc in rects(k,r):
            P=octagon(rc,self.c,self.sn,rho)
            xs=[p[0] for p in P]; ys=[p[1] for p in P]
            if max(xs)<=lox or min(xs)>=hix or max(ys)<=loy or min(ys)>=hiy: continue   # open polygon misses the closed box
            self.polys.append(P)
        if k in (1,2) and r in (1,2):
            xl=k*s+wmin/2; xr=(k+1)*s+d-wmin/2; yb=r*s+wmin/2; yt=(r+1)*s+d-wmin/2
            for (ax,bx,ay,by) in ((xr,BIG,yt,BIG),(SMALL,xl,SMALL,yb),(SMALL,xl,yt,BIG),(xr,BIG,SMALL,yb)):
                self.polys.append(hull([(ax,ay),(bx,ay),(bx,by),(ax,by)]))
        self.cands=None
    def inbox(self,p):
        lox,hix,loy,hiy=self.box; return lox<=p[0]<=hix and loy<=p[1]<=hiy
    def candidates(self):
        if self.cands is not None: return self.cands
        lox,hix,loy,hiy=self.box
        corners=[(lox,loy),(hix,loy),(hix,hiy),(lox,hiy)]
        segs=[(corners[i],corners[(i+1)%4]) for i in range(4)]
        pts=set(corners)
        for P in self.polys:
            m=len(P)
            for i in range(m):
                pts.add(P[i]); segs.append((P[i],P[(i+1)%m]))
        n=len(segs)
        for i in range(n):
            a1,a2=segs[i]
            for j in range(i+1,n):
                p=seg_isect(a1,a2,segs[j][0],segs[j][1])
                if p is not None: pts.add(p)
        self.cands=[p for p in pts if self.inbox(p) and not any(strictly_inside(P,p) for P in self.polys)]
        return self.cands
    def support(self,n):
        cs=self.candidates()
        if not cs: return None
        return max(n[0]*p[0]+n[1]*p[1] for p in cs)

def test_leaf(k,r,u1,u2):
    """returns (excluded:bool, status:str, margin or None)"""
    uc1,e1,wmin1,wmax1,fmin1,fmax1=angle_data(*u1); uc2,e2,wmin2,wmax2,fmin2,fmax2=angle_data(*u2)
    if fmax1+fmax2<=D: return True,'F<=D',None
    R1=Region(k,r,uc1,e1,wmin1,wmax1,fmin1); R2=Region(k,r,uc2,e2,wmin2,wmax2,fmin2)
    if R1.empty or R2.empty: return True,'emptybox',None
    if not R1.candidates(): return True,'R1empty',None
    if not R2.candidates(): return True,'R2empty',None
    dx=max(R1.box[1]-R2.box[0],R2.box[1]-R1.box[0],F(0)); dy=max(R1.box[3]-R2.box[2],R2.box[3]-R1.box[2],F(0))
    Dg=sqrt_up(dx*dx+dy*dy)
    c1,s1=R1.c,R1.sn; c2,s2=R2.c,R2.sn
    Wc=abs(c1*c2+s1*s2)+abs(s1*c2-c1*s2)
    cn=F(1,2)+Wc/2-F(3,4)*(e1+e2)
    worst=None
    for n,en in (((c1,s1),e1),((-s1,c1),e1),((c2,s2),e2),((-s2,c2),e2)):
        for sg in (1,-1):
            nn=(sg*n[0],sg*n[1])
            lhs=R1.support(nn)+R2.support((-nn[0],-nn[1]))+en*Dg
            m=cn-lhs
            if worst is None or m<worst: worst=m
            if m<=0: return False,'FAIL',m
    return True,'OK',worst

def strip_tiling(leaves):
    boxes=[(F(L['u1'][0]),F(L['u1'][1]),F(L['u2'][0]),F(L['u2'][1])) for L in leaves]
    for (a,b,c,e) in boxes:
        if not (-UMAX<=a<b<=UMAX and -UMAX<=c<e<=UMAX): return False,"box outside domain or degenerate"
    xs=sorted(set([a for a,_,_,_ in boxes]+[b for _,b,_,_ in boxes]))
    if xs[0]!=-UMAX or xs[-1]!=UMAX: return False,"u1 breakpoints do not span [-U,U]"
    for i in range(len(xs)-1):
        lo,hi=xs[i],xs[i+1]
        ivs=sorted((c,e) for (a,b,c,e) in boxes if a<=lo and hi<=b)
        cur=-UMAX
        for (c,e) in ivs:
            if c!=cur: return False,f"strip [{lo},{hi}]: gap/overlap at u2={cur} (next starts {c})"
            cur=e
        if cur!=UMAX: return False,f"strip [{lo},{hi}]: ends at {cur}"
    return True,f"strip tiling OK ({len(xs)-1} elementary strips)"

def work(args):
    k,r,u1,u2,status=args
    ok,st,m=test_leaf(k,r,(F(u1[0]),F(u1[1])),(F(u2[0]),F(u2[1])))
    return ok,st,(None if m is None else float(m)),status

if __name__=="__main__":
    files=sys.argv[1:]; allok=True; out=open(f"myreplay_{'_'.join(f.split('/')[-1][5:9] for f in files)}.log","a")
    def log(msg):
        print(msg,flush=True); out.write(msg+"\n"); out.flush()
    for fn in files:
        t0=time.time(); leaves=[json.loads(l) for l in open(fn)]
        k,r=leaves[0]['k'],leaves[0]['r']; assert all(L['k']==k and L['r']==r for L in leaves)
        okT,msgT=strip_tiling(leaves); log(f"{fn}: {len(leaves)} leaves; {msgT}"); allok&=okT
        tasks=[(k,r,L['u1'],L['u2'],L['status']) for L in leaves]
        done=0; fails=0; mism=0; stat={}; minm=None
        with Pool(int(__import__('os').environ.get('NPROC','4'))) as pool:
            for i,(ok,st,m,st0) in enumerate(pool.imap(work,tasks,chunksize=8)):
                done+=1; stat[st]=stat.get(st,0)+1
                if not ok: fails+=1; log(f"  LEAF FAILED: {tasks[i]} margin {m}")
                if st!=st0 and not (st0 in ('OK','emptybox','R1empty','R2empty') and st in ('OK','emptybox','R1empty','R2empty')): mism+=1; log(f"  status mismatch {st0}->{st}: {tasks[i]}")
                if m is not None and (minm is None or m<minm): minm=m
                if done%200==0: log(f"  ... {fn} done {done}/{len(tasks)}")
        log(f"  {fn}: verified {done}/{len(tasks)} leaves, failures {fails}, regime-status mismatches {mism}, my statuses {stat}, min margin (eye) {minm}, {time.time()-t0:.0f}s")
        allok&=(fails==0 and done==len(tasks))
    log("MYREPLAY RESULT: "+("ALL PASSED" if allok else "FAILURE"))
    sys.exit(0 if allok else 1)
