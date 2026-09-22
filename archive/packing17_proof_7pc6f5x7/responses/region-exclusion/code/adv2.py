"""Adversarial search v2 (SLSQP, separating-direction formulation).
Minimise r = max_i dist(p,Q_i) over m unit squares in [0,L]^2 with pairwise disjoint interiors.
Disjointness is encoded EXACTLY: for each pair a separating direction phi with
  <c_j-c_i, n(phi)> >= (W(phi-t_i)+W(phi-t_j))/2,  W(a)=|cos a|+|sin a|.
COMPUTED_HEURISTIC. Purpose: hunt for counterexamples to T1/T2/T3 and locate true thresholds."""
import numpy as np, itertools, sys
from scipy.optimize import minimize, NonlinearConstraint

W = lambda a: np.abs(np.cos(a))+np.abs(np.sin(a))

def build(m, mode, L):
    pairs = list(itertools.combinations(range(m),2))
    npar_p = {'corner':0,'edge':1,'free':2}[mode]
    nz = npar_p + 3*m + len(pairs)
    def unpack(z):
        p = np.array([0.,0.]) if mode=='corner' else (np.array([z[0],0.]) if mode=='edge' else z[0:2])
        c = z[npar_p:npar_p+2*m].reshape(m,2); t = z[npar_p+2*m:npar_p+3*m]
        phi = z[npar_p+3*m:]
        return p,c,t,phi
    def rfun(z):
        p,c,t,phi = unpack(z)
        d = p[None,:]-c
        lx = d[:,0]*np.cos(t)+d[:,1]*np.sin(t); ly=-d[:,0]*np.sin(t)+d[:,1]*np.cos(t)
        ex = np.maximum(np.abs(lx)-.5,0); ey=np.maximum(np.abs(ly)-.5,0)
        return np.hypot(ex,ey)
    def cons(z):
        p,c,t,phi = unpack(z)
        out=[]
        w=W(t)/2
        out.append((c[:,0]-w).ravel()); out.append((c[:,1]-w).ravel())
        out.append((L-w-c[:,0]).ravel()); out.append((L-w-c[:,1]).ravel())
        sep=[]
        for k,(i,j) in enumerate(pairs):
            n=np.array([np.cos(phi[k]),np.sin(phi[k])])
            sep.append(np.dot(c[j]-c[i],n)-(W(phi[k]-t[i])+W(phi[k]-t[j]))/2)
        out.append(np.array(sep))
        return np.concatenate(out)
    return nz, unpack, rfun, cons, pairs

def search(m, mode, L=8.0, ntry=300, seed=0):
    nz,unpack,rfun,cons,pairs = build(m,mode,L)
    rng=np.random.default_rng(seed)
    best=(1e9,None)
    nl=NonlinearConstraint(cons,0,np.inf)
    for _ in range(ntry):
        z=np.zeros(nz); npar_p={'corner':0,'edge':1,'free':2}[mode]
        base=np.array([0.,0.]) if mode=='corner' else (np.array([3.0,0.]) if mode=='edge' else np.array([3.,3.]))
        if mode=='edge': z[0]=3.0
        if mode=='free': z[0:2]=[3.,3.]
        for i in range(m):
            z[npar_p+2*i:npar_p+2*i+2]=base+rng.normal(0,1.2,2)+np.array([0.8,0.8])
            if mode!='free': z[npar_p+2*i+1]=abs(z[npar_p+2*i+1])+0.7
            if mode=='corner': z[npar_p+2*i]=abs(z[npar_p+2*i])+0.7
        z[npar_p+2*m:npar_p+3*m]=rng.uniform(0,np.pi/2,m)
        z[npar_p+3*m:]=rng.uniform(0,2*np.pi,len(pairs))
        f=lambda z: rfun(z).max()
        try:
            res=minimize(f,z,constraints=[nl],method='SLSQP',options=dict(maxiter=400,ftol=1e-12))
            res=minimize(f,res.x,constraints=[nl],method='SLSQP',options=dict(maxiter=400,ftol=1e-14))
        except Exception: continue
        v=cons(res.x)
        if v.min()<-1e-9: continue
        r=rfun(res.x).max()
        if r<best[0]: best=(r,res.x)
    return best,unpack

if __name__=='__main__':
    N=int(sys.argv[1]) if len(sys.argv)>1 else 200
    tests=[('corner',2,0.5),('edge',3,1-np.sqrt(2)/2),('free',5,1/(2*np.sin(np.pi/5))-np.sqrt(2)/2),
           ('corner',3,None),('corner',4,None),('edge',4,None),('free',6,None),('free',7,None)]
    for mode,m,thr in tests:
        (r,z),unpack=search(m,mode,ntry=N,seed=777+13*m+len(mode))
        msg=f"{mode:7s} m={m}: best r = {r:.9f}"
        if thr is not None: msg+=f"   PROVED lower bound {thr:.9f}   violation={'YES!!' if r<thr-1e-7 else 'no'}"
        print(msg,flush=True)
        if z is not None:
            p,c,t,phi=unpack(z)
            print("    p=",np.round(p,5),"c=",np.round(c,5).tolist(),"t=",np.round(t,5).tolist(),flush=True)
