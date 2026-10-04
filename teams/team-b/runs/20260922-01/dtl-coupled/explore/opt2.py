# DISCOVERY ONLY (floats): stochastic local search for R_perp witnesses.
import math, random, sys, json
LINE_MARGIN=-1e-12
from geomf import sq_vertices, octagon, normals, proj, load_e1, DIRS
def trap_params(q,u):
    P=sq_vertices(*q); ps=sorted(p[0]*u[0]+p[1]*u[1] for p in P)
    # chord at middle: compute via geometry: for a square the plateau value
    c,s=q[2],q[3]; d=(-u[1],u[0])
    a=abs(c*d[0]+s*d[1]); b=abs(-s*d[0]+c*d[1])  # |cos|,|sin| of angle between edge and line direction
    H=1.0/max(a,b)
    return ps,H
def trap_eval(tp,t):
    ps,H=tp; p0,p1,p2,p3=ps
    if t<=p0 or t>=p3: return 0.0
    if t<p1: return H*(t-p0)/(p1-p0)
    if t<=p2: return H
    return H*(p3-t)/(p3-p2)
def section(L,u,t):
    box=[(0,0),(L,0),(L,L),(0,L)]
    ps=sorted(p[0]*u[0]+p[1]*u[1] for p in box)
    # container chord: trapezoid too
    d=(-u[1],u[0]); a=abs(d[0]); b=abs(d[1]); H=L/max(a,b)
    return trap_eval((ps,H),t)
class State:
    def __init__(s,sqs,L,margin):
        s.q=[list(x) for x in sqs]; s.L=L; s.m=margin; s.lm=-1e-12; s.lmS=LINE_MARGIN; s.n=len(sqs)
        s.oct=[octagon(*x) for x in s.q]
    def pair_pen(s,i,j):
        axes=normals(s.q[i][2],s.q[i][3])+normals(s.q[j][2],s.q[j][3])
        best=1e9
        for ax in axes:
            a0,a1=proj(s.oct[i],ax); b0,b1=proj(s.oct[j],ax)
            ov=min(a1,b1)-max(a0,b0)
            if ov<best: best=ov
        v=best+s.m
        return v*v if v>0 else 0.0
    def line_pen(s):
        tot=0.0; worst=-1e9
        for u in DIRS:
            tps=[trap_params(x,u) for x in s.q]
            bps=set()
            for tp in tps: bps.update(tp[0])
            box=[(0,0),(s.L,0),(s.L,s.L),(0,s.L)]
            for p in box: bps.add(p[0]*u[0]+p[1]*u[1])
            for t0 in bps:
                for t in (t0-1e-9,t0+1e-9):
                    S=section(s.L,u,t)
                    if S<=0: continue
                    F=sum(trap_eval(tp,t) for tp in tps)
                    v=F-S+(s.lmS if S>1.5 else s.lm)
                    if v>worst: worst=v
                    if v>0: tot+=v*v
        return tot,worst
    def cont_pen(s,k):
        x,y,c,sn=s.q[k]; w=abs(c)+abs(sn); tot=0.0
        for z in (x,y):
            for v in (w/2-z+s.m, z-(s.L-w/2)+s.m):
                if v>0: tot+=v*v
        return tot
    def total(s):
        p=sum(s.pair_pen(i,j) for i in range(s.n) for j in range(i+1,s.n))
        lp,lw=s.line_pen()
        c=sum(s.cont_pen(k) for k in range(s.n))
        return p+lp+c
def search(sqs,L,margin=2e-4,steps=3000,seed=1,step0=0.02,fixed=()):
    random.seed(seed)
    st=State(sqs,L,margin)
    cur=st.total(); step=step0
    for it in range(steps):
        if cur==0: break
        k=random.randrange(st.n)
        if k in fixed: continue
        old=list(st.q[k]); oldo=st.oct[k]
        ang=random.random()*2*math.pi; r=step*random.random()
        st.q[k][0]+=r*math.cos(ang); st.q[k][1]+=r*math.sin(ang)
        st.oct[k]=octagon(*st.q[k])
        new=st.total()
        if new<=cur: cur=new
        else: st.q[k]=old; st.oct[k]=oldo
        if it%500==499: step*=0.7
    return st,cur
if __name__=='__main__':
    U,e1=load_e1()
    Lt=float(sys.argv[1]); steps=int(sys.argv[2])
    c=U/2; s=Lt/U
    start=[(c+(x-c)*s, c+(y-c)*s, cc, ss) for (x,y,cc,ss) in e1]
    st,cur=search(start,Lt,steps=steps)
    print('L',Lt,'penalty',cur,'line worst',st.line_pen()[1])
    json.dump(st.q,open('wit_%s.json'%sys.argv[1],'w'))
