# HEURISTIC (floats): analyse a pinned configuration (tilts, signs, corners, offsets) against the R2M
# constraints on a fine phase grid: P3, FOLD-HM per site tuple, then for site pairs: container,
# disjointness, and line packing LP with the hole multisets forced by FOLD.
import math, sys, json, itertools
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d; g=V-4
CORNERS=[(d,d),(d,s),(s,d),(s,s)]
def frame(t,sg): return (math.cos(t),sg*math.sin(t)),(-sg*math.sin(t),math.cos(t))
def inside(px,py,c,n1,n2):
    x=px-c[0]; y=py-c[1]
    return abs(x*n1[0]+y*n1[1])<0.5 and abs(x*n2[0]+y*n2[1])<0.5
def analyse(cfg, NG=48, verbose=True):
    # cfg: list of (tilt_deg, sign, corner, ex, ey); canonical centres
    T=[]
    for (tdeg,sg,ci,ex,ey) in cfg:
        t=math.radians(tdeg); n1,n2=frame(t,sg)
        T.append(((CORNERS[ci][0]+s/2+ex, CORNERS[ci][1]+s/2+ey),n1,n2,t))
    G=[d+h*(i+0.5)/NG for i in range(NG)]
    # canonical probe sets per phase: (j, M, N)
    P={}
    mx=0
    for ia,a in enumerate(G):
        for ib,b in enumerate(G):
            lst=[]
            for j,(c,n1,n2,t) in enumerate(T):
                for M in (-1,0,1,2):
                    for N in (-1,0,1,2):
                        if inside(a+M*s,b+N*s,c,n1,n2): lst.append((j,M,N))
            P[(ia,ib)]=lst; mx=max(mx,len(lst))
    if verbose: print('P3 max count', mx)
    def need_line(tup, axis, iu):
        # FOLD-HM need per column (axis 0) / row (axis 1) on line iu
        tot=0; per={}
        for k in range(-1,5):
            best=0; hm=False
            seq=[]
            for iv in range(NG):
                key=(iu,iv) if axis==0 else (iv,iu)
                cnt=0
                for (j,M,N) in P[key]:
                    m=M if axis==0 else N
                    if m+tup[j]==k: cnt+=1; seq.append((iv,j,N if axis==0 else M))
                best=max(best,cnt)
            # HM: same square, index 1 then index 0 later
            for j in range(4):
                ones=[iv for (iv,jj,q) in seq if jj==j and q==1]; zeros=[iv for (iv,jj,q) in seq if jj==j and q==0]
                if ones and zeros and min(ones)<max(zeros): hm=True
            nd=max(best,2 if hm else 0)
            if nd and not (0<=k<=3): return 99, None
            per[k]=nd; tot+=nd
        return tot, per
    res={}
    for axis in (0,1):
        ok=[]
        for tup in itertools.product(range(-1,4),repeat=4):
            worst=max(need_line(tup,axis,iu)[0] for iu in range(NG))
            if worst<=3: ok.append(tup)
        res[axis]=ok
        if verbose: print('axis',axis,'surviving tuples',ok)
    return T,res,P,G
if __name__=='__main__':
    cfg=json.loads(sys.argv[1]); NG=int(sys.argv[2]) if len(sys.argv)>2 else 40
    T,res,P,G=analyse(cfg,NG)
    # site pairs, container, disjointness
    def verts(c,n1,n2): return [(c[0]+p*n1[0]/2+q*n2[0]/2, c[1]+p*n1[1]/2+q*n2[1]/2) for p,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
    def sep(P1,P2):
        for R in (P1,P2):
            for i in range(4):
                (x1,y1),(x2,y2)=R[i],R[(i+1)%4]; nx,ny=y2-y1,x1-x2
                a=[nx*x+ny*y for x,y in P1]; b=[nx*x+ny*y for x,y in P2]
                if max(a)<=min(b)+1e-12 or max(b)<=min(a)+1e-12: return True
        return False
    for xt in res[0]:
        for yt in res[1]:
            if len(set(zip(xt,yt)))<4: continue
            Q=[]
            okc=True
            for j,(c,n1,n2,t) in enumerate(T):
                cc=(c[0]+xt[j]*s, c[1]+yt[j]*s); w=math.cos(t)+math.sin(t)
                if cc[0]-w/2< -1e-12 or cc[0]+w/2>V+1e-12 or cc[1]-w/2< -1e-12 or cc[1]+w/2>V+1e-12: okc=False
                Q.append(verts(cc,n1,n2))
            dis=all(sep(Q[i],Q[j]) for i in range(4) for j in range(i+1,4))
            print('sites',list(zip(xt,yt)),'container',okc,'disjoint',dis,'centres',[(round(sum(p[0] for p in q)/4,4),round(sum(p[1] for p in q)/4,4)) for q in Q])
