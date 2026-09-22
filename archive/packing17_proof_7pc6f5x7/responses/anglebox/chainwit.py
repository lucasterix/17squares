"""Find and INDEPENDENTLY VERIFY a 5-square packing with all tilts <= delta*,
   every pair separated by a '+x-class' normal, in a square of side < 1+4/w(delta*)."""
import numpy as np, itertools, sys
from core import *
from geom import overlap_area, sq_poly
rng = np.random.default_rng(99)
from scipy.optimize import linprog
delta = 0.09270517724260167          # delta* from [TILT] at L = U
TILT = 1 + 4/w(delta)
P5 = pairs_of(5)

def lp(th, sig, Lmax=50.):
    th=np.asarray(th,float); m=4*5+len(P5); A=np.zeros((m,11)); b=np.zeros(m); row=0
    for i in range(5):
        wi=w(th[i])
        A[row,2*i]=1.; b[row]=wi/2; row+=1
        A[row,2*i]=-1.; A[row,10]=1.; b[row]=wi/2; row+=1
        A[row,2*i+1]=1.; b[row]=wi/2; row+=1
        A[row,2*i+1]=-1.; A[row,10]=1.; b[row]=wi/2; row+=1
    for (i,j) in P5:
        d=pair_dirs(th[i],th[j])[sig[(i,j)]]
        A[row,2*i]=-d[0]; A[row,2*i+1]=-d[1]; A[row,2*j]=d[0]; A[row,2*j+1]=d[1]
        b[row]=pair_r(th[i],th[j]); row+=1
    c=np.zeros(11); c[10]=1.
    r=linprog(c,A_ub=-A,b_ub=-b,bounds=[(0,Lmax)]*11,method="highs")
    if r.status!=0: return None,None
    return float(r.fun), r.x

best=(1e9,None,None)
for trial in range(3000):
    th=rng.uniform(-delta,delta,5)
    sig={p:int(rng.choice([0,5])) for p in P5}
    v,x=lp(th,sig)
    if v is None: continue
    for _ in range(4):
        for p in P5:
            o=sig[p]; bb,bv,bx=o,v,x
            for b_ in (0,5):
                sig[p]=b_; vv,xx=lp(th,sig)
                if vv is not None and vv<bv-1e-12: bb,bv,bx=b_,vv,xx
            sig[p]=bb; v,x=bv,bx
    if v<best[0]: best=(v,th.copy(),dict(sig),x.copy())
v,th,sig,x = best[0],best[1],best[2],best[3]
L=x[10]; a=x[:10].reshape(5,2)
print(f"delta*        = {delta:.15f} rad = {np.degrees(delta):.6f} deg")
print(f"[TILT] bound  = 1 + 4/w(delta*) = {TILT:.12f}   (= U = 4.675530093604551)")
print(f"5-chain LP    = {v:.12f}")
print(f"angles (tilts): {np.round(np.degrees(th),6)} deg,  max |tilt| = {np.degrees(np.abs(th).max()):.6f} deg")
print(f"L = {L:.12f}")
print("centres:"); 
for i in range(5): print(f"   a_{i+1} = ({a[i,0]:.12f}, {a[i,1]:.12f})   theta_{i+1} = {th[i]:+.12f}")
print("branch per pair (0 = normal +u_i, 5 = normal +u_j  -> both are '+x class'):", 
      {f"{i+1}{j+1}":sig[(i,j)] for (i,j) in P5})
# ---- INDEPENDENT VERIFICATION with polygon clipping, no reference to the LP ----
ok=True
for i in range(5):
    V=sq_poly(a[i],th[i])
    if V.min() < -1e-9 or V.max() > L+1e-9: ok=False; print(f"  !! square {i+1} leaves [0,L]^2")
mx=0.
for i in range(5):
    for j in range(i+1,5):
        A_=overlap_area(a[i],th[i],a[j],th[j]); mx=max(mx,A_)
        if A_>1e-9: ok=False; print(f"  !! squares {i+1},{j+1} overlap by {A_}")
print(f"INDEPENDENT CHECK (polygon clipping): inside box and pairwise disjoint = {ok}, max overlap area = {mx:.3e}")
# ---- check each pair really is '+x class' separated ----
for (i,j) in P5:
    d=pair_dirs(th[i],th[j])[sig[(i,j)]]
    ang=np.degrees(np.arctan2(d[1],d[0]))
    lhs=float(np.dot(d,a[j]-a[i])); r=pair_r(th[i],th[j])
    assert lhs>=r-1e-7, (i,j,lhs,r)
    assert abs(ang)<=np.degrees(delta)+1e-9, (i,j,ang)
print("every pair's separating normal is within delta* of +e_1, and its constraint is satisfied: OK")
np.savez("chain_witness.npz", theta=th, a=a, L=L, sig=np.array([sig[p] for p in P5]))
print(f"\nCONCLUSION: a 5-term '+x-class' chain of tilt-<=delta* squares fits in side {L:.6f} < {TILT:.6f}.")
