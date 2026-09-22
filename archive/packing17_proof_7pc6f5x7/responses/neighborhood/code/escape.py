"""Decisive escape hunt near the 17-square candidate.
   Full admissibility predicate (OR over the 8 separating axes per pair),
   analytic jacobians, SLSQP descent on L from perturbed starts."""
import numpy as np, json, sys, time
np.seterr(all='ignore')
from scipy.optimize import minimize
N=17; NV=3*N+1; iL=3*N
EK=np.array([(1,1),(-1,1),(-1,-1),(1,-1)],dtype=float)

def unpack(z):
    a=z[:3*N].reshape(N,3); return a[:,0],a[:,1],a[:,2],z[iL]

def verts(z):
    x,y,t,L=unpack(z); c,s=np.cos(t),np.sin(t)
    u=np.stack([c,s],1); v=np.stack([-s,c],1)
    # V[i,k,:]
    V=np.empty((N,4,2))
    for k,(e1,e2) in enumerate(EK):
        V[:,k,0]=x+0.5*(e1*u[:,0]+e2*v[:,0]); V[:,k,1]=y+0.5*(e1*u[:,1]+e2*v[:,1])
    return V,u,v

PAIRS=[(i,j) for i in range(N) for j in range(i+1,N)]

def cons_vals_and_jac(z, need_jac=True):
    V,u,v=verts(z); x,y,t,L=unpack(z)
    nW=N*16; nP=len(PAIRS)
    g=np.empty(nW+nP); Jg=np.zeros((nW+nP,NV)) if need_jac else None
    # rel offsets r[i,k]
    r=np.empty((N,4,2))
    for k,(e1,e2) in enumerate(EK):
        r[:,k,0]=0.5*(e1*u[:,0]+e2*v[:,0]); r[:,k,1]=0.5*(e1*u[:,1]+e2*v[:,1])
    Jr=np.stack([-r[:,:,1], r[:,:,0]],axis=2)     # d r / d theta  (rotate by +90)
    idx=0
    for i in range(N):
        for k in range(4):
            for w in range(4):
                if w==0: val=V[i,k,0]
                elif w==1: val=V[i,k,1]
                elif w==2: val=L-V[i,k,0]
                else: val=L-V[i,k,1]
                g[idx]=val
                if need_jac:
                    if w==0: Jg[idx,3*i]=1.0;  Jg[idx,3*i+2]=Jr[i,k,0]
                    elif w==1: Jg[idx,3*i+1]=1.0; Jg[idx,3*i+2]=Jr[i,k,1]
                    elif w==2: Jg[idx,3*i]=-1.0; Jg[idx,3*i+2]=-Jr[i,k,0]; Jg[idx,iL]=1.0
                    else: Jg[idx,3*i+1]=-1.0; Jg[idx,3*i+2]=-Jr[i,k,1]; Jg[idx,iL]=1.0
                idx+=1
    # pairs : max over 8 branches of min over 4 vertices
    NRM=np.empty((N,4,2))
    NRM[:,0]=u; NRM[:,1]=v; NRM[:,2]=-u; NRM[:,3]=-v
    for p,(i,j) in enumerate(PAIRS):
        best=-1e30; bo=bm=bq=bk=None
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                n=NRM[o,m]
                d=V[q,:,:]-np.array([x[o],y[o]])
                vals=d@n-0.5
                kk=int(np.argmin(vals)); mv=vals[kk]
                if mv>best: best,bo,bm,bq,bk=mv,o,m,q,kk
        g[nW+p]=best
        if need_jac:
            o,m,q,k=bo,bm,bq,bk; n=NRM[o,m]
            row=Jg[nW+p]
            row[3*q]+=n[0]; row[3*q+1]+=n[1]
            row[3*o]-=n[0]; row[3*o+1]-=n[1]
            row[3*q+2]+= n@Jr[q,k]
            Jn=np.array([-n[1],n[0]])
            dd=V[q,k]-np.array([x[o],y[o]])
            row[3*o+2]+= Jn@dd
    return (g,Jg) if need_jac else g

def margin(z): return cons_vals_and_jac(z,False).min()

def descend(z0, maxiter=400):
    f=lambda w: w[iL]; df=lambda w: np.eye(NV)[iL]
    def cf(w): return cons_vals_and_jac(w,False)
    def cj(w): return cons_vals_and_jac(w,True)[1]
    r=minimize(f,z0,jac=df,constraints=[{'type':'ineq','fun':cf,'jac':cj}],
               method='SLSQP',options={'maxiter':maxiter,'ftol':1e-16})
    return r.x, margin(r.x)

if __name__=='__main__':
    z=np.load('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/nb_z.npy')
    U=z[iL]
    print('candidate margin (vectorised independent code) = %.3e ; U = %.15f'%(margin(z),U))
    zz,mm=descend(z.copy()); print('descent from the candidate itself: L=%.15f  margin=%.2e  gain=%.3e'%(zz[iL],mm,U-zz[iL]))
    rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 5)
    # direction reported by the concurrent worker: square 9 rotating about a floor corner
    d=np.zeros(NV); d[3*9]=0.6397; d[3*9+1]=0.3437; d[3*9+2]=0.6875
    d[3*2]=0.0002; d[3*4]=0.0004; d[3*4+1]=0.0005; d[3*13]=0.0033; d[3*13+1]=0.0039
    d/=np.linalg.norm(d)
    best=U; bestz=None; t0=time.time()
    tries=0
    for s in [0.002,0.005,0.01,0.02,0.05,0.1,0.2]:
        for sgn in (1,-1):
            z0=z+sgn*s*d; z0[iL]=U
            zz,mm=descend(z0); tries+=1
            if mm>-1e-10 and zz[iL]<best: best,bestz=zz[iL],zz.copy()
            print('  along d  s=%+.3f : L=%.15f margin=%.2e gain=%.3e'%(sgn*s,zz[iL],mm,U-zz[iL]))
    for trial in range(400):
        if time.time()-t0>600: break
        eps=10**rng.uniform(-3,-1.1)
        z0=z.copy(); z0[:3*N]+=rng.normal(0,eps,3*N); z0[iL]=U
        zz,mm=descend(z0,300); tries+=1
        if mm>-1e-10 and zz[iL]<best-1e-13:
            best,bestz=zz[iL],zz.copy()
            print('  NEW BEST from random restart eps=%.4f : L=%.15f margin=%.2e gain=%.3e'%(eps,zz[iL],mm,U-zz[iL]))
    print('tries=%d  BEST admissible L found = %.15f   U = %.15f   gain = %.3e'%(tries,best,U,U-best))
    if bestz is not None: np.save('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/nb_best.npy',bestz)
