import numpy as np, itertools, json
from scipy.optimize import minimize
N=17
def unpack(z): return z[:51].reshape(17,3), z[51]
def rels(th):
    c,s=np.cos(th),np.sin(th)
    E=np.array([[1,1],[-1,1],[-1,-1],[1,-1]],float)
    # r = 0.5*(e1*u + e2*v), u=(c,s), v=(-s,c)
    rx=0.5*(E[:,0]*c - E[:,1]*s); ry=0.5*(E[:,0]*s + E[:,1]*c)
    return np.stack([rx,ry],axis=1)   # 4x2
def allverts(P):
    V=np.zeros((17,4,2))
    for i in range(17):
        V[i]=P[i,:2]+rels(P[i,2])
    return V
def normals(th):
    c,s=np.cos(th),np.sin(th)
    return np.array([[c,s],[-s,c],[-c,-s],[s,-c]])
def branchG(P,V,o,m,q):
    n=normals(P[o,2])[m]
    return np.min((V[q]-P[o,:2])@n)-0.5
def pairmargin(P,V,i,j):
    return max(max(branchG(P,V,o,m,q) for m in range(4)) for (o,q) in ((i,j),(j,i)))
def wallmargin(P,V,L):
    return min(V[:,:,0].min(), V[:,:,1].min(), (L-V[:,:,0]).min(), (L-V[:,:,1]).min())
def admissibility(z):
    P,L=unpack(z); V=allverts(P)
    wm=wallmargin(P,V,L)
    pm=min(pairmargin(P,V,i,j) for i,j in itertools.combinations(range(17),2))
    return wm,pm
def minimizeL(z0, branchmap, maxiter=800):
    """branchmap: dict (i,j)->(o,m,q) for every pair"""
    def cons_f(z):
        P,L=unpack(z); V=allverts(P)
        out=[]
        out.append(V[:,:,0].ravel()); out.append(V[:,:,1].ravel())
        out.append((L-V[:,:,0]).ravel()); out.append((L-V[:,:,1]).ravel())
        for (i,j),(o,m,q) in branchmap.items():
            n=normals(P[o,2])[m]
            out.append((V[q]-P[o,:2])@n-0.5)
        return np.concatenate(out)
    res=minimize(lambda z: z[51], z0, jac=lambda z: np.eye(52)[51],
                 constraints=[{'type':'ineq','fun':cons_f}],
                 method='SLSQP', options=dict(maxiter=maxiter,ftol=1e-16))
    return res
def bestbranchmap(z):
    P,L=unpack(z); V=allverts(P); bm={}
    for i,j in itertools.combinations(range(17),2):
        best=None
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                g=branchG(P,V,o,m,q)
                if best is None or g>best[0]: best=(g,(o,m,q))
        bm[(i,j)]=best[1]
    return bm
def loadz():
    D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
    z=np.zeros(52)
    for s in D['squares']:
        i=s['i']; z[3*i]=float(s['x']); z[3*i+1]=float(s['y']); z[3*i+2]=float(s['theta'])
    z[51]=float(D['L']); return z,float(D['L'])
