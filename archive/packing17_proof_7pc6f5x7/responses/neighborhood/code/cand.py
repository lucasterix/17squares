"""Independent reconstruction of the 17-square candidate in MY normal form,
   and independent verification of admissibility + contact structure."""
import json, numpy as np, sys, itertools
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from atoms import *
from mpmath import mp, mpf
mp.dps=60

D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17
Lm=mpf(D['L'])
XS=[mpf(s['x']) for s in D['squares']]; YS=[mpf(s['y']) for s in D['squares']]
CS=[mpf(s['cos']) for s in D['squares']]; SS=[mpf(s['sin']) for s in D['squares']]
TH=[mpf(s['theta']) for s in D['squares']]

def z_float():
    z=np.zeros(3*N+1)
    for i in range(N):
        z[3*i]=float(XS[i]); z[3*i+1]=float(YS[i]); z[3*i+2]=float(TH[i])
    z[idx_L(N)]=float(Lm); return z

# --- exact (mpmath) versions of the atoms, independent of atoms.py ---------
def u_(i): return (CS[i],SS[i])
def v_(i): return (-SS[i],CS[i])
def vert(i,k):
    e1,e2=[(1,1),(-1,1),(-1,-1),(1,-1)][k]
    u,v=u_(i),v_(i)
    return (XS[i]+(e1*u[0]+e2*v[0])/2, YS[i]+(e1*u[1]+e2*v[1])/2)
def wall_vals():
    out={}
    for i in range(N):
        for k in range(4):
            P=vert(i,k)
            out[('x>=0',i,k)]=P[0]; out[('y>=0',i,k)]=P[1]
            out[('x<=L',i,k)]=Lm-P[0]; out[('y<=L',i,k)]=Lm-P[1]
    return out
def normal(o,m):
    c,s=CS[o],SS[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def pg(o,m,q,k):
    n=normal(o,m); P=vert(q,k)
    return n[0]*(P[0]-XS[o])+n[1]*(P[1]-YS[o])-mpf(1)/2
def branchG(o,m,q): return min(pg(o,m,q,k) for k in range(4))

if __name__=='__main__':
    EPS=mpf(10)**-40
    wv=wall_vals(); wmin=min(wv.values())
    print('exact min wall value            : ', mp.nstr(wmin,8))
    tightwall=[k for k,v in wv.items() if abs(v)<EPS]
    print('tight wall-vertex constraints   : %d'%len(tightwall))
    gaps=[]; contacts={}
    for i,j in itertools.combinations(range(N),2):
        best=None; tight=[]
        for (o,q) in ((i,j),(j,i)):
            for m in range(4):
                G=branchG(o,m,q)
                if best is None or G>best: best=G
                if abs(G)<EPS: tight.append((o,m,q))
        gaps.append((float(best),i,j))
        if abs(best)<EPS: contacts[(i,j)]=tight
    gaps.sort()
    print('exact min pair separation margin: ', mp.nstr(mpf(gaps[0][0]),8))
    print('number of contact pairs         : %d'%len(contacts))
    print('smallest NON-contact pair gaps  :', [(round(g,7),i,j) for g,i,j in gaps if g>1e-30][:5])
    print('contact pairs and tight branches:')
    for (i,j),t in sorted(contacts.items()): print('   %2d-%-2d %s'%(i,j,t))
    # cross-check with atoms.py float machinery
    z=z_float()
    print('float admissibility margin (atoms.py, independent code path): %.3e'%admissible_margin(z,N))
    # Theorem 5 check
    wmax=max(abs(np.cos(z[3*i+2]))+abs(np.sin(z[3*i+2])) for i in range(N))
    print('Theorem 5: max_i w(theta_i) = %.10f ; 5/wmax = %.10f ; U = %.10f ; OK=%s'
          %(wmax,5/wmax,z[idx_L(N)],5/wmax<=z[idx_L(N)]+1e-12))
    tilts=sorted(min(abs(float(TH[i])%(np.pi/2)), np.pi/2-abs(float(TH[i])%(np.pi/2))) for i in range(N))
    print('tilts from axis-parallel (deg, sorted):', [round(t*180/np.pi,4) for t in tilts])
    np.save('/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/nb_z.npy', z)
