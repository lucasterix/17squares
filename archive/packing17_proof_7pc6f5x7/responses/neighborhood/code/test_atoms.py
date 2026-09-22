"""ADVERSARIAL tests of atoms.py: derivatives vs finite differences AND vs sympy,
   and the separation predicate vs an independent polygon-clipping overlap test."""
import numpy as np, itertools, sys
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from atoms import *
import sympy as sp

rng = np.random.default_rng(20260920)

# ---------- 1. gradient / Hessian vs central finite differences -------------
def fd_check(n=4, trials=400):
    worst_g = worst_H = 0.0
    atoms = all_wall_atoms(n) + [a for i in range(n) for j in range(i+1,n)
                                 for br in pair_branches(i,j)
                                 for a in pair_atoms_for_branch(i,j,br)]
    for _ in range(trials):
        z = np.concatenate([rng.uniform(-3,3,3*n), [rng.uniform(1,6)]])
        for i in range(n): z[idx_t(i)] = rng.uniform(-4,4)
        a = atoms[rng.integers(len(atoms))]
        g = grad(a,z,n); H = hess(a,z,n)
        eps = 1e-6
        for k in range(3*n+1):
            zp = z.copy(); zp[k]+=eps; zm = z.copy(); zm[k]-=eps
            worst_g = max(worst_g, abs((val(a,zp,n)-val(a,zm,n))/(2*eps) - g[k]))
        for k in range(3*n+1):
            zp = z.copy(); zp[k]+=eps; zm = z.copy(); zm[k]-=eps
            row = (grad(a,zp,n)-grad(a,zm,n))/(2*eps)
            worst_H = max(worst_H, np.max(np.abs(row - H[k])))
    return worst_g, worst_H

# ---------- 2. sympy symbolic cross-check on a symbolic atom ---------------
def sympy_check():
    n=2
    ax0,ay0,t0,ax1,ay1,t1,L = sp.symbols('ax0 ay0 t0 ax1 ay1 t1 L', real=True)
    Z=[ax0,ay0,t0,ax1,ay1,t1,L]
    worst=0
    for owner in (0,1):
        for axk in (0,1):
            for s in (1,-1):
                for e1 in (1,-1):
                    for e2 in (1,-1):
                        to = t0 if owner==0 else t1
                        nv = sp.Matrix([sp.cos(to), sp.sin(to)]) if axk==0 else sp.Matrix([-sp.sin(to), sp.cos(to)])
                        d = sp.Matrix([ax1-ax0, ay1-ay0])
                        g = s*(nv.T*d)[0] - sp.Rational(1,2) - sp.Rational(1,2)*(e1*sp.cos(t1-t0)+e2*sp.sin(t1-t0))
                        G = [sp.diff(g,v) for v in Z]
                        Hs = [[sp.diff(g,v,w) for w in Z] for v in Z]
                        f = sp.lambdify(Z, [g]+G+[x for r in Hs for x in r], 'numpy')
                        for _ in range(3):
                            zz = rng.uniform(-3,3,7)
                            out = np.array(f(*zz), dtype=float)
                            atom=('pair',0,1,owner,axk,s,e1,e2)
                            worst=max(worst, abs(out[0]-val(atom,zz,n)))
                            worst=max(worst, np.max(np.abs(out[1:8]-grad(atom,zz,n))))
                            worst=max(worst, np.max(np.abs(out[8:].reshape(7,7)-hess(atom,zz,n))))
    # walls
    for side in range(4):
        for e1 in (1,-1):
            for e2 in (1,-1):
                base=[ax0,L-ax0,ay0,L-ay0][side]
                g=base - sp.Rational(1,2)*(e1*sp.cos(t0)+e2*sp.sin(t0))
                G=[sp.diff(g,v) for v in Z]; Hs=[[sp.diff(g,v,w) for w in Z] for v in Z]
                f=sp.lambdify(Z,[g]+G+[x for r in Hs for x in r],'numpy')
                for _ in range(3):
                    zz=rng.uniform(-3,3,7)
                    out=np.array(f(*zz),dtype=float); atom=('wall',0,side,e1,e2)
                    worst=max(worst, abs(out[0]-val(atom,zz,n)))
                    worst=max(worst, np.max(np.abs(out[1:8]-grad(atom,zz,n))))
                    worst=max(worst, np.max(np.abs(out[8:].reshape(7,7)-hess(atom,zz,n))))
    return worst

