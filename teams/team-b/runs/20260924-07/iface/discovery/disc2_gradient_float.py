# DISCOVERY ONLY (floats): torque residual gradient and loss estimates
import json,os,math
from fractions import Fraction as F
HERE=os.path.dirname(os.path.abspath(__file__));T=os.path.join(HERE,'..','inputs')
d=json.load(open(os.path.join(HERE,'disc1_out.json')))
w=[F(x) for x in d['w']];pairs=d['pairs']
def load(p):
    dd=json.load(open(p))
    return [(float(F(s['x'])),float(F(s['y'])),math.atan2(float(F(s['sin'])),float(F(s['cos'])))) for s in dd['squares']]
E=load(os.path.join(T,'e1v.json'));W=load(os.path.join(T,'WITNESS_SIMPLE.json'))
n=17
lam={};
for k,(i,j,nn) in enumerate(pairs):
    if w[4*n+k]: lam[(i,j)]=(float(w[4*n+k]),(float(F(nn[0])),float(F(nn[1]))))
th=[s[2] for s in E]
def owner(i,j,nn):
    # which square's frame is nn a side normal of
    for m in (i,j):
        a=th[m]
        for q in range(4):
            v=(math.cos(a+q*math.pi/2),math.sin(a+q*math.pi/2))
            if abs(v[0]-nn[0])<1e-12 and abs(v[1]-nn[1])<1e-12: return m,q
    raise Exception
for (i,j),(l,nn) in lam.items():
    m,q=owner(i,j,nn);print((i,j),'lam %.4f'%l,'owner',m,'rel.angle deg %.3f'%math.degrees((th[j]-th[i])%(math.pi/2)))
def Psi(eps,C):
    tot=0
    for (i,j),(l,nn) in lam.items():
        m,q=owner(i,j,nn)
        a=th[m]+eps[m]+q*math.pi/2
        nv=(math.cos(a),math.sin(a))
        o=j if m==i else i
        dl=th[o]+eps[o]-a
        s=0.5+(abs(math.cos(dl))+abs(math.sin(dl)))/2
        dd=(C[j][0]-C[i][0],C[j][1]-C[i][1])
        tot+=l*(s-((nv[0]-nn[0])*dd[0]+(nv[1]-nn[1])*dd[1]))
    for i in range(n):
        hh=(abs(math.cos(th[i]+eps[i]))+abs(math.sin(th[i]+eps[i])))/2
        tot+=float(sum(w[4*i+k] for k in range(4)))*hh
    return tot
for name,C in [('E1V',E),('witness',W)]:
    base=Psi([0]*n,C);g=[]
    for m in range(n):
        e=[0]*n;e[m]=1e-7;g.append((Psi(e,C)-base)/1e-7)
    print(name,'Psi0=%.12f'%base,'grad',['%d:%.4f'%(m,x) for m,x in enumerate(g) if abs(x)>1e-9],'sum|g|=%.4f'%sum(abs(x) for x in g))
