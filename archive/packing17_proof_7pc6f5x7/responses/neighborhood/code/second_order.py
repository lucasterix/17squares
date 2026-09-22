"""Second-order (Theorem 3b) analysis at the n=5 optimum, plus an adversarial
   escape search inside the neighbourhood."""
import numpy as np, sys
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from atoms import *
from analyze import build, gradmat, stress, block_cert
from scipy.optimize import linprog, minimize
from scipy.linalg import null_space

def cone_extreme_dirs(G, d, n, nsamp=4000, seed=1):
    """sample directions in S = {G.Delta>=0, Delta_L=0} by LP with random objectives."""
    rng=np.random.default_rng(seed); out=[]
    eL=np.zeros(d); eL[idx_L(n)]=1.0
    for _ in range(nsamp):
        c=rng.normal(size=d)
        res=linprog(c=-c, A_ub=-G, b_ub=np.zeros(G.shape[0]),
                    A_eq=eL.reshape(1,-1), b_eq=[0.0],
                    bounds=[(-1,1)]*d, method='highs')
        if res.success and np.linalg.norm(res.x)>1e-9: out.append(res.x/np.linalg.norm(res.x))
    return np.array(out) if out else np.zeros((0,d))

def main():
    s = 2 + 1/np.sqrt(2); n=5
    z=np.zeros(3*n+1)
    for i,(x,y,t) in enumerate([(0.5,0.5,0.0),(s-0.5,0.5,0.0),(0.5,s-0.5,0.0),(s-0.5,s-0.5,0.0),(s/2,s/2,np.pi/4)]):
        z[3*i]=x; z[3*i+1]=y; z[3*i+2]=t
    z[idx_L(n)]=s
    atoms,branch,active,vals=build(z,n); d=3*n+1
    lam,G=stress(atoms,active,z,n)
    H=sum(lam[k]*hess(atoms[active[k]],z,n) for k in range(len(active)))
    print('n=5 : sum lambda = %.6f  support %d'%(lam.sum(),(lam>1e-10).sum()))
    print('active atoms involving square 4 (the 45-deg one):')
    for k in range(len(active)):
        a=atoms[active[k]]
        if (a[0]=='pair' and 4 in (a[1],a[2])) or (a[0]=='wall' and a[1]==4):
            print('   ',a,' lambda=%.6f'%lam[k])
    # H on the pure rotation of square 4
    e=np.zeros(d); e[idx_t(4)]=1.0
    print('  e_t4^T H e_t4 = %.9f   (needs < 0 for Thm 3b)'%(e@H@e))
    # sample the cone S and evaluate the quadratic form
    S=cone_extreme_dirs(G,d,n)
    if len(S):
        q=np.einsum('ij,jk,ik->i',S,H,S)
        print('  sampled %d directions in the dL=0 cone S;  max d^T H d = %.6e , min = %.6e'%(len(S),q.max(),q.min()))
        # components: which coordinates are active in S
        nz=np.abs(S).max(axis=0)
        print('  coordinates moved by S (idx:mag):',{i:round(float(nz[i]),4) for i in range(d) if nz[i]>1e-7})
        k=int(np.argmax(q)); print('  worst direction rotation comps:',{j:round(float(S[k,idx_t(j)]),4) for j in range(n)})
    # ---------------- adversarial escape search in a small ball -------------
    print('\nADVERSARIAL escape search around n=5 optimum (float, heuristic):')
    rng=np.random.default_rng(7)
    best=np.inf
    for trial in range(300):
        eps=0.05
        z0=z.copy(); z0[:3*n]+= rng.uniform(-eps,eps,3*n); z0[idx_L(n)]=s-1e-4
        def obj(w): return w[idx_L(n)]
        def con(w): return admissible_margin(w,n)
        cons=[{'type':'ineq','fun':con},
              {'type':'ineq','fun':lambda w: eps-np.max(np.abs(w[:3*n]-z[:3*n]))}]
        r=minimize(obj,z0,constraints=cons,method='SLSQP',options={'maxiter':250,'ftol':1e-12})
        if r.success and admissible_margin(r.x,n)>-1e-10:
            best=min(best,r.x[idx_L(n)])
    print('  best admissible L found within the 0.05-ball : %.12f   (base %.12f)  gain %.3e'%(best,s,s-best))

if __name__=='__main__': main()
