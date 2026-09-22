"""n=2 validation: closed-form v_2(theta) from the dual, and the proof that min = 2."""
import numpy as np, itertools
from core import *
rng = np.random.default_rng(7)

def v2_formula(t1,t2):
    w1,w2 = w(t1), w(t2); W = max(w1,w2)
    return max(W, (w1+w2)/2 + (1+w(t1-t2))/(2*W))

def v2_formula_branch(t1,t2,b):
    d = pair_dirs(t1,t2)[b]; nd = abs(d[0])+abs(d[1])
    return max(w(t1),w(t2), (w(t1)+w(t2))/2 + (1+w(t1-t2))/(2*nd))

# (a) formula per branch == LP value per branch
mx = 0.0
for _ in range(4000):
    t1,t2 = rng.uniform(0,np.pi,2); b = int(rng.integers(0,8))
    lp,_ = solve_LP([t1,t2],[b]); mx = max(mx, abs(lp - v2_formula_branch(t1,t2,b)))
print(f"A) max |LP(theta,sigma) - closed form| over 4000 random (theta,branch) = {mx:.3e}")

# (b) min over branches == formula
mx = 0.0
for _ in range(2000):
    t1,t2 = rng.uniform(0,np.pi,2)
    lp = min(solve_LP([t1,t2],[b])[0] for b in range(8))
    mx = max(mx, abs(lp - v2_formula(t1,t2)))
print(f"B) max |min_sigma LP - v2 formula| over 2000 random theta      = {mx:.3e}")

# (c) MILP agrees
mx = 0.0
for _ in range(60):
    t1,t2 = rng.uniform(0,np.pi,2)
    mv,_,_ = solve_MILP([t1,t2], Lmax=6.0)
    mx = max(mx, abs(mv - v2_formula(t1,t2)))
print(f"C) max |MILP - v2 formula| over 60 random theta                = {mx:.3e}")

# (d) global minimum of the closed form: fine grid + local polish
best = (1e9,None)
N=1201
for i in range(N):
    t1 = np.pi/2*i/(N-1)
    for j in range(N):
        t2 = np.pi/2*j/(N-1)
        val = v2_formula(t1,t2)
        if val < best[0]: best = (val,(t1,t2))
print(f"D) grid min of v2 on [0,pi/2]^2 ({N}x{N}): {best[0]:.15f} at {best[1]}")

# (e) the reduced 2-variable function Phi(p,q) and its two branch-forms
def wq(x): return np.cos(x)+np.sin(x)
def Phi1(p,q): return wq(q)**2-4*wq(q)+1+2*wq(q)*np.cos(p)+2*np.sin(q)*np.sin(p)
def Phi2(p,q): return wq(q)**2-4*wq(q)+1+2*np.cos(q)*wq(p)+2*np.cos(p)*np.sin(q)
def Phi(p,q):  return min(Phi1(p,q),Phi2(p,q))
mn = 1e9; arg=None
M=2001
for i in range(M):
    q = np.pi/4*i/(M-1)
    for j in range(i+1):
        p = np.pi/4*j/(M-1)
        v = Phi(p,q)
        if v < mn: mn, arg = v, (p,q)
print(f"E) min of Phi = 2*W*(v2-2) on 0<=p<=q<=pi/4 : {mn:.3e} at (p,q)={arg}")

# (f) check Phi == 2*W*(v2-2) by re-deriving v2 from (p,q)  [independent route]
bad=0; mxd=0
for _ in range(20000):
    q = rng.uniform(0,np.pi/4); p = rng.uniform(0,q)
    A = np.pi/4-p; B = np.pi/4-q                 # |psi_1|=A >= |psi_2|=B
    for s1 in (1,-1):
        for s2 in (1,-1):
            t1 = np.pi/4 + s1*A; t2 = np.pi/4 + s2*B
            W = max(w(t1),w(t2))
            lhs = 2*W*( (w(t1)+w(t2))/2 + (1+w(t1-t2))/(2*W) - 2 )
            rhs = Phi1(p,q) if abs(abs(t1-t2)-abs(A-B))<1e-12 else Phi2(p,q)
            mxd = max(mxd, abs(lhs-rhs))
print(f"F) max |2W(v2-2) - Phi_branchform| over 20000 random (p,q,signs) = {mxd:.3e}")

# (g) concavity in p (the proof step) checked numerically
worst = -1e9
for _ in range(200000):
    q = rng.uniform(0,np.pi/4); p = rng.uniform(0,q) if q>0 else 0.0
    d2a = -2*wq(q)*np.cos(p) - 2*np.sin(q)*np.sin(p)
    d2b = -2*np.cos(q)*wq(p) - 2*np.cos(p)*np.sin(q)
    worst = max(worst, d2a, d2b)
print(f"G) max over 200k samples of d^2Phi_k/dp^2 (must be < 0) = {worst:.6f}")

# (h) endpoint identities
for q in [0.0,0.1,0.4,np.pi/4]:
    u = wq(q)
    print(f"   q={q:.5f}: Phi1(0,q)={Phi1(0,q):.12f} vs (w-1)^2={(u-1)**2:.12f} | "
          f"Phi1(q,q)={Phi1(q,q):.12f} vs 2(w-1)^2={2*(u-1)**2:.12f} | "
          f"Phi2(0,q)={Phi2(0,q):.12f} | Phi2(q,q)={Phi2(q,q):.12f} vs u(3u-4+sqrt(2-u^2))={u*(3*u-4+np.sqrt(2-u*u)):.12f}")
