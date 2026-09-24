# DISCOVERY ONLY (not evidence): exact simplex for the fixed-frame translational LP
# at the common E1V/witness frames with all pairs of reference gap < 1/100.
# Replay: python teams/team-b/runs/20260924-07/iface/discovery/disc1_fixed_frame_lp.py
import json,os,sys
from fractions import Fraction as F
from itertools import combinations
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lp_simplex_discovery import simplex_max
HERE=os.path.dirname(os.path.abspath(__file__));T=os.path.join(HERE,'..','inputs')
def load(p):
    d=json.load(open(p))
    return F(d['L']),[(F(s['x']),F(s['y']),F(s['cos']),F(s['sin'])) for s in d['squares']]
Le,E=load(os.path.join(T,'e1v.json'));Lw,W=load(os.path.join(T,'WITNESS_SIMPLE.json'))
print('angles equal:',all(a[2:]==b[2:] for a,b in zip(E,W)))
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def h(n,u):return (abs(dot(n,u))+abs(dot(n,(-u[1],u[0]))))/2
def verts(x,y,c,s):
    return [(x+(a*c-b*s)/2,y+(a*s+b*c)/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def axes(Si,Sj):
    out=[]
    for (c,s) in [(Si[2],Si[3]),(-Si[3],Si[2]),(Sj[2],Sj[3]),(-Sj[3],Sj[2])]:
        for sg in (1,-1): out.append((sg*c,sg*s))
    return out
def sep(n,Si,Sj):
    ui=(Si[2],Si[3]);uj=(Sj[2],Sj[3])
    return dot(n,(Sj[0]-Si[0],Sj[1]-Si[1]))-h(n,ui)-h(n,uj)
pairs=[]
for i,j in combinations(range(17),2):
    best=max(axes(E[i],E[j]),key=lambda n:sep(n,E[i],E[j]))
    bw=max(axes(W[i],W[j]),key=lambda n:sep(n,W[i],W[j]))
    if sep(best,E[i],E[j])<F(1,100) or sep(bw,W[i],W[j])<F(1,100):
        pairs.append((i,j,best))
print(len(pairs),[(i,j) for i,j,_ in pairs])
S=E
n=17
nv=4*n+len(pairs)
A=[[F(0)]*nv for _ in range(2*n+1)]
b=[F(0)]*nv
for i in range(n):
    hi=h((F(1),F(0)),(S[i][2],S[i][3]))
    A[2*i][4*i]+=1;A[2*i][4*i+1]-=1;A[2*i+1][4*i+2]+=1;A[2*i+1][4*i+3]-=1
    A[2*n][4*i+1]+=1;A[2*n][4*i+3]+=1
    for k in range(4): b[4*i+k]=hi
for k,(i,j,nn) in enumerate(pairs):
    col=4*n+k
    A[2*j][col]+=nn[0];A[2*j+1][col]+=nn[1];A[2*i][col]-=nn[0];A[2*i+1][col]-=nn[1]
    b[col]=h(nn,(S[i][2],S[i][3]))+h(nn,(S[j][2],S[j][3]))
rhs=[F(0)]*(2*n)+[F(1)]
w,val=simplex_max(A,rhs,b)
print('Lambda =',float(val),' V=',float(Le),' witness L=',float(Lw), 'U~4.67553009360455')
for k,(i,j,nn) in enumerate(pairs):
    if w[4*n+k]: print('pair',(i,j),float(w[4*n+k]))
for i in range(n):
    for k,nm in enumerate('LRBT'):
        if w[4*i+k]: print('wall',i,nm,float(w[4*i+k]))
json.dump({'val':str(val),'w':[str(x) for x in w],'pairs':[[i,j,[str(nn[0]),str(nn[1])]] for i,j,nn in pairs]},open(os.path.join(HERE,'disc1_out.json'),'w',encoding='utf-8',newline=chr(10)))
