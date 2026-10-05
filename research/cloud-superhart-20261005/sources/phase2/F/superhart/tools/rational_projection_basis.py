"""Exakte rationale Projektionsbasen; die ersten vier behalten alte Semantik."""
import numpy as np,numba as nb
ZV=np.asarray([[1,0],[0,1],[1,1],[1,-1],[2,1],[2,-1],[1,2],[1,-2],[3,1],[3,-1],[1,3],[1,-3],[3,2],[3,-2],[2,3],[2,-3],[5,6],[5,-6],[6,5],[6,-5],[64,77],[64,-77],[77,64],[77,-64]],np.int64)
WV=np.asarray([[0,1],[1,0],[1,-1],[1,1]]+[[-q,p] for p,q in ZV[4:]],np.int64)
def box_project(b,v):
    return [sum(int(v[k])*b[k][int(v[k]<0)] for k in range(2)),sum(int(v[k])*b[k][int(v[k]>=0)] for k in range(2))]
def project(b,k):return box_project(b,ZV[k])
def wproject(b,k):return box_project(b,WV[k])
def components(nx,ny,k):
    p,q=map(int,ZV[k]);r,s=map(int,WV[k]);det=p*s-q*r;assert det
    return [(s*x-r*y)/det for x,y in zip(nx,ny)],[(-q*x+p*y)/det for x,y in zip(nx,ny)]
@nb.njit(cache=True)
def projected(b,k):
    p,q=ZV[k];return p*b[0,int(p<0)]+q*b[1,int(q<0)],p*b[0,int(p>=0)]+q*b[1,int(q>=0)]
@nb.njit(cache=True)
def wprojected(b,k):
    p,q=WV[k];return p*b[0,int(p<0)]+q*b[1,int(q<0)],p*b[0,int(p>=0)]+q*b[1,int(q>=0)]
