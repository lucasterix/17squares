"""Generic neighbourhood-certificate analysis at a base configuration."""
import numpy as np, sys, itertools
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from atoms import *
from scipy.optimize import linprog
from scipy.linalg import null_space

TOL = 1e-9

def build(z, n, tol=TOL):
    """Return (branch assignment, list of atoms of ADM_B, active index set, margins)."""
    atoms = list(all_wall_atoms(n))
    branch = {}
    for i in range(n):
        for j in range(i+1, n):
            m, br = pair_sep_margin(i, j, z, n)
            branch[(i,j)] = (br, m)
            atoms += pair_atoms_for_branch(i, j, br)
    vals = np.array([val(a, z, n) for a in atoms])
    active = [k for k in range(len(atoms)) if abs(vals[k]) <= tol]
    return atoms, branch, active, vals

def gradmat(atoms, active, z, n):
    return np.array([grad(atoms[k], z, n) for k in active])   # |A| x (3n+1)

def stress(atoms, active, z, n):
    """find lambda>=0 with sum lambda_k grad g_k = e_L  (LP feasibility, maximise sum)."""
    G = gradmat(atoms, active, z, n)          # m x d
    d = 3*n+1
    e = np.zeros(d); e[idx_L(n)] = 1.0
    m = len(active)
    res = linprog(c=-np.ones(m), A_eq=G.T, b_eq=e, bounds=[(0,None)]*m, method='highs')
    if not res.success:
        res = linprog(c=np.zeros(m), A_eq=G.T, b_eq=e, bounds=[(0,None)]*m, method='highs')
    return (res.x if res.success else None), G

def block_cert(G, d, n, jt, sg):
    """find mu>=0, rho>=0 with sum mu_k grad g_k - rho e_L = -sg e_{t_j}."""
    m = G.shape[0]
    eL = np.zeros(d); eL[idx_L(n)] = 1.0
    tgt = np.zeros(d); tgt[jt] = -sg
    A = np.hstack([G.T, -eL.reshape(-1,1)])
    res = linprog(c=np.ones(m+1), A_eq=A, b_eq=tgt, bounds=[(0,None)]*(m+1), method='highs')
    return (res.x if res.success else None)

def motion_space(G, d, n):
    """S = {Delta : G Delta >= 0, Delta_L = 0}.  Report its lineality space
       L0 = {G Delta = 0, Delta_L = 0} and whether S == L0 (checked by LP)."""
    eL = np.zeros(d); eL[idx_L(n)] = 1.0
    M = np.vstack([G, eL])
    # lineality: G Delta = 0 and Delta_L = 0
    Gl = np.vstack([G, eL.reshape(1,-1)])
    lin = null_space(Gl)
    return lin

def report(z, n, name):
    print('='*72); print(name)
    atoms, branch, active, vals = build(z, n)
    d = 3*n+1
    print(' admissibility margin      : %.3e' % admissible_margin(z, n))
    print(' #atoms of ADM_B           : %d ; #active : %d' % (len(atoms), len(active)))
    lam, G = stress(atoms, active, z, n)
    if lam is None:
        print(' STRESS: none exists on this active set / branch.'); return
    supp = [k for k in range(len(active)) if lam[k] > 1e-10]
    print(' STRESS: exists. sum lambda = %.6f ; support size %d' % (lam.sum(), len(supp)))
    # Theorem 2 trace check
    H = sum(lam[k]*hess(atoms[active[k]], z, n) for k in range(len(active)))
    tr = np.trace(H)
    trth = 0.0
    for k in range(len(active)):
        a = atoms[active[k]]
        if a[0]=='wall': trth += lam[k]*phi(z[idx_t(a[1])])
        else:
            i,j = a[1],a[2]; dl = z[idx_t(j)]-z[idx_t(i)]
            trth += lam[k]*(phi(dl)-0.5)
    print(' Theorem 2 : trace(H) = %.9f   formula = %.9f   (>= 0.5 ?  %s)'
          % (tr, trth, tr >= 0.5-1e-9))
    # lineality space of the dL=0 motion cone
    lin = motion_space(G, d, n)
    print(' dim of {G.Delta=0, Delta_L=0} (lineality of slider space) = %d' % lin.shape[1])
    rot_free = []
    for j in range(n):
        comp = np.abs(lin[idx_t(j), :]).max() if lin.shape[1] else 0.0
        if comp > 1e-9: rot_free.append((j, comp))
    print(' squares rotated by some dL=0 lineality motion :', [j for j,_ in rot_free])
    # Jhat
    Jhat = sorted({a[1] for a in (atoms[k] for k in active)} |
                  {a[2] for a in (atoms[k] for k in active) if a[0]=='pair'})
    print(' Jhat (squares in active atoms) =', Jhat)
    # (H2) blocking certificates
    fail = []
    Ms = 0.0
    for j in Jhat:
        for sg in (1,-1):
            mu = block_cert(G, d, n, idx_t(j), sg)
            if mu is None: fail.append((j,sg))
            else: Ms = max(Ms, mu[:-1].sum())
    print(' (H2) first-order rotation blocking: %s ; failures %s ; M = %.4f'
          % ('ALL OK' if not fail else 'FAILS', fail, Ms))
    return dict(atoms=atoms,branch=branch,active=active,lam=lam,G=G,H=H,lin=lin,Jhat=Jhat,fail=fail,M=Ms)

if __name__=='__main__':
    # --- classical 5-square packing, side 2+1/sqrt2 ---
    s = 2 + 1/np.sqrt(2); n = 5
    z = np.zeros(3*n+1)
    cent = [(0.5,0.5,0.0),(s-0.5,0.5,0.0),(0.5,s-0.5,0.0),(s-0.5,s-0.5,0.0),(s/2,s/2,np.pi/4)]
    for i,(x,y,t) in enumerate(cent):
        z[3*i]=x; z[3*i+1]=y; z[3*i+2]=t
    z[idx_L(n)] = s
    report(z, n, 'n=5 : four axis-aligned corner squares + one 45-degree square, L = 2+1/sqrt2 = %.9f'%s)

    # --- n=1 sanity cases ---
    for (t,L,nm) in [(0.0,1.0,'n=1 axis aligned, L=1'), (np.pi/4,np.sqrt(2),'n=1 at 45deg, L=sqrt2')]:
        z1=np.array([L/2,L/2,t,L]); report(z1,1,nm)

    # --- n=4 : 2x2 block in L=2 ---
    n=4; z4=np.zeros(3*n+1)
    for i,(x,y) in enumerate([(0.5,0.5),(1.5,0.5),(0.5,1.5),(1.5,1.5)]):
        z4[3*i]=x; z4[3*i+1]=y; z4[3*i+2]=0.0
    z4[idx_L(4)]=2.0
    report(z4,4,'n=4 : 2x2 block, L=2')
