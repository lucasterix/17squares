# HEURISTIC float discovery only (never evidence).
# Relaxation R2M-P (T squares only): four unit squares T; hole-pattern data on a phase grid:
#   K(a) (column multiset), Lam(b) (row multiset), sorted-monotone; at every grid phase pair (a,b)
#   a 3-cell hole set H with column multiset K(a), row multiset Lam(b), containing the cells whose probe
#   (a+ks, b+ls) lies in some T interior; row caps: sum_T ch(b+ls) <= gamma + mult_l(Lam(b)) and the
#   line packing floor 4 - mult_l <= LP(b+ls); columns likewise.
import math, random, sys, json, itertools
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
MS=[m for m in itertools.combinations_with_replacement(range(4),3)]   # 20 sorted multisets
def mult(m): 
    c=[0,0,0,0]
    for x in m: c[x]+=1
    return tuple(c)
MULT={m:mult(m) for m in MS}
CELLS=[(k,l) for k in range(4) for l in range(4)]
HSETS={}
for H in itertools.combinations(CELLS,3):
    K=tuple(sorted(k for k,l in H)); L=tuple(sorted(l for k,l in H))
    HSETS.setdefault((K,L),[]).append(frozenset(H))
def compat(K,L,P):
    for H in HSETS.get((K,L),()):
        if P<=H: return True
    return False
def leq(m1,m2):  # sorted monotone order: m1 <= m2 entrywise
    return all(x<=y for x,y in zip(m1,m2))
def verts(x,y,th):
    c=math.cos(th)/2; sn=math.sin(th)/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def chord(P,c,vert=False):
    xs=[]
    for i in range(4):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%4]
        if vert: x1,y1,x2,y2=y1,x1,y2,x2
        if (y1-c)*(y2-c)<0: xs.append(x1+(c-y1)*(x2-x1)/(y2-y1))
    if len(xs)<2: return None
    return (min(xs),max(xs))
def inside(P,x,y):
    for i in range(4):
        (x1,y1),(x2,y2)=P[i],P[(i+1)%4]
        if (x2-x1)*(y-y1)-(y2-y1)*(x-x1)<=0: return False
    return True
def lp_count(tch):
    ev=sorted(tch); cur=0.0; n=0
    for a,b in ev:
        if a>cur: n+=math.floor(a-cur+1e-12)
        cur=max(cur,b)
    n+=math.floor(V-cur+1e-12)
    return n
class Eval:
    def __init__(self, N=12):
        self.N=N
        self.ph=[d+h*(i+0.5)/N for i in range(N)]
    def data(self, T):
        P=[verts(*t) for t in T]
        N=self.N; ph=self.ph
        rowlb=[]; collb=[]
        for b in ph:
            lb=[0,0,0,0]
            for l in range(4):
                c=b+l*s
                chs=[ch for ch in (chord(Q,c) for Q in P) if ch]
                tot=sum(y-x for x,y in chs)
                need=max(0,math.ceil(tot-g-1e-12)) if tot>g else 0
                need=max(need,4-lp_count(chs))
                lb[l]=need
            rowlb.append(tuple(lb))
        for a in ph:
            lb=[0,0,0,0]
            for k in range(4):
                c=a+k*s
                chs=[ch for ch in (chord(Q,c,True) for Q in P) if ch]
                tot=sum(y-x for x,y in chs)
                need=max(0,math.ceil(tot-g-1e-12)) if tot>g else 0
                need=max(need,4-lp_count(chs))
                lb[k]=need
            collb.append(tuple(lb))
        Pset=[[frozenset((k,l) for k in range(4) for l in range(4) if any(inside(Q,a+k*s,b+l*s) for Q in P)) for b in ph] for a in ph]
        return rowlb,collb,Pset
    def score(self, T):
        rowlb,collb,Pset=self.data(T)
        N=self.N; sc=0
        # column need at a: max over b of per-column counts, combined with chord lb
        for r in range(N):
            need=list(collb[r])
            for c in range(N):
                cnt=[0,0,0,0]
                for (k,l) in Pset[r][c]: cnt[k]+=1
                need=[max(x,y) for x,y in zip(need,cnt)]
            sc+=max(0,sum(need)-3)
        for c in range(N):
            need=list(rowlb[c])
            for r in range(N):
                cnt=[0,0,0,0]
                for (k,l) in Pset[r][c]: cnt[l]+=1
                need=[max(x,y) for x,y in zip(need,cnt)]
            sc+=max(0,sum(need)-3)
        return sc
    def csp(self, T):
        rowlb,collb,Pset=self.data(T); N=self.N
        Kdom=[[m for m in MS if all(MULT[m][k]>=collb[r][k] for k in range(4))] for r in range(N)]
        Ldom=[[m for m in MS if all(MULT[m][l]>=rowlb[c][l] for l in range(4))] for c in range(N)]
        # DFS on K sequence, maintain Lambda domains
        sol=[None]*N
        def lam_chain(D):
            # exists monotone chain through domains
            prev=[m for m in D[0]]
            for c in range(1,N):
                prev=[m for m in D[c] if any(leq(p,m) for p in prev)]
                if not prev: return False
            return True
        def rec(r, Ld, lastK):
            if r==N: return True
            for K in Kdom[r]:
                if lastK is not None and not leq(lastK,K): continue
                nL=[[L for L in Ld[c] if compat(K,L,Pset[r][c])] for c in range(N)]
                if any(not x for x in nL): continue
                if not lam_chain(nL): continue
                sol[r]=K
                if rec(r+1,nL,K): return True
            return False
        return rec(0,Ldom,None), sol
