"""Direct-geometry validation of the MODELLING (independent of SAT): at exact rational angles inside random certified
leaves, take the extreme points of the exact (eps=0) admissible centre regions R_1, R_2 and random convex combinations;
verify by Sutherland-Hodgman clipping (exact Fractions) that
  (A) each square is in [0,V]^2, its interior misses every one of the 24 open rectangles (clip area == 0), it satisfies the
      fat-interval box and (interior cells) Lemma-2's no-double-poke;   [admissibility of the region points]
  (B) every pair (z1,z2) of such points gives squares whose intersection has POSITIVE area  [the theorem's content].
Prints done/total and any violation with exact data."""
import json, random, sys
from fractions import Fraction as F
import myreplay as M
V=M.V; s=M.s; d=M.d; g=M.g; D=M.D
def square(z,c,sn):
    x,y=z; return [(x+a*c-b*sn, y+a*sn+b*c) for (a,b) in ((F(-1,2),F(-1,2)),(F(1,2),F(-1,2)),(F(1,2),F(1,2)),(F(-1,2),F(1,2)))]
def clip(poly,hp):
    """clip CCW polygon by half-plane n.z <= b"""
    (nx,ny),b=hp; out=[]
    m=len(poly)
    for i in range(m):
        P=poly[i]; Q=poly[(i+1)%m]
        vP=nx*P[0]+ny*P[1]-b; vQ=nx*Q[0]+ny*Q[1]-b
        if vP<=0: out.append(P)
        if (vP<0 and vQ>0) or (vP>0 and vQ<0):
            t=vP/(vP-vQ); out.append((P[0]+t*(Q[0]-P[0]),P[1]+t*(Q[1]-P[1])))
    return out
def area(poly):
    if len(poly)<3: return F(0)
    return sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))/2
def clip_poly_poly(P,Qp):
    """P clipped by convex CCW polygon Qp"""
    out=P; m=len(Qp)
    for i in range(m):
        a=Qp[i]; b=Qp[(i+1)%m]
        n=(b[1]-a[1], a[0]-b[0])   # outward normal for CCW? edge direction (dx,dy) -> right normal (dy,-dx) points outward
        out=clip(out,(n, n[0]*a[0]+n[1]*a[1]))
        if not out: return out
    return out
def rect_poly(x1,x2,y1,y2): return [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
def admissible(k,r,z,u):
    c,sn=M.frame(u); w=abs(c)+abs(sn); f=M.fofw(w); Q=square(z,c,sn); errs=[]
    if not all(0<=p[0]<=V and 0<=p[1]<=V for p in Q): errs.append('containment')
    if not (k*s+f/2<=z[0]<=(k+1)*s+d-f/2 and r*s+f/2<=z[1]<=(r+1)*s+d-f/2): errs.append('fatbox')
    for rc in M.rects(k,r):
        if area(clip_poly_poly(Q,rect_poly(*rc)))>0: errs.append(('rect',rc))
    if k in (1,2) and r in (1,2):
        px=z[0]+w/2>(k+1)*s+d; mx=z[0]-w/2<k*s; py=z[1]+w/2>(r+1)*s+d; my=z[1]-w/2<r*s
        if (px and py) or (mx and my) or (mx and py) or (px and my): errs.append('doublepoke')
    return errs,Q
def rand_rational(lo,hi,den=2**20):
    a=int(lo*den); b=int(hi*den)
    if b<=a: return lo
    return max(lo,min(hi,F(random.randint(a,b),den)))
if __name__=="__main__":
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    nleaves=int(sys.argv[2]) if len(sys.argv)>2 else 40
    allleaves=[]
    for k in range(4):
        for r in range(4):
            for l in open(f'../family-B/cert_k{k}r{r}.jsonl'):
                L=json.loads(l)
                if L['status']=='OK': allleaves.append(L)
    random.shuffle(allleaves); sel=allleaves[:nleaves]
    tot_pairs=0; bad=0; done=0; minarea=None; nA=0
    for L in sel:
        k,r=L['k'],L['r']
        u1=rand_rational(F(L['u1'][0]),F(L['u1'][1])); u2=rand_rational(F(L['u2'][0]),F(L['u2'][1]))
        f1=M.fofw(M.wid(u1)); f2=M.fofw(M.wid(u2))
        regime = f1+f2>D
        regs=[]
        for u in (u1,u2):
            uc,e,wmin,wmax,fmin,fmax=M.angle_data(u,u); R=M.Region(k,r,uc,e,wmin,wmax,fmin)
            pts=[] if (R.empty) else list(R.candidates())
            # add random convex combinations of pairs of extreme points that are still in the region (test membership exactly)
            extra=[]
            for _ in range(min(20,len(pts)*len(pts))):
                a=random.choice(pts); b=random.choice(pts); t=F(random.randint(1,7),8)
                p=(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]))
                if R.inbox(p) and not any(M.strictly_inside(P,p) for P in R.polys): extra.append(p)
            regs.append(pts+extra)
        # (A) admissibility of every region point
        for u,pts in zip((u1,u2),regs):
            for z in pts:
                errs,Q=admissible(k,r,z,u); nA+=1
                if errs: bad+=1; print("ADMISSIBILITY VIOLATION",k,r,u,z,errs)
        # (B) pairwise overlap
        c1,s1=M.frame(u1); c2,s2=M.frame(u2)
        P1=[square(z,c1,s1) for z in regs[0]]; P2=[square(z,c2,s2) for z in regs[1]]
        for Q1 in P1:
            for Q2 in P2:
                A=area(clip_poly_poly(Q1,Q2)); tot_pairs+=1
                if minarea is None or A<minarea: minarea=A
                if A<=0 and regime:
                    bad+=1; print("DISJOINT PAIR FOUND (counterexample candidate):",k,r,u1,u2,Q1,Q2)
        done+=1
        print(f"leaf {done}/{len(sel)} cell ({k},{r}) u1={u1} u2={u2} regime={regime} |R1|={len(regs[0])} |R2|={len(regs[1])} pairs so far {tot_pairs} min overlap area so far {float(minarea):.6f}",flush=True)
    print(f"GEOM_VALIDATE: leaves {done}/{len(sel)}, region points admissibility-checked {nA}, pairs {tot_pairs}, violations {bad}, min pair overlap area {float(minarea) if minarea is not None else None}")
