# HEURISTIC float exploration of the general relaxation R2M (equal tilts): join 1-D feasible x-tuples and
# y-tuples with permutations/signs; prune by disjointness and per-(a,b) probe masks; final CSP (r2m_float).
import math, sys, json, itertools, time
sys.path.insert(0,'.')
from r2m_float import Eval, verts, inside, V, s, d, h, g
t=math.radians(float(sys.argv[1])); X=json.load(open(sys.argv[2])); N=int(sys.argv[3]) if len(sys.argv)>3 else 8
PH=[d+h*(i+0.5)/N for i in range(N)]
cache={}
def pmask(x,y,sg):
    key=(x,y,sg)
    if key in cache: return cache[key]
    P=verts(x,y,sg*t); res=[]
    for a in PH:
        for b in PH:
            m=0
            for k in range(4):
                for l in range(4):
                    if inside(P,a+k*s,b+l*s): m|=1<<(4*k+l)
            res.append(m)
    cache[key]=(P,res); return cache[key]
def sepf(P,Q):
    for R in (P,Q):
        for i in range(4):
            (x1,y1),(x2,y2)=R[i],R[(i+1)%4]
            nx,ny=y2-y1,x1-x2
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            if max(a)<=min(b)+1e-12 or max(b)<=min(a)+1e-12: return True
    return False
E=Eval(12)
t0=time.time(); tested=0; feas=0; ex=[]
for xs in X:
    for ys in X:
        # assign y's to x's by permutation; squares sorted by x
        def rec(i,used,chosen,masks):
            global tested,feas
            if i==4:
                tested+=1
                T=[(xs[j],ys[p],sg*t) for j,(p,sg) in enumerate(chosen)]
                if E.score(T)>0: return
                ok,sol=E.csp(T)
                if ok:
                    feas+=1
                    if len(ex)<5: ex.append(T); print('FEASIBLE',[(round(a,3),round(b,3),round(math.degrees(c),1)) for a,b,c in T],flush=True)
                return
            for p in range(4):
                if used>>p&1: continue
                for sg in (-1,1):
                    P,pm=pmask(xs[i],ys[p],sg)
                    bad=False
                    for j,(pj,sj) in enumerate(chosen):
                        if abs(xs[j]-xs[i])<1.25 and abs(ys[pj]-ys[p])<1.25:
                            Q,_=pmask(xs[j],ys[pj],sj)
                            if not sepf(P,Q): bad=True; break
                    if bad: continue
                    nm=[a|b for a,b in zip(masks,pm)]
                    if any(bin(v).count('1')>3 for v in nm): continue
                    rec(i+1,used|1<<p,chosen+[(p,sg)],nm)
        rec(0,0,[],[0]*(N*N))
print('tested',tested,'feasible',feas,'%.1fs'%(time.time()-t0))
