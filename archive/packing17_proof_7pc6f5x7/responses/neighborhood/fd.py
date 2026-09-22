# ADVERSARIAL TEST: finite-difference check of every gradient and Hessian formula
from mpmath import mp, mpf
mp.dps=40
import random
random.seed(7)
def sq(x,y,th): return (x,y,th)
def vert(S,k):
    x,y,th=S; c,s=mp.cos(th),mp.sin(th)
    E=[(1,1),(-1,1),(-1,-1),(1,-1)][k]; e1,e2=E
    return (x+(e1*c-e2*s)/2, y+(e1*s+e2*c)/2)
def rel(S,k):
    x,y,th=S; c,s=mp.cos(th),mp.sin(th)
    e1,e2=[(1,1),(-1,1),(-1,-1),(1,-1)][k]
    return ((e1*c-e2*s)/2,(e1*s+e2*c)/2)
def pg(So,m,Sq,k):
    th=So[2]; c,s=mp.cos(th),mp.sin(th)
    n=[(c,s),(-s,c),(-c,-s),(s,-c)][m]
    P=vert(Sq,k)
    return n[0]*(P[0]-So[0])+n[1]*(P[1]-So[1])-mpf(1)/2
def wg(Sq,w,k):
    P=vert(Sq,k); Lc=mpf('4.5')
    return {'x>=0':P[0],'y>=0':P[1],'x<=L':Lc-P[0],'y<=L':Lc-P[1]}[w]
h=mpf(10)**-12
def num_grad(f,vars0):
    out=[]
    for i in range(len(vars0)):
        vp=list(vars0); vm=list(vars0); vp[i]+=h; vm[i]-=h
        out.append((f(vp)-f(vm))/(2*h))
    return out
def num_hess(f,vars0):
    n=len(vars0); H=[[mpf(0)]*n for _ in range(n)]
    hh=mpf(10)**-8
    for i in range(n):
        for j in range(n):
            vpp=list(vars0);vpm=list(vars0);vmp=list(vars0);vmm=list(vars0)
            vpp[i]+=hh;vpp[j]+=hh; vpm[i]+=hh;vpm[j]-=hh
            vmp[i]-=hh;vmp[j]+=hh; vmm[i]-=hh;vmm[j]-=hh
            H[i][j]=(f(vpp)-f(vpm)-f(vmp)+f(vmm))/(4*hh*hh)
    return H
maxerrG=mpf(0); maxerrH=mpf(0)
for trial in range(12):
    xo,yo,to = [mpf(random.uniform(-2,2)) for _ in range(3)]
    xq,yq,tq = [mpf(random.uniform(-2,2)) for _ in range(3)]
    m=random.randrange(4); k=random.randrange(4)
    v0=[xo,yo,to,xq,yq,tq]
    f=lambda v: pg((v[0],v[1],v[2]),m,(v[3],v[4],v[5]),k)
    # analytic
    So=(xo,yo,to); Sq=(xq,yq,tq); c,s=mp.cos(to),mp.sin(to)
    n=[(c,s),(-s,c),(-c,-s),(s,-c)][m]; Jn=(-n[1],n[0])
    P=vert(Sq,k); r=rel(Sq,k); Jr=(-r[1],r[0])
    G=[-n[0],-n[1], Jn[0]*(P[0]-xo)+Jn[1]*(P[1]-yo), n[0],n[1], n[0]*Jr[0]+n[1]*Jr[1]]
    ng=num_grad(f,v0)
    maxerrG=max(maxerrG, max(abs(a-b) for a,b in zip(G,ng)))
    cc=n[0]*r[0]+n[1]*r[1]; gv=f(v0)
    Ha=[[mpf(0)]*6 for _ in range(6)]
    Ha[2][2]=-(gv+mpf(1)/2); Ha[5][5]=-cc; Ha[2][5]=cc; Ha[5][2]=cc
    Ha[2][3]=Jn[0];Ha[3][2]=Jn[0];Ha[2][4]=Jn[1];Ha[4][2]=Jn[1]
    Ha[2][0]=-Jn[0];Ha[0][2]=-Jn[0];Ha[2][1]=-Jn[1];Ha[1][2]=-Jn[1]
    nh=num_hess(f,v0)
    maxerrH=max(maxerrH, max(abs(Ha[i][j]-nh[i][j]) for i in range(6) for j in range(6)))
print("pair-constraint max grad error:",mp.nstr(maxerrG,5))
print("pair-constraint max hess error:",mp.nstr(maxerrH,5))
mG=mpf(0);mH=mpf(0)
for trial in range(12):
    x,y,t=[mpf(random.uniform(-2,2)) for _ in range(3)]
    w=random.choice(list(['x>=0','y>=0','x<=L','y<=L'])); k=random.randrange(4)
    f=lambda v: wg((v[0],v[1],v[2]),w,k)
    r=rel((x,y,t),k)
    if w=='x>=0': G=[mpf(1),mpf(0),-r[1]]; nn=(1,0)
    elif w=='y>=0': G=[mpf(0),mpf(1),r[0]]; nn=(0,1)
    elif w=='x<=L': G=[mpf(-1),mpf(0),r[1]]; nn=(-1,0)
    else: G=[mpf(0),mpf(-1),-r[0]]; nn=(0,-1)
    ng=num_grad(f,[x,y,t]); mG=max(mG,max(abs(a-b) for a,b in zip(G,ng)))
    nh=num_hess(f,[x,y,t]); val=-(nn[0]*r[0]+nn[1]*r[1])
    Ha=[[mpf(0)]*3 for _ in range(3)]; Ha[2][2]=val
    mH=max(mH,max(abs(Ha[i][j]-nh[i][j]) for i in range(3) for j in range(3)))
print("wall-constraint max grad error:",mp.nstr(mG,5))
print("wall-constraint max hess error:",mp.nstr(mH,5))
