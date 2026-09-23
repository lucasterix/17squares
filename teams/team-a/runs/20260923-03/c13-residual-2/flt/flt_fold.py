# HEURISTIC float exploration (never evidence) of the type-X relaxation R2M-X(m) with folded footprints.
# Per square: phase intervals A[k][l] = x-phase projection of T cap (C_k x C_l) (minus ks), row chord
# lengths on sample lines, vertical chord lengths on sample column lines.
import math, sys, itertools, time
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
NA=32; PH=[d+h*(i+0.5)/NA for i in range(NA)]
NL=8; RL=[[l*s+d+h*(j+0.5)/NL for j in range(NL)] for l in range(4)]
def verts(x,y,th):
    c=math.cos(th)/2; sn=math.sin(th)/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def clip(P,x0,x1,y0,y1):
    def cl(P,f,inside):
        out=[]
        n=len(P)
        for i in range(n):
            A=P[i]; B=P[(i+1)%n]
            ia=inside(A); ib=inside(B)
            if ia: out.append(A)
            if ia!=ib: out.append(f(A,B))
        return out
    def ix(v):
        return lambda A,B:(v, A[1]+(B[1]-A[1])*(v-A[0])/(B[0]-A[0]))
    def iy(v):
        return lambda A,B:(A[0]+(B[0]-A[0])*(v-A[1])/(B[1]-A[1]), v)
    for f,ins in ((ix(x0),lambda p:p[0]>=x0),(ix(x1),lambda p:p[0]<=x1),(iy(y0),lambda p:p[1]>=y0),(iy(y1),lambda p:p[1]<=y1)):
        P=cl(P,f,ins)
        if not P: return []
    return P
def area(P):
    return abs(sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))))/2
def chlen(P,c,vert=False):
    xs=[]
    for i in range(4):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%4]
        if vert: x1,y1,x2,y2=y1,x1,y2,x2
        if (y1-c)*(y2-c)<0: xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    return (max(xs)-min(xs)) if len(xs)==2 else 0.0
class Sq:
    __slots__=('x','y','sg','t','P','A','rowch','colch')
    def __init__(self,x,y,sg,t):
        self.x=x; self.y=y; self.sg=sg; self.t=t; P=verts(x,y,sg*t); self.P=P
        A={}
        for k in range(4):
            for l in range(4):
                Q=clip(P,k*s+d,(k+1)*s,l*s+d,(l+1)*s)
                if Q and area(Q)>1e-12:
                    xs=[p[0] for p in Q]; A[(k,l)]=(min(xs)-k*s,max(xs)-k*s)
        self.A=A
        self.rowch=[[chlen(P,c) for c in RL[l]] for l in range(4)]
        self.colch=[[chlen(P,a+k*s,True) for k in range(4)] for a in PH]
def sep(P,Q):
    for R in (P,Q):
        for i in range(4):
            (x1,y1),(x2,y2)=R[i],R[(i+1)%4]
            nx,ny=y2-y1,x1-x2
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            if max(a)<=min(b)+1e-12 or max(b)<=min(a)+1e-12: return True
    return False
def row_ok(sqs,m):
    for l in range(4):
        for j in range(NL):
            if sum(q.rowch[l][j] for q in sqs)>g+m[l]+1e-12: return False
    return True
def fold_ok(sqs,m):
    # per row l: at each phase sample (and exact interval overlap) distinct columns <= m_l; ordering for m_l==1
    for l in range(4):
        iv=[(k,q.A[(k,l)]) for q in sqs for k in range(4) if (k,l) in q.A]
        if m[l]==0:
            if iv: return False
            continue
        if m[l]==1:
            for (k1,(a1,b1)),(k2,(a2,b2)) in itertools.combinations(iv,2):
                if k1==k2: continue
                if min(b1,b2)>max(a1,a2)+1e-12: return False
                # ordering
                if k1<k2 and a1>=b2-1e-12: return False
                if k2<k1 and a2>=b1-1e-12: return False
        else:
            for a in PH:
                ks={k for (k,(a0,b0)) in iv if a0<a<b0}
                if len(ks)>m[l]: return False
    return True
def csp_ok(sqs,m):
    rows=[l for l in range(4) if m[l]>0]
    cands=[]
    for combo in itertools.product(*[list(itertools.combinations(range(4),m[l])) for l in rows]):
        cands.append(combo)
    feas=[]
    for i,a in enumerate(PH):
        forced={}
        for q in sqs:
            for (k,l),(a0,b0) in q.A.items():
                if a0<a<b0: forced.setdefault(l,set()).add(k)
        need=[]
        for k in range(4):
            sm=sum(q.colch[i][k] for q in sqs)
            need.append(max(0,math.ceil(sm-g-1e-12)) if sm>g else 0)
        ok=[]
        for combo in cands:
            good=True
            for r,l in enumerate(rows):
                if not forced.get(l,set())<=set(combo[r]): good=False; break
            if not good: continue
            mk=[0,0,0,0]
            for r in range(len(rows)):
                for k in combo[r]: mk[k]+=1
            if all(mk[k]>=need[k] for k in range(4)): ok.append(combo)
        if not ok: return False
        feas.append(ok)
    prev=feas[0]
    for i in range(1,NA):
        prev=[c for c in feas[i] if any(all(all(x<=y for x,y in zip(p[r],c[r])) for r in range(len(rows))) for p in prev)]
        if not prev: return False
    return True
if __name__=='__main__':
    m=tuple(int(c) for c in sys.argv[1]); tl=[math.radians(float(v)) for v in sys.argv[2].split(',')]
    step=float(sys.argv[3]); maxfound=int(sys.argv[4]) if len(sys.argv)>4 else 3
    t0=time.time(); opts=[]
    for j in range(4):
        w=math.cos(tl[j])+math.sin(tl[j]); n=int((V-w)/step)+1; lst=[]
        for ix in range(n):
            for iy in range(n):
                for sg in (-1,1):
                    q=Sq(w/2+ix*step,w/2+iy*step,sg,tl[j])
                    if row_ok([q],m) and fold_ok([q],m) and csp_ok([q],m): lst.append(q)
        opts.append(lst)
    print('options',[len(o) for o in opts],'%.1fs'%(time.time()-t0),flush=True)
    found=[0]; nodes=[0]
    def rec(j,ch):
        if found[0]>=maxfound: return
        if j==4:
            found[0]+=1
            print('FEASIBLE',[(round(q.x,3),round(q.y,3),q.sg,round(math.degrees(q.t),2)) for q in ch],flush=True)
            return
        for q in opts[j]:
            nodes[0]+=1
            if any(abs(p.x-q.x)<1.25 and abs(p.y-q.y)<1.25 and not sep(p.P,q.P) for p in ch): continue
            nc=ch+[q]
            if not row_ok(nc,m) or not fold_ok(nc,m): continue
            if j>=1 and not csp_ok(nc,m): continue
            rec(j+1,nc)
    rec(0,[])
    print('nodes',nodes[0],'found',found[0],'%.1fs'%(time.time()-t0),flush=True)
