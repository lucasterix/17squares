"""n=5 validation via fixed-L feasibility MILP (much faster than min-L)."""
import numpy as np, time, sys
from core import *
from scipy.optimize import milp, LinearConstraint, Bounds
rng = np.random.default_rng(23)
S5 = 2 + 1/np.sqrt(2)

def feasible_at_L(thetas, L, time_limit=30.0):
    """Is there an admissible packing of len(thetas) unit squares at side exactly L?
       Returns True/False; raises if the solver does not conclude."""
    th = np.asarray(thetas,float); n=len(th); P=pairs_of(n)
    nv=2*n; nz=8*len(P); N=nv+nz
    M = np.sqrt(2.0)*L + 2.0
    rows=[];lo=[];hi=[]
    for i in range(n):
        wi=w(th[i])
        if wi/2 > L-wi/2 + 1e-12: return False     # square does not even fit
        r=np.zeros(N); r[2*i]=1.0;   rows.append(r); lo.append(wi/2); hi.append(L-wi/2)
        r=np.zeros(N); r[2*i+1]=1.0; rows.append(r); lo.append(wi/2); hi.append(L-wi/2)
    for k,(i,j) in enumerate(P):
        dirs=pair_dirs(th[i],th[j]); rr=pair_r(th[i],th[j])
        for b in range(8):
            d=dirs[b]; r=np.zeros(N)
            r[2*i]=-d[0]; r[2*i+1]=-d[1]; r[2*j]=d[0]; r[2*j+1]=d[1]; r[nv+8*k+b]=-M
            rows.append(r); lo.append(rr-M); hi.append(np.inf)
        r=np.zeros(N); r[nv+8*k:nv+8*k+8]=1.0; rows.append(r); lo.append(1.0); hi.append(8.0)
    con=LinearConstraint(np.array(rows), np.array(lo), np.array(hi))
    res=milp(c=np.zeros(N), constraints=con,
             integrality=np.concatenate([np.zeros(nv),np.ones(nz)]),
             bounds=Bounds(np.zeros(N), np.concatenate([np.full(nv,L),np.ones(nz)])),
             options={"time_limit":time_limit})
    assert res.status in (0,2), f"inconclusive MILP: status={res.status} {res.message}"
    return res.status == 0

# sanity: must be feasible at L slightly above s_5 at the candidate angles, infeasible below
thc=[0.,0.,0.,0.,np.pi/4]
for L in [S5+1e-4, S5-1e-4]:
    print(f"  candidate angles, L={L:.8f}: feasible={feasible_at_L(thc,L)}")
for L in [2.0+1e-4, 2.0-1e-4]:
    print(f"  n=2 axis,        L={L:.8f}: feasible={feasible_at_L([0.,0.],L)}")
sys.stdout.flush()

# global scan of the 5-torus at L = s_5 - eps : every angle vector must be INFEASIBLE
eps = 1e-4; L = S5 - eps
t0=time.time(); tested=0; viol=[]
while time.time()-t0 < 600:
    th = np.sort(rng.uniform(0,np.pi/2,5))
    try:
        f = feasible_at_L(list(th), L, time_limit=20.0)
    except AssertionError:
        continue
    tested+=1
    if f:
        viol.append(th.copy()); print("  VIOLATION (packing below s_5!):", np.round(th,6)); sys.stdout.flush()
print(f"random scan of the 5-torus at L = s_5 - {eps}: {tested} angle vectors tested, "
      f"{len(viol)} feasible (expect 0)")

# structured scan: coarse grid on the sorted fundamental domain
import itertools
G=7; grid=[np.pi/2*i/(G-1) for i in range(G)]
tested=0; viol2=[]
t0=time.time()
for combo in itertools.combinations_with_replacement(range(G),5):
    if time.time()-t0>500: print("  (grid scan truncated by time)"); break
    th=[grid[i] for i in combo]
    try: f=feasible_at_L(th,L,time_limit=15.0)
    except AssertionError: continue
    tested+=1
    if f: viol2.append(th)
print(f"grid scan ({G}^5 sorted = {tested} tested): {len(viol2)} feasible (expect 0)")
