"""True corner threshold rho_2 = min over pairs of interior-disjoint unit squares in the quadrant
of  max_i dist(0,Q_i).   Reduced parametrisation:  square i = (a_i,b_i,t_i),
a_i = gap to the y-axis, b_i = gap to the x-axis, t_i in [0,pi/2]; centre c_i=(a_i+w_i/2, b_i+w_i/2).
Disjointness: SAT over the 8 facet normals of the Minkowski octagon.  COMPUTED_HEURISTIC."""
import numpy as np, sys
from scipy.optimize import minimize, NonlinearConstraint
W = lambda a: np.abs(np.cos(a))+np.abs(np.sin(a))
def wid(t): return np.cos(t)+np.sin(t)

def dist0(a,b,t):
    """exact distance from origin to the unit square with wall gaps a,b and angle t in [0,pi/2]"""
    c = np.array([a+wid(t)/2, b+wid(t)/2])
    # dist = max over unit n of (<n,c> - W(theta_n - t)/2)_+ ; the max is attained at one of the
    # directions normal to an edge, or along the direction to a vertex. Compute directly:
    ct,st=np.cos(t),np.sin(t)
    V=np.array([[a,b+ct],[a+st,b],[a+st+ct,b+ct- 0.0],[a+ct- 0.0,b+ct+st]])
    # rebuild vertices properly
    Lft=np.array([a,b+ct]); B=np.array([a+st,b])
    e=np.array([ct,st])
    V=np.array([Lft,B,B+e,Lft+e])
    best=0.0
    # distance from 0 to convex polygon (0 outside for a,b>=0 unless degenerate)
    for k in range(4):
        P,Qv=V[k],V[(k+1)%4]
        d=Qv-P; L2=d@d
        s=np.clip(-(P@d)/L2,0,1); pt=P+s*d
        dd=np.hypot(*pt)
        if k==0 or dd<best: best=dd
    return best

def sep(a1,b1,t1,a2,b2,t2,which):
    c1=np.array([a1+wid(t1)/2,b1+wid(t1)/2]); c2=np.array([a2+wid(t2)/2,b2+wid(t2)/2])
    dc=c2-c1
    axes=[t1,t1+np.pi/2,t2,t2+np.pi/2]
    vals=[]
    for th in axes:
        n=np.array([np.cos(th),np.sin(th)])
        h=(W(th-t1)+W(th-t2))/2
        vals.append(abs(dc@n)-h)
    return max(vals) if which=='max' else vals

def run(ntry=4000,seed=1):
    rng=np.random.default_rng(seed); best=(9e9,None)
    def obj(z): return max(dist0(z[0],z[1],z[2]),dist0(z[3],z[4],z[5]))
    def con(z):
        return np.array([sep(*z,'max')]+[z[0],z[1],z[3],z[4]])
    nl=NonlinearConstraint(con,0,np.inf)
    for _ in range(ntry):
        z=np.array([rng.uniform(0,1.2),rng.uniform(0,1.2),rng.uniform(0,np.pi/2),
                    rng.uniform(0,1.2),rng.uniform(0,1.2),rng.uniform(0,np.pi/2)])
        try:
            r=minimize(obj,z,constraints=[nl],method='SLSQP',options=dict(maxiter=500,ftol=1e-14))
            r=minimize(obj,r.x,constraints=[nl],method='SLSQP',options=dict(maxiter=500,ftol=1e-16))
        except Exception: continue
        if con(r.x).min()<-1e-10: continue
        v=obj(r.x)
        if v<best[0]: best=(v,r.x.copy())
    return best
if __name__=='__main__':
    v,z=run(int(sys.argv[1]) if len(sys.argv)>1 else 3000)
    print("rho_2 (heuristic upper bound) =",v)
    print("argmin (a1,b1,t1,a2,b2,t2) =",np.round(z,9).tolist())
    print("t in degrees:",np.degrees(z[2]),np.degrees(z[5]))
    print("dist1,dist2 =",dist0(z[0],z[1],z[2]),dist0(z[3],z[4],z[5]))
    print("sep axes =",np.round(sep(*z,'all'),9))
