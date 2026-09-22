"""Target (4): the near-axis box.  Does the LP dual reproduce [TILT] L >= 1 + k/w(delta)?"""
import numpy as np, itertools, time
from core import *
rng = np.random.default_rng(5)

def tiltbound(delta, k=4): return 1 + k/w(delta)

# (a) exactness at delta = 0 : 5 squares, x-chain, theta = 0
th = [0.0]*5; P5 = pairs_of(5)
sig_chain = {p: 0 for p in P5}          # branch 0 = +u_i ; at theta=0 that is +e1
v,z = solve_LP(th, sig_chain)
print(f"(a) 5 axis-parallel squares, full x-order sigma : v = {v:.15f}   [TILT] 1+4/w(0) = {tiltbound(0.0):.15f}")
v17,_ = solve_LP([0.0]*17, {p:0 for p in pairs_of(17)})
print(f"    17 axis-parallel squares, full x-order      : v = {v17:.12f}  (expect 17)")

# certificate with lambda only on consecutive pairs
lam = {p: (1.0 if p[1]==p[0]+1 else 0.0) for p in P5}
val,y = cert_value(lam, th, sig_chain)
res,bty = check_dual_feasible(y, th, sig_chain)
print(f"    consecutive-pair lambda: Val = {val:.15f}, |A^Ty-c| = {res:.2e}, b^Ty = {bty:.15f}")

# (b) tilts <= delta : sigma restricted to the '+x class' branches {0 (u_i), 5 (u_j)}
def worst_chain_value(delta, nsq=5, ntheta=4000, full=True):
    """min over (theta in [-delta,delta]^nsq, sigma in +x-class^pairs) of v(theta,sigma).
       full=True uses all pairs; full=False only consecutive pairs."""
    P = pairs_of(nsq)
    use = P if full else [p for p in P if p[1]==p[0]+1]
    best = (1e9,None,None)
    for _ in range(ntheta):
        th = rng.uniform(-delta,delta,nsq)
        # greedy worst sigma: try random restarts of coordinate descent
        sig = {p:int(rng.choice([0,5])) for p in use}
        cur,_ = solve_LP_sub(th, sig, use, nsq)
        for _sweep in range(3):
            for p in use:
                o = sig[p]; bb,bv = o,cur
                for b in (0,5):
                    sig[p]=b
                    try: vv,_ = solve_LP_sub(th,sig,use,nsq)
                    except AssertionError: continue
                    if vv < bv-1e-12: bb,bv=b,vv
                sig[p]=bb; cur=bv
        if cur < best[0]: best = (cur, th.copy(), dict(sig))
    return best

def solve_LP_sub(thetas, sigma, use, nsq, Lmax=50.0):
    from scipy.optimize import linprog
    th = np.asarray(thetas,float)
    m = 4*nsq+len(use); A = np.zeros((m,2*nsq+1)); b = np.zeros(m); row=0
    for i in range(nsq):
        wi=w(th[i])
        A[row,2*i]=1.0; b[row]=wi/2; row+=1
        A[row,2*i]=-1.0; A[row,2*nsq]=1.0; b[row]=wi/2; row+=1
        A[row,2*i+1]=1.0; b[row]=wi/2; row+=1
        A[row,2*i+1]=-1.0; A[row,2*nsq]=1.0; b[row]=wi/2; row+=1
    for (i,j) in use:
        d = pair_dirs(th[i],th[j])[sigma[(i,j)]]
        A[row,2*i]=-d[0]; A[row,2*i+1]=-d[1]; A[row,2*j]=d[0]; A[row,2*j+1]=d[1]
        b[row]=pair_r(th[i],th[j]); row+=1
    c=np.zeros(2*nsq+1); c[2*nsq]=1.0
    res=linprog(c,A_ub=-A,b_ub=-b,bounds=[(0,Lmax)]*(2*nsq+1),method="highs")
    assert res.status==0, f"status {res.status}"
    return float(res.fun), res.x

print()
print("(b) 5 squares, all tilts <= delta, sigma restricted to the '+x class':")
print(f"{'delta(rad)':>11} {'delta(deg)':>10} {'[TILT] 1+4/w':>14} {'LP: consec pairs':>17} {'LP: all 10 pairs':>17} {'hand chain formula':>19}")
def handchain(delta):
    drift = (1-np.cos(delta)) + 2*np.sin(delta)
    return 1 + 4.0/(w(delta) + 1.5*drift)
for delta in [0.0, 0.005, 0.01, 0.02, 0.0221, 0.05, 0.0928022]:
    b_c = worst_chain_value(delta, ntheta=(1 if delta==0 else 250), full=False)[0]
    b_f = worst_chain_value(delta, ntheta=(1 if delta==0 else 250), full=True)[0]
    print(f"{delta:11.6f} {np.degrees(delta):10.4f} {tiltbound(delta):14.6f} {b_c:17.6f} {b_f:17.6f} {handchain(delta):19.6f}")
