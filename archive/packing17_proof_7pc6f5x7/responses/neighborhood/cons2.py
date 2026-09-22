import numpy as np, itertools, json
E=np.array([[1,1],[-1,1],[-1,-1],[1,-1]],float)
def rel(th,k):
    c,s=np.cos(th),np.sin(th); e1,e2=E[k]
    return np.array([0.5*(e1*c-e2*s),0.5*(e1*s+e2*c)])
def vert(z,q,k): return z[3*q:3*q+2]+rel(z[3*q+2],k)
def nrm(th,m):
    c,s=np.cos(th),np.sin(th)
    return [np.array([c,s]),np.array([-s,c]),np.array([-c,-s]),np.array([s,-c])][m]
def gval(z,con):
    if con[0]=='W':
        _,q,w,k=con; P=vert(z,q,k); L=z[51]
        return {'x>=0':P[0],'y>=0':P[1],'x<=L':L-P[0],'y<=L':L-P[1]}[w]
    _,o,m,q,k=con; n=nrm(z[3*o+2],m); P=vert(z,q,k)
    return n@(P-z[3*o:3*o+2])-0.5
def ggrad(z,con):
    g=np.zeros(52)
    if con[0]=='W':
        _,q,w,k=con; r=rel(z[3*q+2],k)
        if w=='x>=0': g[3*q]=1; g[3*q+2]=-r[1]
        elif w=='y>=0': g[3*q+1]=1; g[3*q+2]=r[0]
        elif w=='x<=L': g[3*q]=-1; g[3*q+2]=r[1]; g[51]=1
        else: g[3*q+1]=-1; g[3*q+2]=-r[0]; g[51]=1
        return g
    _,o,m,q,k=con; n=nrm(z[3*o+2],m); P=vert(z,q,k); r=rel(z[3*q+2],k)
    g[3*q:3*q+2]+=n; g[3*o:3*o+2]-=n
    g[3*q+2]+= n@np.array([-r[1],r[0]])
    Jn=np.array([-n[1],n[0]]); g[3*o+2]+= Jn@(P-z[3*o:3*o+2])
    return g
def ghess(z,con):
    H=np.zeros((52,52))
    if con[0]=='W':
        _,q,w,k=con; r=rel(z[3*q+2],k)
        nw={'x>=0':np.array([1.,0]),'y>=0':np.array([0,1.]),'x<=L':np.array([-1.,0]),'y<=L':np.array([0,-1.])}[w]
        H[3*q+2,3*q+2]=-nw@r; return H
    _,o,m,q,k=con; n=nrm(z[3*o+2],m); r=rel(z[3*q+2],k); P=vert(z,q,k)
    c=n@r; to,tq=3*o+2,3*q+2; Jn=np.array([-n[1],n[0]])
    H[to,to]=-(gval(z,con)+0.5); H[tq,tq]=-c; H[to,tq]=c; H[tq,to]=c
    H[to,3*q]=Jn[0]; H[3*q,to]=Jn[0]; H[to,3*q+1]=Jn[1]; H[3*q+1,to]=Jn[1]
    H[to,3*o]=-Jn[0]; H[3*o,to]=-Jn[0]; H[to,3*o+1]=-Jn[1]; H[3*o+1,to]=-Jn[1]
    return H
