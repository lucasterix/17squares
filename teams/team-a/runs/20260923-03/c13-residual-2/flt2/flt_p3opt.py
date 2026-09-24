# HEURISTIC (floats): minimise the P3 violation on a fine phase grid over pinned offsets.
# python3 flt_p3opt.py t1,t2,t3,t4 NGRID RESTARTS SEED
import math, sys, random, itertools
V=11689/2500; s=3937/4000; d=V-4*s; h=s-d
CORNERS=[(d,d),(d,s),(s,d),(s,s)]
def N(zx,zy,cx,cy,n1,n2):
    ex=(cx-zx-s/2)%s; ey=(cy-zy-s/2)%s
    if ex>s/2: ex-=s
    if ey>s/2: ey-=s
    n=0
    for px in (-s/2,s/2):
        for py in (-s/2,s/2):
            x=px-ex; y=py-ey
            if abs(x*n1[0]+y*n1[1])<0.5 and abs(x*n2[0]+y*n2[1])<0.5: n+=1
    return n
def viol(cfg,tl,grid):
    tot=0
    Ts=[]
    for j,(ci,sg,u,v) in enumerate(cfg):
        t=tl[j]; n1=(math.cos(t),sg*math.sin(t)); n2=(-sg*math.sin(t),math.cos(t))
        cx=CORNERS[ci][0]+s/2+u*n1[0]+v*n2[0]; cy=CORNERS[ci][1]+s/2+u*n1[1]+v*n2[1]
        Ts.append((cx,cy,n1,n2))
    for (a,b) in grid:
        m=sum(N(a,b,*T) for T in Ts)
        if m>3: tot+=m-3
    return tot
if __name__=='__main__':
    tl=[math.radians(float(v)) for v in sys.argv[1].split(',')]; ng=int(sys.argv[2]); R=int(sys.argv[3]); random.seed(int(sys.argv[4]))
    grid=[(d+h*(i+0.5)/ng,d+h*(j+0.5)/ng) for i in range(ng) for j in range(ng)]
    rs=[(s*(math.cos(t)+math.sin(t))-1)/2 for t in tl]
    best=None
    for perm in itertools.permutations([1,2,3]):
        cis=[0]+list(perm)
        for sgs in itertools.product((1,-1),repeat=3):
            sg=[1]+list(sgs)
            for rep in range(R):
                cfg=[(cis[j],sg[j],random.uniform(-rs[j],rs[j]),random.uniform(-rs[j],rs[j])) for j in range(4)]
                f=viol(cfg,tl,grid); step=max(rs)/2
                while step>1e-4 and f>0:
                    imp=False
                    for j in range(4):
                        for dv in ((step,0),(-step,0),(0,step),(0,-step)):
                            c2=list(cfg); ci,sgg,u,v=c2[j]
                            u2=min(max(u+dv[0],-rs[j]),rs[j]); v2=min(max(v+dv[1],-rs[j]),rs[j])
                            c2[j]=(ci,sgg,u2,v2); f2=viol(c2,tl,grid)
                            if f2<f: cfg,f,imp=c2,f2,True
                    if not imp: step/=2
                if best is None or f<best[0]:
                    best=(f,cfg); print('best',f,[(c[0],c[1],round(c[2],4),round(c[3],4)) for c in cfg],flush=True)
                if best[0]==0: break
            if best[0]==0: break
        if best[0]==0 and len(set(tl))==1: break
    print('FINAL',best[0])
