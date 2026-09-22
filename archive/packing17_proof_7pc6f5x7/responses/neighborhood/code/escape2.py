"""Smooth branch-fixed escape search: for a fixed branch assignment all atoms
   are real-analytic, so SLSQP is well conditioned.  Minimise L from perturbed
   starts; re-select branches between rounds so the search explores the union."""
import numpy as np, sys, time, json
from scipy.optimize import minimize
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
N=17; NV=3*N+1; iL=3*N
EK=np.array([(1,1),(-1,1),(-1,-1),(1,-1)],dtype=float)
PAIRS=[(i,j) for i in range(N) for j in range(i+1,N)]
def geom(z):
    x,y,t=z[0:3*N:3],z[1:3*N:3],z[2:3*N:3]; L=z[iL]
    c,s=np.cos(t),np.sin(t); u=np.stack([c,s],1); v=np.stack([-s,c],1)
    r=np.empty((N,4,2))
    for k,(e1,e2) in enumerate(EK): r[:,k]=0.5*(e1*u+e2*v)
    V=r+np.stack([x,y],1)[:,None,:]
    NR=np.stack([u,v,-u,-v],1)
    return x,y,t,L,r,V,NR
def best_branch(z):
    x,y,t,L,r,V,NR=geom(z); br={}
    for (i,j) in PAIRS:
        best=-1e30; ba=None
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                n=NR[o,m]; val=((V[q]-np.array([x[o],y[o]]))@n-0.5).min()
                if val>best: best,ba=val,(o,m,q)
        br[(i,j)]=ba
    return br
def cons(z,br):
    x,y,t,L,r,V,NR=geom(z)
    out=[V[:,:,0].ravel(),V[:,:,1].ravel(),(L-V[:,:,0]).ravel(),(L-V[:,:,1]).ravel()]
    pv=[]
    for (i,j) in PAIRS:
        o,m,q=br[(i,j)]; n=NR[o,m]
        pv.append((V[q]-np.array([x[o],y[o]]))@n-0.5)
    out.append(np.concatenate(pv)); return np.concatenate(out)
def run(z0,br,it=300):
    r=minimize(lambda w:w[iL],z0,jac=lambda w:np.eye(NV)[iL],
               constraints=[{'type':'ineq','fun':lambda w:cons(w,br)}],
               method='SLSQP',options={'maxiter':it,'ftol':1e-16})
    return r.x
if __name__=='__main__':
    z=np.load('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/nb_z.npy')
    U=z[iL]; rng=np.random.default_rng(13)
    def truemargin(w):
        br=best_branch(w); return cons(w,br).min()
    print('candidate true margin %.3e ; U=%.15f'%(truemargin(z),U))
    zz=run(z.copy(),best_branch(z)); print('from candidate: L=%.15f margin=%.2e'%(zz[iL],truemargin(zz)))
    best=U; t0=time.time(); n=0
    while time.time()-t0<420:
        eps=10**rng.uniform(-3.5,-1.0)
        z0=z.copy(); z0[:3*N]+=rng.normal(0,eps,3*N)
        br=best_branch(z0); w=run(z0,br,250)
        for _ in range(2):
            br=best_branch(w); w=run(w,br,250)
        n+=1; mg=truemargin(w)
        if mg>-1e-10 and w[iL]<best-1e-13:
            best=w[iL]; print('  NEW BEST eps=%.5f L=%.15f margin=%.2e gain=%.3e'%(eps,best,mg,U-best))
    print('rounds=%d  best admissible L = %.15f  U = %.15f  gain = %.3e'%(n,best,U,U-best))
