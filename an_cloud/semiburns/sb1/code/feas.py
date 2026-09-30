"""Independent FLOAT check (different formulation from nlp.py): at FIXED side L, minimise an overlap penalty
E = sum_pairs max(0, penetration)^2 + containment^2 + chart-row violations^2 over poses + beta (L-BFGS-B, analytic
gradient, penetration = min over the 4 face normals of (h_A + h_B - |n.Delta|)). E ~ 0 means a packing of side L in the
chart ball exists (then verified by the float SAT test). usage: feas.py TAG L rp ra b0 b1 nstarts seed [raf]"""
import sys, json, math, time, numpy as np
from scipy.optimize import minimize
from charts import slide, REF
from nlp import check, N
from explore import relabel, project
IB=3*N
def H(p):  return 0.5*(np.abs(np.cos(p))+np.abs(np.sin(p)))
def dH(p): return 0.5*(-np.sign(np.cos(p))*np.sin(p)+np.sign(np.sin(p))*np.cos(p))
I,J=np.triu_indices(N,1)
def energy(v,L,rows):
    X=v[:IB].reshape(N,3); beta=v[IB]; g=np.zeros_like(v); G=g[:IB].reshape(N,3)
    x,y,t=X[:,0],X[:,1],X[:,2]; E=0.0
    # containment
    h=H(t); dh=dH(t)
    for c,sgn,off in ((0,1,0),(1,1,0),(0,-1,1),(1,-1,1)):
        val=(h-(X[:,c] if sgn==1 else L-X[:,c])); m=val>0
        E+=np.sum(val[m]**2)
        G[m,c]+=-2*val[m]*sgn; G[m,2]+=2*val[m]*dh[m]
    # pairs (only near ones)
    dx=x[J]-x[I]; dy=y[J]-y[I]; near=(dx*dx+dy*dy)<2.0
    ii,jj,dx,dy=I[near],J[near],dx[near],dy[near]
    best=np.full(len(ii),np.inf); arg=np.zeros(len(ii),int)
    cand=[]
    for k,(own,off) in enumerate(((0,0.0),(0,np.pi/2),(1,0.0),(1,np.pi/2))):
        psi=(t[ii] if own==0 else t[jj])+off; other=(t[jj] if own==0 else t[ii])
        nd=np.cos(psi)*dx+np.sin(psi)*dy
        pen=0.5+H(other-psi)-np.abs(nd)
        cand.append((psi,other,nd,pen)); m=pen<best; best[m]=pen[m]; arg[m]=k
    act=best>0
    E+=np.sum(best[act]**2)
    for k in range(4):
        m=act&(arg==k)
        if not m.any(): continue
        psi,other,nd,pen=(a[m] for a in cand[k]); w=2*pen; s=np.sign(nd); a_=ii[m]; b_=jj[m]
        n0,n1=np.cos(psi),np.sin(psi); dxm,dym=dx[m],dy[m]
        # d pen / d zB = -s n ; d pen / d zA = +s n
        np.add.at(G[:,0],b_,-w*s*n0); np.add.at(G[:,1],b_,-w*s*n1)
        np.add.at(G[:,0],a_, w*s*n0); np.add.at(G[:,1],a_, w*s*n1)
        own_idx=a_ if k<2 else b_; oth_idx=b_ if k<2 else a_
        # d pen/d theta_other = H'(other-psi); d pen/d theta_own = -H'(other-psi) - s*(n'.Delta)
        dpsi=-dH(other-psi)-s*(-np.sin(psi)*dxm+np.cos(psi)*dym)
        np.add.at(G[:,2],oth_idx,w*dH(other-psi)); np.add.at(G[:,2],own_idx,w*dpsi)
    # chart rows
    for (sq,a,cb,lo,hi) in rows:
        d=X[sq]-REF[sq]; tt=a@d+cb*beta
        if tt<lo: E+=(lo-tt)**2; G[sq]+=-2*(lo-tt)*a; g[IB]+=-2*(lo-tt)*cb
        elif tt>hi: E+=(tt-hi)**2; G[sq]+=2*(tt-hi)*a; g[IB]+=2*(tt-hi)*cb
    return E,g
if __name__=='__main__':
    tag=sys.argv[1]; L=float(sys.argv[2]); rp=float(sys.argv[3]); ra=math.radians(float(sys.argv[4])); b0,b1=math.radians(float(sys.argv[5])),math.radians(float(sys.argv[6]))
    ns=int(sys.argv[7]); seed=int(sys.argv[8]); raf=math.radians(float(sys.argv[9])) if len(sys.argv)>9 else None
    chart=slide(rp,ra,beta=(b0,b1),raf=raf); rng=np.random.default_rng(seed)
    import os
    fam=json.load(open('../data/family.json'))+[a for a in json.load(open('../data/atlas_all.json')) if a['L']<4.6905]
    if os.environ.get('SB1_FEAS_FILTER'): fam=[f for f in fam if f['name'].startswith(os.environ['SB1_FEAS_FILTER'])]
    nz=float(os.environ.get('SB1_FEAS_NOISE','1'))
    from charts import POCKET
    t0=time.process_time(); bestE=np.inf; nfeas=0; out=open('../runs/%s.jsonl'%tag,'a')
    for k in range(ns):
        f=fam[rng.integers(len(fam))]; Q,_=relabel(np.array(f['P']),f['L'],POCKET)
        Q=Q+nz*np.c_[rng.normal(0,0.05,(N,2)),rng.normal(0,math.radians(3),N)]
        Q[:,:2]*=L/max(f['L'],L)
        Qp,b=project(Q,chart); v0=np.r_[Qp.ravel(),b]
        bnds=[(None,None)]*(IB)+[(b0,b1)]
        r=minimize(energy,v0,args=(L,chart.rows),jac=True,method='L-BFGS-B',bounds=bnds,options=dict(maxiter=3000,ftol=1e-20,gtol=1e-14))
        E=r.fun; X=r.x[:IB].reshape(N,3); ok=check(X,L,tol=1e-7)[0] and chart.inside(X,r.x[IB])<1e-7
        nfeas+=ok; bestE=min(bestE,E)
        out.write(json.dumps(dict(k=k,start=f['name'][:30],E=E,ok=bool(ok),L=L))+'\n')
    print('%s L-U=%.4e rp=%.3f ra=%.2f beta=[%.1f,%.1f] raf=%s starts=%d feasible=%d minE=%.3e cpu=%.0fs'%(tag,L-4.675530093604551,rp,math.degrees(ra),math.degrees(b0),math.degrees(b1),sys.argv[9] if raf else '-',ns,nfeas,bestE,time.process_time()-t0),flush=True)
