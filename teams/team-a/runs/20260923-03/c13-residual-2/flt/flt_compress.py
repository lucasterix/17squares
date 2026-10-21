# HEURISTIC float discovery only (never evidence).
# Compression search: 13 axis objects (mode A: unit squares; mode F0: cores of side s with centre in
# [1/2, L-1/2]) + 4 unit squares with tilts in [tlo, thi] deg, in [0,L]^2.  Start at a large L and
# shrink while a push-apart solver keeps max penetration below tol.  Reports the smallest L reached.
import math, random, sys, json
s=3937/4000
def verts(o):
    x,y,th,side=o
    c=math.cos(th)*side/2; sn=math.sin(th)*side/2
    return [(x-c+sn, y-sn-c),(x+c+sn, y+sn-c),(x+c-sn, y+sn+c),(x-c-sn, y-sn+c)]
def sat(P,Q,thP,thQ):
    best=None
    for th in ((thP,) if thP==thQ else (thP,thQ)):
        c=math.cos(th); sn=math.sin(th)
        for (nx,ny) in ((c,sn),(-sn,c)):
            a=[nx*x+ny*y for x,y in P]; b=[nx*x+ny*y for x,y in Q]
            a0,a1=min(a),max(a); b0,b1=min(b),max(b)
            ov=min(a1,b1)-max(a0,b0)
            if ov<=0: return None
            sg=-1.0 if (a0+a1)<(b0+b1) else 1.0
            if best is None or ov<best[0]: best=(ov,nx*sg,ny*sg)
    return best
class Sys:
    def __init__(s_, mode, tlo, thi, L, rnd, nax=13):
        s_.mode=mode; s_.tlo=math.radians(tlo); s_.thi=math.radians(thi); s_.L=L; s_.rnd=rnd
        side=1.0 if mode=='A' else s
        s_.objs=[]
        for i in range(nax):
            s_.objs.append([rnd.uniform(0.5,L-0.5),rnd.uniform(0.5,L-0.5),0.0,side])
        for j in range(4):
            s_.objs.append([rnd.uniform(0.7,L-0.7),rnd.uniform(0.7,L-0.7),rnd.choice([-1,1])*rnd.uniform(s_.tlo,s_.thi),1.0])
        s_.nax=nax
    def clamp(s_):
        L=s_.L
        for i,o in enumerate(s_.objs):
            if i<s_.nax:
                o[0]=min(max(o[0],0.5),L-0.5); o[1]=min(max(o[1],0.5),L-0.5)
            else:
                a=abs(o[2]); sg=1 if o[2]>=0 else -1
                a=min(max(a,s_.tlo),s_.thi); o[2]=sg*a
                w=(math.cos(a)+math.sin(a))/2
                o[0]=min(max(o[0],w),L-w); o[1]=min(max(o[1],w),L-w)
    def relax(s_, iters, tol=1e-9):
        objs=s_.objs; n=len(objs); rnd=s_.rnd
        mx=0
        for it in range(iters):
            P=[verts(o) for o in objs]; mx=0.0
            order=[(i,j) for i in range(n) for j in range(i+1,n)]
            for (i,j) in order:
                oi,oj=objs[i],objs[j]
                if abs(oi[0]-oj[0])>1.45 or abs(oi[1]-oj[1])>1.45: continue
                r=sat(P[i],P[j],oi[2],oj[2])
                if r is None: continue
                ov,nx,ny=r; mx=max(mx,ov)
                m=ov*0.5+1e-9
                oi[0]+=nx*m; oi[1]+=ny*m; oj[0]-=nx*m; oj[1]-=ny*m
                for k in (i,j):
                    if k>=s_.nax: objs[k][2]+=rnd.gauss(0,0.2*ov)
            s_.clamp()
            if mx<tol: return mx
        return mx
def run(mode,tlo,thi,seed,L0,Lstop,nax=13):
    rnd=random.Random(seed); S=Sys(mode,tlo,thi,L0,rnd,nax)
    S.relax(400)
    bestL=None; best=None
    L=L0; dL=0.02
    while L>Lstop and dL>2e-5:
        saved=json.dumps(S.objs)
        S.L=L-dL
        for o in S.objs: o[0]*= (L-dL)/L; o[1]*=(L-dL)/L
        S.clamp()
        mx=S.relax(300)
        if mx<1e-7:
            L=L-dL; bestL=L; best=json.loads(json.dumps(S.objs))
        else:
            S.objs=json.loads(saved); S.L=L; dL*=0.5
            # shake
            for o in S.objs: o[0]+=rnd.gauss(0,0.003); o[1]+=rnd.gauss(0,0.003)
            S.clamp(); S.relax(300)
    return bestL,best
if __name__=='__main__':
    mode=sys.argv[1]; tlo=float(sys.argv[2]); thi=float(sys.argv[3]); seeds=[int(x) for x in sys.argv[4].split(',') if x]
    nax=int(sys.argv[5]) if len(sys.argv)>5 else 13
    out=sys.argv[6] if len(sys.argv)>6 else None
    res=[]
    for sd in seeds:
        L,b=run(mode,tlo,thi,sd,5.6,4.0,nax)
        print('seed %d minL %.5f tilts %s'%(sd,L if L else -1,[round(math.degrees(abs(o[2])),2) for o in b[nax:]] if b else None),flush=True)
        res.append({'seed':sd,'L':L,'objs':b})
    if out: json.dump(res,open(out,'w'))
