"""ADVERSARIAL test of Theorem 3a: generate random jammed packings, check the
   hypotheses (H1),(H2),(H3), compute the theorem's epsilon, then try hard to
   find an admissible configuration inside that epsilon-ball with smaller L.
   Any success REFUTES Theorem 3a (or exposes a bug)."""
import numpy as np, sys, json, time
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from atoms import *
from analyze import build, gradmat, stress, block_cert
from scipy.optimize import minimize, linprog

def lip_const(z,n):
    D=0.0
    for i in range(n):
        for j in range(n):
            D=max(D, np.hypot(z[3*i]-z[3*j], z[3*i+1]-z[3*j+1]))
    return 2*np.sqrt(2) + D + np.sqrt(2)

def eps_of(M, Lip):
    """largest eps with M*((3.311 + Lip*eps/2)*eps) < 1  ->  solve quadratic."""
    if M<=0: return 0.0
    a=M*Lip/2; b=3.311*M; c=-1.0
    e=(-b+np.sqrt(b*b-4*a*c))/(2*a)
    return 0.999*e

def compress(n, L0, rng, iters=1):
    z=np.zeros(3*n+1)
    for i in range(n):
        z[3*i]=rng.uniform(0.75,L0-0.75); z[3*i+1]=rng.uniform(0.75,L0-0.75); z[3*i+2]=rng.uniform(0,np.pi/2)
    z[idx_L(n)]=L0
    cons=[{'type':'ineq','fun':lambda w: admissible_margin(w,n)}]
    r=minimize(lambda w: w[idx_L(n)], z, constraints=cons, method='SLSQP',
               options={'maxiter':400,'ftol':1e-14})
    return r.x if admissible_margin(r.x,n)>-1e-11 else None

def analyse_and_attack(z,n,rng,ntry=60,verbose=False):
    tol=1e-7
    atoms,branch,active,vals=build(z,n,tol=tol)
    if not active: return None
    d=3*n+1
    lam,G=stress(atoms,active,z,n)
    if lam is None: return ('no-stress',)
    Jhat=sorted({a[1] for a in (atoms[k] for k in active)} |
                {a[2] for a in (atoms[k] for k in active) if a[0]=='pair'})
    M=0.0; ok=True
    for j in Jhat:
        for sg in (1,-1):
            mu=block_cert(G,d,n,idx_t(j),sg)
            if mu is None: ok=False; break
            M=max(M,mu[:-1].sum())
        if not ok: break
    if not ok: return ('H2-fails',)
    # (H3): margin of the non-candidate branches on pairs that appear in A_0
    pairs_used={(a[1],a[2]) for a in (atoms[k] for k in active) if a[0]=='pair'}
    m=np.inf
    for (i,j) in pairs_used:
        br0=branch[(i,j)][0]
        for br in pair_branches(i,j):
            if br==br0: continue
            v=min(val(a,z,n) for a in pair_atoms_for_branch(i,j,br))
            m=min(m,-v)      # need v <= -m  i.e.  -v >= m
    if not np.isfinite(m): m=1.0
    Lip=lip_const(z,n)
    eps=min(eps_of(M,Lip), (m/(2*Lip)) if m>0 else 0.0, np.pi/8)
    if eps<=0: return ('H3-fails', m)
    L0=z[idx_L(n)]
    best=L0
    for _ in range(ntry):
        z0=z.copy(); z0[:3*n]+=rng.uniform(-eps,eps,3*n)
        z0[idx_L(n)]=L0
        cons=[{'type':'ineq','fun':lambda w: admissible_margin(w,n)},
              {'type':'ineq','fun':lambda w: eps-np.max(np.abs(w[:3*n]-z[:3*n]))}]
        r=minimize(lambda w: w[idx_L(n)], z0, constraints=cons, method='SLSQP',
                   options={'maxiter':200,'ftol':1e-14})
        w=r.x
        if admissible_margin(w,n)>-1e-11 and np.max(np.abs(w[:3*n]-z[:3*n]))<=eps+1e-9:
            best=min(best,w[idx_L(n)])
    return ('ok', dict(M=float(M),eps=float(eps),m=float(m),L0=float(L0),
                       best=float(best), gain=float(L0-best), nactive=len(active), Jhat=Jhat))

if __name__=='__main__':
    rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 11)
    t0=time.time(); stats={'ok':0,'no-stress':0,'H2-fails':0,'H3-fails':0,'none':0}
    worst=0.0; worstrec=None
    for trial in range(400):
        if time.time()-t0>700: break
        n=int(rng.integers(2,7)); L0=float(np.ceil(np.sqrt(n))+rng.uniform(0.0,0.6))
        z=compress(n,L0,rng)
        if z is None: stats['none']+=1; continue
        out=analyse_and_attack(z,n,rng)
        if out is None: stats['none']+=1; continue
        stats[out[0]]=stats.get(out[0],0)+1
        if out[0]=='ok':
            g=out[1]['gain']
            if g>worst: worst=g; worstrec=(n,out[1])
    print('trials summary:',stats)
    print('WORST violation of Theorem 3a found (L0 - best admissible inside eps-ball): %.3e'%worst)
    print('record:',worstrec)
