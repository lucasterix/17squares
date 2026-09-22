import json, itertools
from mpmath import mp, mpf
mp.dps=60
D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
L=mpf(D['L'])
S=[dict(i=s['i'],x=mpf(s['x']),y=mpf(s['y']),c=mpf(s['cos']),s=mpf(s['sin'])) for s in D['squares']]
N=17; NV=3*N+1; iL=3*N
EPS=mpf(10)**(-40)
E=[(1,1),(-1,1),(-1,-1),(1,-1)]
def rel(q,k):
    Q=S[q]; c,s=Q['c'],Q['s']; e1,e2=E[k]
    return ((e1*c - e2*s)/2, (e1*s + e2*c)/2)
def vert(q,k):
    r=rel(q,k); return (S[q]['x']+r[0], S[q]['y']+r[1])
def normal(o,m):
    c,s=S[o]['c'],S[o]['s']; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def J(v): return (-v[1], v[0])

WALLS={'x>=0':0,'y>=0':1,'x<=L':2,'y<=L':3}
def wallg(q,w,k):
    r=rel(q,k); P=vert(q,k)
    if w=='x>=0': return P[0]
    if w=='y>=0': return P[1]
    if w=='x<=L': return L-P[0]
    if w=='y<=L': return L-P[1]
def wallgrad(q,w,k):
    g=[mpf(0)]*NV; r=rel(q,k)
    if w=='x>=0': g[3*q]=mpf(1); g[3*q+2]=-r[1]
    elif w=='y>=0': g[3*q+1]=mpf(1); g[3*q+2]=r[0]
    elif w=='x<=L': g[3*q]=mpf(-1); g[3*q+2]=r[1]; g[iL]=mpf(1)
    elif w=='y<=L': g[3*q+1]=mpf(-1); g[3*q+2]=-r[0]; g[iL]=mpf(1)
    return g
def wallhess(q,w,k):
    # only theta_q,theta_q entry = -n.(P-a) with n the inward normal
    r=rel(q,k); n={'x>=0':(1,0),'y>=0':(0,1),'x<=L':(-1,0),'y<=L':(0,-1)}[w]
    val=-(n[0]*r[0]+n[1]*r[1])
    return {(3*q+2,3*q+2):val}
def pairg(o,m,q,k):
    n=normal(o,m); P=vert(q,k)
    return n[0]*(P[0]-S[o]['x'])+n[1]*(P[1]-S[o]['y'])-mpf(1)/2
def pairgrad(o,m,q,k):
    g=[mpf(0)]*NV; n=normal(o,m); P=vert(q,k); r=rel(q,k)
    g[3*q]+=n[0]; g[3*q+1]+=n[1]
    g[3*o]-=n[0]; g[3*o+1]-=n[1]
    Jr=J(r); g[3*q+2]+= n[0]*Jr[0]+n[1]*Jr[1]
    Jn=J(n); d=(P[0]-S[o]['x'],P[1]-S[o]['y'])
    g[3*o+2]+= Jn[0]*d[0]+Jn[1]*d[1]
    return g
def pairhess(o,m,q,k):
    n=normal(o,m); r=rel(q,k); P=vert(q,k)
    c=n[0]*r[0]+n[1]*r[1]
    gval=pairg(o,m,q,k)
    H={}
    to,tq=3*o+2,3*q+2
    H[(to,to)]=-(gval+mpf(1)/2)
    H[(tq,tq)]=-c
    H[(to,tq)]=c; H[(tq,to)]=c
    Jn=J(n)
    H[(to,3*q)]=Jn[0]; H[(3*q,to)]=Jn[0]
    H[(to,3*q+1)]=Jn[1]; H[(3*q+1,to)]=Jn[1]
    H[(to,3*o)]=-Jn[0]; H[(3*o,to)]=-Jn[0]
    H[(to,3*o+1)]=-Jn[1]; H[(3*o+1,to)]=-Jn[1]
    return H
def branchG(o,m,q): return min(pairg(o,m,q,k) for k in range(4))
