"""FLOAT comparison of e3 rim siblings (tied tbnb nodes) with the SEMI-Burns pocket chart.
For each exact-verified family member of a sibling (e3 conf_*.jsonl), assign its squares to the node's class slots
(D4 images at side T, as in e3_verify_conf), map the class box of every pocket square back to the Burns F2 frame and
compute the radii the chart needs to contain that box: r_p(needed) over the rigid rows (slides use their slots),
the relative block-angle spread, the frame-angle range, and whether every pocket square sits in an n=1 class."""
import sys, json, math, ast, numpy as np
from fractions import Fraction as F
from gauge import pocket_spec, gauge, REF, UU, VV
from chart import d4, wrap90
T=4.675530093604551; THI=0.41422
E3='/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim/'
def img(g,x,y,th):
    for _ in range(g%4): x,y,th=T-y,x,th
    if g>=4: x,y,th=y,x,-th
    return x,y,th
def inv_img(g,x,y,th):
    if g>=4: x,y,th=y,x,-th
    for _ in range(g%4): x,y,th=y,T-x,th
    return x,y,th
def canon(th):
    tau=math.degrees(th)%90.0
    return tau
def load_nodes(fn):
    N={}
    for l in open(fn):
        d=json.loads(l)
        if d['kind']=='node' and d['node'].get('classes'): N[d['node']['id']]=d['node']['classes']
    return N
def assign(P,L,cls):
    """P actual (x,y,theta) at side L -> list of (class idx, g) per square via bipartite matching (float, tol 1e-9)"""
    slots=[k for k,c in enumerate(cls) for _ in range(c['n'])]
    adm=[]
    for (x,y,th) in P:
        xs,ys=x*T/L,y*T/L; a=[]
        for k,c in enumerate(cls):
            b=[float(F(v)) for v in c['box']]; t0=c['k0']/6000; t1=min(c['k1']/6000,THI)
            for g in range(8):
                u,v,tg=img(g,xs,ys,th); tau=canon(tg)
                if tau>45.0000001: continue
                t=math.tan(math.radians(tau)/2)
                if b[0]-1e-9<=u<=b[1]+1e-9 and b[2]-1e-9<=v<=b[3]+1e-9 and t0-1e-9<=t<=t1+1e-9: a.append((k,g)); break
        adm.append(a)
    # matching squares -> slots
    match={}
    def aug(i,seen):
        for (k,g) in adm[i]:
            for s,kk in enumerate(slots):
                if kk!=k or s in seen: continue
                seen.add(s)
                if s not in match or aug(match[s][0],seen): match[s]=(i,g); return True
        return False
    for i in range(len(P)):
        if not aug(i,set()): return None
    res=[None]*len(P)
    for s,(i,g) in match.items(): res[i]=(slots[s],g)
    return res
def needed(P,L,cls,spec):
    lam,gB,m,beta,pv,av=gauge(P,L,spec,0.05,math.radians(2))
    A=assign(P,L,cls)
    if A is None: return None
    out=dict(rp=0.0,tied=False,blk=[],frame=0.0,gauge=lam)
    for i,q in enumerate(spec['core']):
        j=m[i]; k,g=A[j]; c=cls[k]
        if c['n']>1: out['tied']=True
        b=[float(F(v)) for v in c['box']]
        tau0=math.degrees(2*math.atan(c['k0']/6000)); tau1=math.degrees(2*math.atan(min(c['k1']/6000,THI)))
        # member canonical angle to fix the branch of the inverse image
        _,_,thg=img(g,P[j][0],P[j][1],P[j][2])
        worst=0.0
        for u in (b[0],b[1]):
            for v in (b[2],b[3]):
                x,y,_=inv_img(g,u,v,0.0)
                pt=np.array([[x*L/T,y*L/T,0.0]]); pb=d4(pt,L,gB)[0,:2]; d=pb-REF[q,:2]
                for (a,lo,hi) in spec['rows'][q]:
                    t=a@d; worst=max(worst,lo-t,t-hi)
        out['rp']=max(out['rp'],worst)
        # angle range: actual theta = +-tau (reflection flips), then gB maps (reflection flips again)
        sgn=(-1 if g>=4 else 1)*(-1 if gB in (1,2,4,7) else 1)
        lo_,hi_=sorted([sgn*tau0,sgn*tau1])
        d0=wrap90(math.radians(lo_)-REF[q,2]); d1=d0+math.radians(hi_-lo_)
        if q in spec['block']: out['blk'].append((d0,d1))
        else: out['frame']=max(out['frame'],abs(d0),abs(d1))
    lo=min(a for a,b in out['blk']); hi=max(b for a,b in out['blk'])
    out['ra_rel']=math.degrees(hi-lo)/2; out['beta_mid']=math.degrees(hi+lo)/2; out['frame']=math.degrees(out['frame'])
    return out
if __name__=='__main__':
    spec=pocket_spec(beta=(math.radians(-10),math.radians(3)))
    for tag,cf,ev,idf in [('f10c4 r.0.4','conf_f10c4.jsonl','e2e/e3_f10c4/events.jsonl','ids_f10c4.txt'),
                          ('f11c3 r.1','conf_f11c3r1.jsonl','e2e/e3_f11c3r1/events.jsonl','ids_f11c3r1.txt')]:
        N=load_nodes(E3+ev); ids=set(l.split()[0] for l in open(E3+'runs/'+idf) if l.strip())
        rows=[]
        for l in open(E3+'runs/'+cf):
            d=json.loads(l); sq=d['squares']; sq=ast.literal_eval(sq) if isinstance(sq,str) else sq
            L=float(F(d['L'])); P=[(float(F(s[0])),float(F(s[1])),math.atan2(float(F(s[3])),float(F(s[2])))) for s in sq]
            cls=N.get(d['id'])
            if cls is None: continue
            r=needed(P,L,cls,spec)
            if r: rows.append((L-T,r['rp'],r['ra_rel'],r['frame'],r['tied'],r['beta_mid'],r['gauge'],d['id'] in ids))
        rows.sort()
        print(tag,'members with node:',len(rows),' (rim-sibling ids:',sum(r[7] for r in rows),')')
        for lo,hi in [(0,0.0025),(0.0025,0.005),(0.005,0.01),(0.01,0.03)]:
            S=[r for r in rows if lo<=r[0]<hi]
            if not S: continue
            A=np.array([[r[1],r[2],r[3]] for r in S])
            print('  L-T in [%.4f,%.4f): n=%d tied-pocket=%d  needed r_p med %.3f max %.3f | rel block ang med %.2f max %.2f deg | frame ang max %.2f | beta_mid [%.1f,%.1f]'%(
                lo,hi,len(S),sum(r[4] for r in S),np.median(A[:,0]),A[:,0].max(),np.median(A[:,1]),A[:,1].max(),A[:,2].max(),min(r[5] for r in S),max(r[5] for r in S)))
