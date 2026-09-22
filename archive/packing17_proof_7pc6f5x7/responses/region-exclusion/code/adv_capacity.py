"""Adversarial search: try to BEAT the proved capacity thresholds T1,T2,T3.
Minimise r = max_i dist(p, Q_i) over m pairwise interior-disjoint unit squares in [0,L]^2,
with p constrained to a corner / an edge / free.  COMPUTED_HEURISTIC (float search) -- used
only to look for counterexamples to the PROVED upper bounds and to locate true thresholds."""
import numpy as np, itertools, sys
from scipy.optimize import minimize

def corners(c, t):
    ct, st = np.cos(t), np.sin(t)
    R = np.array([[ct, -st], [st, ct]])
    V = np.array([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]])
    return V @ R.T + c

def dist_pt_sq(p, c, t):
    # distance from p to the closed square (0 if inside)
    ct, st = np.cos(t), np.sin(t)
    d = p - c
    lx = d[0]*ct + d[1]*st      # local coords
    ly = -d[0]*st + d[1]*ct
    ex = max(abs(lx)-.5, 0.0); ey = max(abs(ly)-.5, 0.0)
    return np.hypot(ex, ey)

def sep_gap(c1,t1,c2,t2):
    """max over SAT axes of the separation gap; >=0 iff interiors disjoint."""
    P1, P2 = corners(c1,t1), corners(c2,t2)
    best = -1e9
    for t in (t1, t1+np.pi/2, t2, t2+np.pi/2):
        u = np.array([np.cos(t), np.sin(t)])
        a1, b1 = (P1@u).min(), (P1@u).max()
        a2, b2 = (P2@u).min(), (P2@u).max()
        best = max(best, max(a2-b1, a1-b2))
    return best

def wid(t): return abs(np.cos(t))+abs(np.sin(t))

def run(m, mode, L=6.0, ntry=4000, seed=0):
    rng = np.random.default_rng(seed)
    # unknowns: p (0,1 or 2 free coords) + m*(cx,cy,t)
    if mode=='corner': npar_p=0
    elif mode=='edge': npar_p=1
    else: npar_p=2
    def unpack(z):
        if mode=='corner': p=np.array([0.,0.])
        elif mode=='edge': p=np.array([z[0],0.])
        else: p=np.array([z[0],z[1]])
        S=[(np.array([z[npar_p+3*i],z[npar_p+3*i+1]]), z[npar_p+3*i+2]) for i in range(m)]
        return p,S
    def obj(z):
        p,S=unpack(z)
        r=max(dist_pt_sq(p,c,t) for c,t in S)
        pen=0.0
        for (c,t) in S:
            w=wid(t)/2
            pen+=sum(max(0.,w-c[k])**2+max(0.,c[k]-(L-w))**2 for k in (0,1))
        for i,j in itertools.combinations(range(m),2):
            g=sep_gap(S[i][0],S[i][1],S[j][0],S[j][1])
            pen+=max(0.,-g)**2
        return r + 300.0*pen
    best=(1e9,None)
    for _ in range(ntry):
        z=np.empty(npar_p+3*m)
        if mode=='edge': z[0]=rng.uniform(1,L-1)
        elif mode=='free': z[0:2]=rng.uniform(1,L-1,2)
        for i in range(m):
            z[npar_p+3*i:npar_p+3*i+2]=rng.uniform(.75,2.5,2) if mode=='corner' else \
                (np.array([z[0] if mode!='free' else z[0], 0.8])+rng.normal(0,1.0,2))
            z[npar_p+3*i+2]=rng.uniform(0,np.pi/2)
        res=minimize(obj,z,method='Nelder-Mead',options=dict(maxiter=6000,fatol=1e-12,xatol=1e-10))
        res=minimize(obj,res.x,method='Nelder-Mead',options=dict(maxiter=6000,fatol=1e-14,xatol=1e-12))
        p,S=unpack(res.x)
        # feasibility check with tolerance
        ok=True
        for (c,t) in S:
            w=wid(t)/2
            if c[0]<w-1e-9 or c[1]<w-1e-9 or c[0]>L-w+1e-9 or c[1]>L-w+1e-9: ok=False
        for i,j in itertools.combinations(range(m),2):
            if sep_gap(S[i][0],S[i][1],S[j][0],S[j][1])< -1e-9: ok=False
        if ok:
            r=max(dist_pt_sq(p,c,t) for c,t in S)
            if r<best[0]: best=(r,(p,S))
    return best

if __name__=='__main__':
    tests=[('corner',2,0.5,'T1: 2 squares vs corner  (proved >= 1/2)'),
           ('edge',3,1-np.sqrt(2)/2,'T2: 3 squares vs edge point (proved >= 0.2928932)'),
           ('free',5,1/(2*np.sin(np.pi/5))-np.sqrt(2)/2,'T3: 5 squares vs free point (proved >= 0.1435436)'),
           ('corner',3,None,'corner, 3 squares (threshold unknown)'),
           ('edge',4,None,'edge, 4 squares (threshold unknown)'),
           ('free',6,None,'free, 6 squares (threshold unknown)')]
    for mode,m,thr,desc in tests:
        r,cfg=run(m,mode,ntry=int(sys.argv[1]) if len(sys.argv)>1 else 600,seed=12345+m)
        s=f"{desc}\n   best r found = {r:.9f}"
        if thr is not None:
            s+=f"   proved lower bound = {thr:.9f}   VIOLATION={'YES' if r<thr-1e-7 else 'no'}"
        print(s, flush=True)
        if cfg is not None:
            p,S=cfg
            print("   p=",np.round(p,6)," squares=",[(np.round(c,6).tolist(),round(float(t),6)) for c,t in S], flush=True)
