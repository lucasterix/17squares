# HEURISTIC float exploration on the pinned domain (Lemma PIN):
# each T_j: corner kappa_j (bijection onto the four corners of cl(I^2)), gap cross (i,l) in {1,2,3}^2,
# sign, offset e = u n1 + v n2 with |u|,|v| <= r(t_j); centre c = kappa + (s/2,s/2) + (i-1)s,(l-1)s... + e.
# Checks: container, disjointness, P3 (sum of lattice counts <= 3 on a phase grid), PW both directions.
import math, sys, itertools, random, time
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
NP=12; PH=[d+h*(i+0.5)/NP for i in range(NP)]
CORNERS=[(d,d),(d,s),(s,d),(s,s)]
def verts(x,y,th):
    c=math.cos(th)/2; sn=math.sin(th)/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def sepf(P,Q):
    for R in (P,Q):
        for i in range(4):
            (x1,y1),(x2,y2)=R[i],R[(i+1)%4]
            nx,ny=y2-y1,x1-x2
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            if max(a)<=min(b)+1e-12 or max(b)<=min(a)+1e-12: return True
    return False
def chlen(t,u):
    c=math.cos(t); sn=math.sin(t); w=c+sn
    if abs(u)>=w/2: return 0.0
    return min(1/c,(w/2-abs(u))/(sn*c))
class Cand:
    __slots__=('x','y','t','sg','P','cnt','colv','rowv','kap','cell')
    def __init__(self,x,y,t,sg,kap,cell):
        self.x=x; self.y=y; self.t=t; self.sg=sg; self.kap=kap; self.cell=cell
        self.P=verts(x,y,sg*t)
        n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
        cnt=[]
        for a in PH:
            for b in PH:
                n=0
                for k in range(4):
                    for l in range(4):
                        px=a+k*s-x; py=b+l*s-y
                        if abs(px*n1[0]+py*n1[1])<0.5 and abs(px*n2[0]+py*n2[1])<0.5: n+=1
                cnt.append(n)
        self.cnt=cnt
        self.colv=[chlen(t,a+k*s-x) for a in PH for k in range(4)]
        self.rowv=[chlen(t,b+l*s-y) for b in PH for l in range(4)]
def pw_ok(S):
    for i in range(NP):
        tot=0
        for k in range(4):
            v=S[4*i+k]
            if v>g: tot+=math.ceil(v-g-1e-12)
        if tot>3: return False
    return True
def gen(t, nsub):
    w=math.cos(t)+math.sin(t); r=(s*w-1)/2
    out=[]
    if r<0: return out
    grid=[-r+2*r*i/(nsub-1) for i in range(nsub)] if nsub>1 else [0.0]
    for ci,kap in enumerate(CORNERS):
        for i in range(3):
            for l in range(3):
                for sg in (-1,1):
                    n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
                    for u in grid:
                        for v in grid:
                            x=kap[0]+s/2+(i+1)*s-s+u*n1[0]+v*n2[0]
                            y=kap[1]+s/2+(l+1)*s-s+u*n1[1]+v*n2[1]
                            # centres: kappa+(s/2,s/2)+ i*s (i=0,1,2) as listed in C13_RESIDUAL2
                            if x<w/2 or x>V-w/2 or y<w/2 or y>V-w/2: continue
                            out.append(Cand(x,y,t,sg,ci,(i,l)))
    return out
if __name__=='__main__':
    tl=[math.radians(float(v)) for v in sys.argv[1].split(',')]; nsub=int(sys.argv[2]); maxfound=int(sys.argv[3]) if len(sys.argv)>3 else 3
    t0=time.time()
    C=[gen(t,nsub) for t in tl]
    print('candidates',[len(c) for c in C],'%.1fs'%(time.time()-t0),flush=True)
    found=[0]; nodes=[0]
    def rec(j,ch,usedk,cnt,colS,rowS):
        if found[0]>=maxfound: return
        if j==4:
            found[0]+=1
            print('FEASIBLE',[(round(q.x,4),round(q.y,4),q.sg,round(math.degrees(q.t),2),q.kap,q.cell) for q in ch],flush=True)
            return
        for q in C[j]:
            if usedk>>q.kap&1: continue
            if any(p.cell==q.cell for p in ch): continue
            nodes[0]+=1
            nc=[a+b for a,b in zip(cnt,q.cnt)]
            if max(nc)>3: continue
            ncs=[a+b for a,b in zip(colS,q.colv)]
            if not pw_ok(ncs): continue
            nrs=[a+b for a,b in zip(rowS,q.rowv)]
            if not pw_ok(nrs): continue
            if any(abs(p.x-q.x)<1.25 and abs(p.y-q.y)<1.25 and not sepf(p.P,q.P) for p in ch): continue
            rec(j+1,ch+[q],usedk|1<<q.kap,nc,ncs,nrs)
    rec(0,[],0,[0]*(NP*NP),[0.0]*(4*NP),[0.0]*(4*NP))
    print('nodes',nodes[0],'found',found[0],'%.1fs'%(time.time()-t0),flush=True)
