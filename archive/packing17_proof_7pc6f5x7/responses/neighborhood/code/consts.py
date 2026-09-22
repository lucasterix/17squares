"""Explicit constants for Theorem 3a at the 17-square candidate."""
import json, itertools, numpy as np, sys
sys.path.insert(0,'/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/neighborhood/code')
from mpmath import mp, mpf
mp.dps=60
D=json.load(open('/Users/lucas/Documents/ChatGPT/maths/candidate_data.json'))
N=17; NV=3*N+1; iL=3*N
L=mpf(D['L']); X=[mpf(s['x']) for s in D['squares']]; Y=[mpf(s['y']) for s in D['squares']]
Cc=[mpf(s['cos']) for s in D['squares']]; Ss=[mpf(s['sin']) for s in D['squares']]
EK=[(1,1),(-1,1),(-1,-1),(1,-1)]
def rel(q,k):
    e1,e2=EK[k]; c,s=Cc[q],Ss[q]; return ((e1*c-e2*s)/2,(e1*s+e2*c)/2)
def vert(q,k):
    r=rel(q,k); return (X[q]+r[0],Y[q]+r[1])
def normal(o,m):
    c,s=Cc[o],Ss[o]; return [(c,s),(-s,c),(-c,-s),(s,-c)][m]
def pg(o,m,q,k):
    n=normal(o,m); P=vert(q,k); return n[0]*(P[0]-X[o])+n[1]*(P[1]-Y[o])-mpf(1)/2
def branchG(o,m,q): return min(pg(o,m,q,k) for k in range(4))
EPS=mpf(10)**-40
contact=[]; noncontact_min=None; nontight_max=None
for i,j in itertools.combinations(range(N),2):
    Gs=[]
    for (o,q) in ((i,j),(j,i)):
        for m in range(4): Gs.append(((o,m,q),branchG(o,m,q)))
    best=max(g for _,g in Gs)
    if abs(best)<EPS:
        contact.append((i,j))
        nt=[g for _,g in Gs if abs(g)>=EPS]      # non-tight branches of a contact pair
        mx=max(nt)
        if nontight_max is None or mx>nontight_max: nontight_max=mx; nt_arg=(i,j)
    else:
        if noncontact_min is None or best<noncontact_min: noncontact_min=best; nc_arg=(i,j)
print('contact pairs                                   : %d'%len(contact))
print('m  = min over NON-contact pairs of the best branch margin = %s   (pair %s)'
      %(mp.nstr(noncontact_min,10), nc_arg))
print("m' = -max over CONTACT pairs of the best NON-TIGHT branch = %s   (pair %s)"
      %(mp.nstr(-nontight_max,10), nt_arg))
# diameter and Lipschitz bound (1-norm of atom gradients)
diam=max(float(((X[i]-X[j])**2+(Y[i]-Y[j])**2)**mpf('0.5')) for i in range(N) for j in range(N))
Lip_pair = 2*np.sqrt(2) + diam + np.sqrt(2)      # |dg/da_i|_1+|dg/da_j|_1 + |dg/dt_o| + |dg/dt_q|
Lip_wall = 1 + np.sqrt(2)/2 + 1
Lip=max(Lip_pair,Lip_wall)
print('max centre distance (diam)                      : %.6f'%diam)
print('Lip (1-norm bound on atom gradients)            : %.6f'%Lip)
M=1023.116224
a=M*Lip/2; b=3.311*M; c=-1.0
e_from_M=(-b+np.sqrt(b*b-4*a*c))/(2*a)
print('M (max certificate weight over 1024 selections) : %.6f'%M)
print('eps from M            : %.6e'%e_from_M)
print("eps from m  (non-contact pairs)  : %.6e"%(float(noncontact_min)/(2*Lip)))
print("eps from m' (non-tight branches) : %.6e"%(float(-nontight_max)/(2*Lip)))
eps=min(e_from_M, float(noncontact_min)/(2*Lip), float(-nontight_max)/(2*Lip), np.pi/8)
print('EPSILON (Theorem 3a at the candidate)           : %.6e'%eps)