# ---------- 3. separation predicate vs independent polygon clipping --------
def square_poly(a, t):
    u=np.array([np.cos(t),np.sin(t)]); v=np.array([-np.sin(t),np.cos(t)])
    return [a+0.5*(e1*u+e2*v) for e1,e2 in ((1,1),(-1,1),(-1,-1),(1,-1))]

def clip_area(P, Q):
    """area of intersection of two convex polygons (Sutherland-Hodgman)."""
    def inside(p, A, B):  # left of A->B  (Q given CCW)
        return (B[0]-A[0])*(p[1]-A[1]) - (B[1]-A[1])*(p[0]-A[0]) >= -1e-15
    def inter(p1,p2,A,B):
        d1=np.array(p2)-np.array(p1); d2=np.array(B)-np.array(A)
        den=d1[0]*d2[1]-d1[1]*d2[0]
        if abs(den)<1e-18: return p2
        tt=((A[0]-p1[0])*d2[1]-(A[1]-p1[1])*d2[0])/den
        return np.array(p1)+tt*d1
    def ccw(poly):
        s=sum((poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1]) for i in range(len(poly)))
        return poly if s>0 else poly[::-1]
    P=ccw([np.array(p) for p in P]); Q=ccw([np.array(q) for q in Q])
    out=P
    for k in range(len(Q)):
        A,B=Q[k],Q[(k+1)%len(Q)]
        if not out: return 0.0
        new=[]
        for m in range(len(out)):
            cur,prv=out[m],out[m-1]
            ci,pi=inside(cur,A,B),inside(prv,A,B)
            if ci:
                if not pi: new.append(inter(prv,cur,A,B))
                new.append(cur)
            elif pi: new.append(inter(prv,cur,A,B))
        out=new
    if len(out)<3: return 0.0
    s=sum((out[i][0]*out[(i+1)%len(out)][1]-out[(i+1)%len(out)][0]*out[i][1]) for i in range(len(out)))
    return abs(s)/2

def sep_check(trials=6000):
    bad=[]; worst_disagree=0.0
    for _ in range(trials):
        a0=rng.uniform(-1.2,1.2,2); a1=rng.uniform(-1.2,1.2,2)
        t0=rng.uniform(-3.3,3.3); t1=rng.uniform(-3.3,3.3)
        z=np.array([a0[0],a0[1],t0,a1[0],a1[1],t1,3.0])
        m,_=pair_sep_margin(0,1,z,2)
        A=clip_area(square_poly(a0,t0), square_poly(a1,t1))
        # predicate: m>=0  <=>  A==0
        if m> 1e-9 and A>1e-9: bad.append(('sep-but-overlap',m,A))
        if m< -1e-9 and A<1e-12: bad.append(('nosep-but-disjoint',m,A))
        if abs(m)<1e-9: worst_disagree=max(worst_disagree,A)
    return bad, worst_disagree

if __name__=='__main__':
    wg,wH=fd_check()
    print('finite-difference: worst |grad err| = %.3e   worst |hess err| = %.3e'%(wg,wH))
    print('sympy cross-check: worst err = %.3e'%sympy_check())
    bad,wd=sep_check()
    print('separation predicate vs polygon clipping: %d disagreements on 6000 random pairs (boundary area %.2e)'%(len(bad),wd))
    for b in bad[:10]: print('   ',b)
