import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
from fractions import Fraction as F
import json,time,hashlib,importlib.util,resource
import numpy as np
from scipy.optimize import linprog
P=Path(__file__).resolve().parent
src=P.parent/'physical-filter/vendor/wave1_checker.py'
sp=importlib.util.spec_from_file_location('intervals',src);old=importlib.util.module_from_spec(sp);sp.loader.exec_module(old)
I,trig,dot,J=old.I,old.trig,old.dot,old.J

def theta_factor(t):
    a,b=t.lo,t.hi
    mn=0 if a<=0<=b else min(a*a,b*b)
    mx=max(a*a,b*b)
    return I(2/(1+mx),2/(1+mn))

def geometry(variables,L):
    n=len(variables)//3;poses=[];walls=[];pairs=[]
    for i in range(n):
        x,y,t=variables[3*i:3*i+3];c,s=trig(t);u,v=(c,s),(-s,c)
        verts=[tuple((a*u[h]+b*v[h])*F(1,2) for h in (0,1)) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        poses.append(((x,y),(u,v,(-c,-s),(s,-c)),verts,theta_factor(t)))
        for k,w in enumerate(verts):
            for ax in (0,1):
                for right in (False,True):
                    sg=-1 if right else 1;g=sg*((x,y)[ax]+w[ax])+(L if right else 0)
                    grad={3*i+ax:I(sg),3*i+2:sg*J(w)[ax]*theta_factor(t)}
                    walls.append((['wall',i,k,ax,int(right)],g,grad))
    for i in range(n):
        for j in range(i+1,n):
            pieces=[]
            for a,b in [(i,j),(j,i)]:
                ca,_,vv,fa=poses[a];cb,nn,_,fb=poses[b];d=(ca[0]-cb[0],ca[1]-cb[1])
                for edge,nrm in enumerate(nn):
                    rr=[]
                    for k,w in enumerate(vv):
                        r=(d[0]+w[0],d[1]+w[1]);g=dot(nrm,r)-F(1,2)
                        grad={3*a:nrm[0],3*a+1:nrm[1],3*b:-nrm[0],3*b+1:-nrm[1],3*a+2:dot(nrm,J(w))*fa,3*b+2:dot(J(nrm),r)*fb}
                        rr.append((['pair',a,b,edge,k],g,grad))
                    pieces.append(rr)
            pairs.append(pieces)
    return walls,pairs

def build(case):
    vv=[]
    for _,box,t in case['members']:vv.extend([I(*box[:2]),I(*box[2:]),I(*t)])
    mid=[(z.lo+z.hi)/2 for z in vv];rad=[(z.hi-z.lo)/2 for z in vv]
    walls,pairs=geometry(vv,F(case['L']));wm,pm=geometry([I(z) for z in mid],F(case['L']))
    point={tuple(d):(g,gr) for d,g,gr in wm}
    for p in pm:
        for piece in p:
            for d,g,gr in piece:point[tuple(d)]=(g,gr)
    chosen=walls[:];stats={'forced_pairs':0,'ambiguous_pairs':0,'uniformly_separated_pairs':0,'impossible_pairs':0}
    for pair in pairs:
        poss=[pc for pc in pair if all(g.hi>=0 for _,g,_ in pc)]
        if not poss:stats['impossible_pairs']+=1
        elif any(all(g.lo>=0 for _,g,_ in pc) for pc in poss):stats['uniformly_separated_pairs']+=1
        elif len(poss)==1:stats['forced_pairs']+=1;chosen+=poss[0]
        else:stats['ambiguous_pairs']+=1
    rows=[]
    for d,g,grad in chosen:
        g0,_=point[tuple(d)];assert g0.lo==g0.hi
        coeff=[F(0)]*len(vv);rem=F(0)
        for k,z in grad.items():
            avg=(z.lo+z.hi)/2;rr=(z.hi-z.lo)/2
            coeff[k]=-avg*rad[k];rem+=rr*rad[k]
        rows.append((d,coeff,g0.lo+rem))
    return rows,stats

def verify(rows,y):
    assert len(rows)==len(y) and all(z>=0 for z in y)
    nv=len(rows[0][1]);c=[sum((y[r]*rows[r][1][k] for r in range(len(rows))),F(0)) for k in range(nv)]
    b=sum((z*row[2] for z,row in zip(y,rows)),F(0));margin=-sum(map(abs,c),F(0))-b
    return margin>0,margin

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(120,125));start=time.process_time()
    ids=['transit360_wide','basin0_primary','basin1_primary','coarse17_full_classes']
    cases=[c for c in json.loads((P.parent/'joint-geometry/FAMILY.json').read_text()) if c['id'] in ids]
    (P/'FREEZE.json').write_text(json.dumps({'cases':cases,'sources':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [P/'produce.py',P/'TASK.md',src,P.parent/'joint-geometry/FAMILY.json']}},indent=2)+'\n')
    out=[]
    for case in cases:
        t=time.process_time();rows,stats=build(case);nv=len(rows[0][1]);a=np.array([[float(z) for z in row[1]]+[-1.] for row in rows]);b=np.array([float(row[2]) for row in rows])
        ans=linprog([0.]*nv+[1.],A_ub=a,b_ub=b,bounds=[(-1,1)]*nv+[(0,None)],method='highs',options={'threads':1})
        r={'id':case['id'],'status':'OPEN','rows':len(rows),'stats':stats,'lp_status':int(ans.status),'phase1_slack':float(ans.fun) if ans.success else None}
        if ans.success and ans.fun>1e-10:
            y=[F(max(0.,-float(z))).limit_denominator(10**9) for z in ans.ineqlin.marginals];ok,margin=verify(rows,y)
            if ok:r.update(status='EMPTY',y=list(map(str,y)),margin=str(margin))
            else:r['failed_margin']=str(margin)
        r['cpu_s']=time.process_time()-t;out.append(r);print(json.dumps({k:v for k,v in r.items() if k!='y'}),flush=True)
    (P/'RESULT.json').write_text(json.dumps({'results':out,'cpu_s':time.process_time()-start,'global_bound_claimed':False},indent=2)+'\n')
if __name__=='__main__':main()
