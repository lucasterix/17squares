"""sb1-chart FLOAT NLP: min L over a Burns chart ball (17 unit squares, separating-line formulation, SLSQP).
Variables: poses X (17x3: x, y, theta rad), L, beta (collective block rotation), per near pair a separating line (psi, c).
Chart constraints: linear rows  lo <= a . (pose - pose_B) + b*beta <= hi  (per core square, per coordinate)."""
import math, numpy as np
from scipy.optimize import minimize
N=17; C4=np.array([[0.5,0.5],[-0.5,0.5],[-0.5,-0.5],[0.5,-0.5]])
IL=3*N; IB=3*N+1; NB=3*N+2
def verts(X):
    c=np.cos(X[:,2]); s=np.sin(X[:,2])
    vx=X[:,0,None]+c[:,None]*C4[None,:,0]-s[:,None]*C4[None,:,1]
    vy=X[:,1,None]+s[:,None]*C4[None,:,0]+c[:,None]*C4[None,:,1]
    dvx=-s[:,None]*C4[None,:,0]-c[:,None]*C4[None,:,1]
    dvy= c[:,None]*C4[None,:,0]-s[:,None]*C4[None,:,1]
    return vx,vy,dvx,dvy
def sat_gap(X,i,j):
    """max over the 4 face normals of min separation (>=0 means disjoint interiors)"""
    vx,vy,_,_=verts(X[[i,j]]); best=-1e9
    for a in (X[i,2],X[i,2]+math.pi/2,X[j,2],X[j,2]+math.pi/2):
        n=(math.cos(a),math.sin(a))
        pi=vx[0]*n[0]+vy[0]*n[1]; pj=vx[1]*n[0]+vy[1]*n[1]
        best=max(best,pj.min()-pi.max(),pi.min()-pj.max())
    return best
def check(X,L,tol=1e-9):
    vx,vy,_,_=verts(X)
    cont=min(vx.min(),vy.min(),L-vx.max(),L-vy.max())
    worst=1e9
    for i in range(N):
        for j in range(i+1,N):
            if np.hypot(*(X[i,:2]-X[j,:2]))<1.5: worst=min(worst,sat_gap(X,i,j))
    return cont>=-tol and worst>=-tol, cont, worst
class Chart:
    """rows: list of (sq, coef(3,) on (dx,dy,dth), cbeta, lo, hi); ref: 17x3 reference poses"""
    def __init__(self,ref,rows,beta=(0.0,0.0)):
        self.ref=np.array(ref); self.rows=rows; self.beta=beta
    def inside(self,X,beta=None,tol=1e-9):
        """max normalised violation for fixed labelling (g=id, pi=id); beta optimised on a grid if None"""
        def viol(b):
            v=0.0
            for (sq,a,cb,lo,hi) in self.rows:
                d=X[sq]-self.ref[sq]; d=np.array([d[0],d[1],(d[2]+math.pi/4)%(math.pi/2)-math.pi/4])
                t=a@d+cb*b; v=max(v,lo-t,t-hi)
            return v
        if beta is not None: return viol(beta)
        bs=np.linspace(self.beta[0],self.beta[1],41) if self.beta[1]>self.beta[0] else [self.beta[0]]
        return min(viol(b) for b in bs)
