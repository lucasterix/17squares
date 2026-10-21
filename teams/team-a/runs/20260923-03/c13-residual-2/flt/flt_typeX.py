# HEURISTIC float exploration of the type-X relaxation R2M-X(m) (Lambda constant with row profile m):
# heights and tilts fixed (e.g. the RS witness of C13_RESIDUAL), abscissae on a grid, signs +-1.
# Checks: T in [0,V]^2, disjoint; T avoids band boxes of full rows; RS rows (caps gamma+m_l) on band lines;
# column phase CSP: for each phase a (grid), forced cells Q(a) = {(k,l): T meets {a+ks} x C_l}; need a
# hole set H(a) with row counts m, Q(a) subset H(a), column caps sum ch(a+ks) <= gamma + mult_k(H(a)) and
# LP floors; H(a) monotone in a (each row's hole columns sorted-nondecreasing).
import math, sys, json, itertools
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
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
def pen(P,Q,ax):
    best=1e9
    for (nx,ny) in ax:
        a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
        ov=min(max(a),max(b))-max(min(a),min(b))
        if ov<=0: return 0.0
        best=min(best,ov)
    return best
def axes(th):
    c=math.cos(th); sn=math.sin(th); return [(c,sn),(-sn,c)]
def lp_count(tch):
    ev=sorted(tch); cur=0.0; n=0
    for a,b in ev:
        if a>cur: n+=math.floor(a-cur+1e-12)
        cur=max(cur,b)
    n+=math.floor(V-cur+1e-12); return n
def colcheck(P, m, NA=40, NB=8):
    """returns True if a monotone H(a) exists (greedy over phase grid)."""
    rows=[l for l in range(4) if m[l]>0]
    # candidate hole sets with row counts m
    cands=[]
    for combo in itertools.product(*[list(itertools.combinations(range(4),m[l])) for l in rows]):
        H=frozenset((k,l) for l,cols in zip(rows,combo) for k in cols)
        cands.append((H,combo))
    ph=[d+h*(i+0.5)/NA for i in range(NA)]
    bb=[d+h*(j+0.5)/NB for j in range(NB)]
    feas=[]
    for a in ph:
        Q=set()
        for k in range(4):
            X=a+k*s
            for l in rows:
                for b in bb:
                    Y=b+l*s
                    for Pj in P:
                        ch=chord(Pj,X,True)
                        if ch and ch[0]<Y<ch[1]: Q.add((k,l))
        caps=[]
        for k in range(4):
            X=a+k*s; chs=[c for c in (chord(Pj,X,True) for Pj in P) if c]
            tot=sum(c[1]-c[0] for c in chs)
            need=max(0,math.ceil(tot-g-1e-12)) if tot>g else 0
            need=max(need,4-lp_count(chs))
            caps.append(need)
        ok=[]
        for H,combo in cands:
            if not Q<=H: continue
            mk=[sum(1 for (k,l) in H if k==kk) for kk in range(4)]
            if all(mk[k]>=caps[k] for k in range(4)): ok.append(combo)
        if not ok: return False
        feas.append(ok)
    # monotone chain: each row's sorted hole columns nondecreasing
    prev=feas[0]
    for i in range(1,NA):
        prev=[c for c in feas[i] if any(all(all(x<=y for x,y in zip(p[r],c[r])) for r in range(len(rows))) for p in prev)]
        if not prev: return False
    return True
def rowcheck(P, m, NL=12):
    for l in range(4):
        for j in range(NL):
            Y=l*s+d+h*(j+0.5)/NL
            chs=[c for c in (chord(Pj,Y) for Pj in P) if c]
            tot=sum(c[1]-c[0] for c in chs)
            if tot>g+m[l]+1e-12: return False
            if 4-m[l]>lp_count(chs): return False
    return True
if __name__=='__main__':
    m=tuple(int(c) for c in sys.argv[1]); ys=[float(v) for v in sys.argv[2].split(',')]; tl=[math.radians(float(v)) for v in sys.argv[3].split(',')]
    step=float(sys.argv[4])
    full=[l for l in range(4) if m[l]==0]
    boxes=[[(k*s+d,l*s+d),((k+1)*s,l*s+d),((k+1)*s,(l+1)*s),(k*s+d,(l+1)*s)] for l in full for k in range(4)]
    opts=[]
    for j in range(4):
        w=math.cos(tl[j])+math.sin(tl[j]); lst=[]
        x=w/2
        while x<=V-w/2:
            for sg in (-1,1):
                P=verts(x,ys[j],sg*tl[j])
                if all(pen(P,B,axes(sg*tl[j])+[(1,0),(0,1)])<=0 for B in boxes): lst.append((x,sg))
            x+=step
        opts.append(lst)
    print('per-square options',[len(o) for o in opts],flush=True)
    found=0; tested=0
    def rec(j,chosen):
        global found,tested
        if j==4:
            P=[verts(x,ys[i],sg*tl[i]) for i,(x,sg) in enumerate(chosen)]
            tested+=1
            if rowcheck(P,m) and colcheck(P,m):
                found+=1
                if found<=5: print('FEASIBLE',[(round(x,3),ys[i],sg) for i,(x,sg) in enumerate(chosen)],flush=True)
            return
        for (x,sg) in opts[j]:
            P=verts(x,ys[j],sg*tl[j]); ok=True
            for i,(xi,si) in enumerate(chosen):
                Q=verts(xi,ys[i],si*tl[i])
                if pen(P,Q,axes(sg*tl[j])+axes(si*tl[i]))>0: ok=False; break
            if ok and j>=1:
                Pp=[verts(xi,ys[i],si*tl[i]) for i,(xi,si) in enumerate(chosen+[(x,sg)])]
                if not colcheck(Pp,m,NA=16,NB=4): ok=False
            if ok: rec(j+1,chosen+[(x,sg)])
    rec(0,[])
    print('tested',tested,'found',found)
