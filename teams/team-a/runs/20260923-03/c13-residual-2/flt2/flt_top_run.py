# HEURISTIC driver: python3 flt_top_run.py t1,t2,t3,t4 NSUB NP [MAXTUP]
import sys, time, math, itertools
sys.path.insert(0, '.')
from flt_top import *
MS=[m for m in itertools.combinations_with_replacement(range(4),3)]
def mult(m): return [m.count(i) for i in range(4)]
def feasH(K,L,P):
    kc=mult(K); lc=mult(L)
    for (k,l) in P:
        kc[k]-=1; lc[l]-=1
    if min(kc)<0 or min(lc)<0: return False
    rest=3-len(P)
    if rest==0: return True
    free=[(k,l) for k in range(4) for l in range(4) if (k,l) not in P and kc[k]>0 and lc[l]>0]
    for comb in itertools.combinations(free,rest):
        a=[0]*4; b=[0]*4
        for k,l in comb: a[k]+=1; b[l]+=1
        if a==kc and b==lc: return True
    return False
def stage2(tl,tp,sites,PH,NPf):
    # tp: list of (ci,sg,ex,ey); sites: list of (i,l)
    C=[]
    for j,(ci,sg,ex,ey) in enumerate(tp):
        n1,n2=frame(tl[j],sg)
        cx=CORNERS[ci][0]+s/2+sites[j][0]*s+ex; cy=CORNERS[ci][1]+s/2+sites[j][1]*s+ey
        w=math.cos(tl[j])+math.sin(tl[j])
        if cx-w/2<0 or cx+w/2>V or cy-w/2<0 or cy+w/2>V: return 'container'
        C.append((cx,cy,n1,n2))
    Ps=[verts(*c) for c in C]
    for i in range(4):
        for j in range(i+1,4):
            if not sep(Ps[i],Ps[j]): return 'overlap'
    n=len(PH)
    P=[[None]*n for _ in range(n)]
    for r,a in enumerate(PH):
        for c,b in enumerate(PH):
            cells=[]
            for (cx,cy,n1,n2) in C:
                for k in range(4):
                    for l in range(4):
                        if inside(a+k*s,b+l*s,cx,cy,n1,n2): cells.append((k,l))
            if len(cells)>3 or len(set(cells))<len(cells): return 'p3fine'
            P[r][c]=cells
    # unary LP
    DK=[]; DL=[]
    for r,a in enumerate(PH):
        need=[]
        for k in range(4):
            x=a+k*s; chs=[ch for ch in (chord(cx,cy,n1,n2,x,True) for (cx,cy,n1,n2) in C) if ch]
            need.append(max(0,4-lp(chs)))
        colmax=[max(sum(1 for (k,l) in P[r][c] if k==kk) for c in range(n)) for kk in range(4)]
        DK.append([m for m in MS if all(mult(m)[k]>=max(need[k],colmax[k]) for k in range(4))])
    for c,b in enumerate(PH):
        need=[]
        for l in range(4):
            y=b+l*s; chs=[ch for ch in (chord(cx,cy,n1,n2,y) for (cx,cy,n1,n2) in C) if ch]
            need.append(max(0,4-lp(chs)))
        rowmax=[max(sum(1 for (k,l) in P[r][c] if l==ll) for r in range(n)) for ll in range(4)]
        DL.append([m for m in MS if all(mult(m)[l]>=max(need[l],rowmax[l]) for l in range(4))])
    if any(not D for D in DK): return 'lp/fold-col'
    if any(not D for D in DL): return 'lp/fold-row'
    # arc consistency on the (r,c) pair constraints
    changed=True
    while changed:
        changed=False
        for r in range(n):
            nd=[K for K in DK[r] if all(any(feasH(K,L,P[r][c]) for L in DL[c]) for c in range(n))]
            if len(nd)<len(DK[r]): DK[r]=nd; changed=True
            if not nd: return 'joint'
        for c in range(n):
            nd=[L for L in DL[c] if all(any(feasH(K,L,P[r][c]) for K in DK[r]) for r in range(n))]
            if len(nd)<len(DL[c]): DL[c]=nd; changed=True
            if not nd: return 'joint'
    # MRS chains (sorted multisets nondecreasing): forward/backward pruning
    def leq(m1,m2): return all(x<=y for x,y in zip(m1,m2))
    for D in (DK,DL):
        for i in range(1,n):
            D[i]=[m for m in D[i] if any(leq(p,m) for p in D[i-1])]
            if not D[i]: return 'mrs'
        for i in range(n-2,-1,-1):
            D[i]=[m for m in D[i] if any(leq(m,q) for q in D[i+1])]
            if not D[i]: return 'mrs'
    return 'SURVIVE'
if __name__=='__main__':
    tl=[math.radians(float(v)) for v in sys.argv[1].split(',')]; nsub=int(sys.argv[2]); NP=int(sys.argv[3])
    maxtup=int(sys.argv[4]) if len(sys.argv)>4 else 200
    PH=[d+h*(i+0.5)/NP for i in range(NP)]
    t0=time.time(); Cands=[]
    for j,t in enumerate(tl):
        w=math.cos(t)+math.sin(t); r=(s*w-1)/2; lst=[]
        grid=[-r+2*r*i/(nsub-1) for i in range(nsub)]
        for ci,kap in enumerate(CORNERS):
            if j==0 and ci!=0: continue
            for sg in (1,-1):
                if j==0 and sg!=1: continue
                n1,n2=frame(t,sg)
                for u in grid:
                    for v in grid:
                        ex=u*n1[0]+v*n2[0]; ey=u*n1[1]+v*n2[1]
                        cx=kap[0]+s/2+s+ex; cy=kap[1]+s/2+s+ey
                        cn=[len(cells_at(a,b,cx,cy,n1,n2)) for a in PH for b in PH]
                        lst.append((ci,sg,ex,ey,cn))
        Cands.append(lst)
    tuples=[]
    def rec(j,used,acc,ch):
        if len(tuples)>=maxtup: return
        if j==4: tuples.append(ch); return
        for o in Cands[j]:
            if used>>o[0]&1: continue
            na=[x+y for x,y in zip(acc,o[4])]
            if max(na)>3: continue
            rec(j+1,used|1<<o[0],na,ch+[o[:4]])
    rec(0,0,[0]*(NP*NP),[])
    print('P3 tuples (capped)',len(tuples),'%.1fs'%(time.time()-t0),flush=True)
    from collections import Counter
    stat=Counter(); ex=None
    sitelist=[(i,l) for i in range(3) for l in range(3)]
    for tp in tuples:
        for sites in itertools.permutations(sitelist,4):
            res=stage2(tl,tp,sites,PH,NP)
            stat[res]+=1
            if res=='SURVIVE' and ex is None: ex=(tp,sites)
    print(dict(stat),'%.1fs'%(time.time()-t0))
    if ex: print('EXAMPLE',[(o[0],o[1],round(o[2],4),round(o[3],4)) for o in ex[0]],ex[1])