def solve(X0,L0,chart,beta0=0.0,rounds=5,maxiter=300,pair_r=1.75,wall_r=1.3,free_bounds=True,verbose=False):
    X=np.array(X0,float).copy(); L=float(L0); beta=float(beta0); ref=chart.ref
    # unwrap core angles near reference
    for (sq,a,cb,lo,hi) in chart.rows:
        X[sq,2]=ref[sq,2]+((X[sq,2]-ref[sq,2]+math.pi/4)%(math.pi/2)-math.pi/4)
    res_hist=[]
    for rnd in range(rounds):
        pairs=[(i,j) for i in range(N) for j in range(i+1,N) if np.hypot(*(X[i,:2]-X[j,:2]))<pair_r]
        walls=[]
        for i in range(N):
            for w in range(4):
                d=[X[i,0],X[i,1],L-X[i,0],L-X[i,1]][w]
                if d<wall_r: walls.append((i,w))
        # init separating lines: best face normal
        lines=[]
        for (i,j) in pairs:
            best=None
            vx,vy,_,_=verts(X[[i,j]])
            for a in (X[i,2],X[i,2]+math.pi/2,X[i,2]+math.pi,X[i,2]+1.5*math.pi,X[j,2],X[j,2]+math.pi/2,X[j,2]+math.pi,X[j,2]+1.5*math.pi):
                n=(math.cos(a),math.sin(a)); pi=vx[0]*n[0]+vy[0]*n[1]; pj=vx[1]*n[0]+vy[1]*n[1]
                gap=pj.min()-pi.max()
                if best is None or gap>best[0]: best=(gap,a,0.5*(pj.min()+pi.max()))
            lines.append((best[1],best[2]))
        npr=len(pairs); nv=NB+2*npr
        v0=np.concatenate([X.ravel(),[L,beta],np.array(lines).ravel() if npr else []])
        pi_=np.array([p[0] for p in pairs],int); pj_=np.array([p[1] for p in pairs],int)
        wi=np.array([w[0] for w in walls],int); ww=np.array([w[1] for w in walls],int)
        crow=chart.rows
        def unpack(v):
            return v[:3*N].reshape(N,3), v[IL], v[IB], v[NB:].reshape(npr,2) if npr else np.zeros((0,2))
        def cons(v):
            Xv,Lv,bv,ln=unpack(v); vx,vy,_,_=verts(Xv); out=[]
            # walls
            if len(wi):
                g=np.where(ww[:,None]==0,vx[wi],np.where(ww[:,None]==1,vy[wi],np.where(ww[:,None]==2,Lv-vx[wi],Lv-vy[wi])))
                out.append(g.ravel())
            if npr:
                n0=np.cos(ln[:,0]); n1=np.sin(ln[:,0]); cc=ln[:,1]
                gi=cc[:,None]-(n0[:,None]*vx[pi_]+n1[:,None]*vy[pi_])
                gj=(n0[:,None]*vx[pj_]+n1[:,None]*vy[pj_])-cc[:,None]
                out.append(gi.ravel()); out.append(gj.ravel())
            cr=[]
            for (sq,a,cb,lo,hi) in crow:
                d=Xv[sq]-ref[sq]; t=a@d+cb*bv; cr+= [t-lo,hi-t]
            out.append(np.array(cr))
            return np.concatenate(out)
        def jac(v):
            Xv,Lv,bv,ln=unpack(v); vx,vy,dvx,dvy=verts(Xv); rows=[]
            if len(wi):
                J=np.zeros((len(wi),4,nv))
                for k in range(4):
                    for r,(i,w) in enumerate(zip(wi,ww)):
                        if w==0: J[r,k,3*i]=1; J[r,k,3*i+2]=dvx[i,k]
                        elif w==1: J[r,k,3*i+1]=1; J[r,k,3*i+2]=dvy[i,k]
                        elif w==2: J[r,k,3*i]=-1; J[r,k,3*i+2]=-dvx[i,k]; J[r,k,IL]=1
                        else: J[r,k,3*i+1]=-1; J[r,k,3*i+2]=-dvy[i,k]; J[r,k,IL]=1
                rows.append(J.reshape(-1,nv))
            if npr:
                n0=np.cos(ln[:,0]); n1=np.sin(ln[:,0]); m0=-n1; m1=n0
                Ji=np.zeros((npr,4,nv)); Jj=np.zeros((npr,4,nv)); ar=np.arange(npr)
                for k in range(4):
                    # gi = c - n.v_i
                    Ji[ar,k,3*pi_]=-n0; Ji[ar,k,3*pi_+1]=-n1; Ji[ar,k,3*pi_+2]=-(n0*dvx[pi_,k]+n1*dvy[pi_,k])
                    Ji[ar,k,NB+2*ar]=-(m0*vx[pi_,k]+m1*vy[pi_,k]); Ji[ar,k,NB+2*ar+1]=1
                    Jj[ar,k,3*pj_]=n0; Jj[ar,k,3*pj_+1]=n1; Jj[ar,k,3*pj_+2]=(n0*dvx[pj_,k]+n1*dvy[pj_,k])
                    Jj[ar,k,NB+2*ar]=(m0*vx[pj_,k]+m1*vy[pj_,k]); Jj[ar,k,NB+2*ar+1]=-1
                rows.append(Ji.reshape(-1,nv)); rows.append(Jj.reshape(-1,nv))
            cr=np.zeros((2*len(crow),nv))
            for r,(sq,a,cb,lo,hi) in enumerate(crow):
                cr[2*r,3*sq:3*sq+3]=a; cr[2*r,IB]=cb; cr[2*r+1]=-cr[2*r]
            rows.append(cr)
            return np.vstack(rows)
        bnds=[(None,None)]*nv
        for i in range(N):
            bnds[3*i]=(0.3,5.0); bnds[3*i+1]=(0.3,5.0); bnds[3*i+2]=(X[i,2]-1.0,X[i,2]+1.0)
        bnds[IL]=(4.3,5.2); bnds[IB]=chart.beta
        obj=lambda v: v[IL]; objg=lambda v: np.eye(1,nv,IL).ravel()
        r=minimize(obj,v0,jac=objg,method='SLSQP',bounds=bnds,constraints=[dict(type='ineq',fun=cons,jac=jac)],
                   options=dict(maxiter=maxiter,ftol=1e-13))
        Xn,Ln,bn,_=unpack(r.x)
        res_hist.append((rnd,r.status,float(Ln),float(cons(r.x).min())))
        if verbose: print(res_hist[-1])
        conv=abs(Ln-L)<1e-10 and rnd>0
        X,L,beta=Xn.copy(),float(Ln),float(bn)
        if conv: break
    ok,cont,worst=check(X,L)
    return dict(X=X,L=L,beta=beta,ok=ok,cont=cont,worst=worst,hist=res_hist,chart_viol=chart.inside(X,beta))