def overlap(T):
    P=[verts(*t) for t in T]; tot=0.0
    for i in range(4):
        for x,y in P[i]:
            tot+=max(0,-x)+max(0,x-V)+max(0,-y)+max(0,y-V)
        for j in range(i+1,4):
            best=1e9
            for th in (T[i][2],T[j][2]):
                c=math.cos(th); sn=math.sin(th)
                for nx,ny in ((c,sn),(-sn,c)):
                    a=[nx*x+ny*y for x,y in P[i]]; b=[nx*x+ny*y for x,y in P[j]]
                    ov=min(max(a),max(b))-max(min(a),min(b))
                    best=min(best,ov)
            if best>0: tot+=best
    return tot
def search(seed, iters, tl, th, N=12):
    rnd=random.Random(seed); E=Eval(N)
    T=[(rnd.uniform(0.7,V-0.7),rnd.uniform(0.7,V-0.7),rnd.choice([-1,1])*math.radians(rnd.uniform(tl[j],th[j]))) for j in range(4)]
    def f(T): return E.score(T)+100*overlap(T)
    cur=f(T); step=0.3
    for it in range(iters):
        j=rnd.randrange(4); x,y,t=T[j]
        sg=1 if t>=0 else -1
        if rnd.random()<0.05: sg=-sg
        a=min(max(math.degrees(abs(t))+rnd.gauss(0,1),tl[j]),th[j])
        nt=(x+rnd.gauss(0,step),y+rnd.gauss(0,step),sg*math.radians(a))
        NT=list(T); NT[j]=nt; v=f(NT)
        if v<=cur: T,cur=NT,v
        if it%500==499: step=max(0.02,step*0.8)
        if cur==0: break
    return cur,T
if __name__=='__main__':
    seeds=[int(x) for x in sys.argv[1].split(',') if x]; iters=int(sys.argv[2])
    tl=[11.18,8.7,6.2,0.9]; th=[12,12,12,12]
    out=[]
    for sd in seeds:
        sc,T=search(sd,iters,tl,th)
        res=None
        if sc==0:
            ok,sol=Eval(12).csp(T); res=ok
        print('seed',sd,'score',sc,'csp',res,'T',[(round(x,3),round(y,3),round(math.degrees(t),2)) for x,y,t in T],flush=True)
        out.append({'seed':sd,'score':sc,'csp':res,'T':T})
    if len(sys.argv)>3: json.dump(out,open(sys.argv[3],'w'))
