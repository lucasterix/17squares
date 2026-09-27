import os
os.environ['OMP_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
from fractions import Fraction as F
import itertools,json,time,hashlib,sys,resource,importlib.util
import numpy as np
from scipy.optimize import linprog

ROOT=Path(__file__).resolve().parent/'arity15'
END=ROOT.parents[2]/'wave1-20260927/endgame'
spec=importlib.util.spec_from_file_location('reference_loader',END/'inclusion.py')
refmodule=importlib.util.module_from_spec(spec);spec.loader.exec_module(refmodule)
L=F(187,40);A=F(4143,10000);STEP=(L-1)/6

def cs(t):return ((1-t*t)/(1+t*t),2*t/(1+t*t))
def axes(t):
    c,s=cs(t);return [(c,s),(-s,c)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def support(t,n):return sum(abs(dot(a,n)) for a in axes(t))/2
def margins(family,subset,points):
    vals=[]
    for i,p in zip(subset,points):
        q=family[i];t=F(q['t']);c,s=cs(t);rad=(abs(c)+abs(s))/2
        b=list(map(F,q['box']));vals += [p[0]-max(b[0],rad),min(b[1],L-rad)-p[0],p[1]-max(b[2],rad),min(b[3],L-rad)-p[1]]
    for a,b in itertools.combinations(range(len(subset)),2):
        ta,tb=F(family[subset[a]]['t']),F(family[subset[b]]['t']);d=[points[b][k]-points[a][k] for k in range(2)]
        vals.append(max(abs(dot(d,n))-support(ta,n)-support(tb,n) for n in axes(ta)+axes(tb)))
    return min(vals)

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(850,860));start=time.process_time();wall=time.perf_counter()
    ref,U=refmodule.load_reference();um=(U.a+U.b)/2;family=[]
    for i in range(17):
        t=(ref[i]['t'].a+ref[i]['t'].b)/2
        if t>F(42,100):t=(t-1)/(t+1)
        t=F(round(t*(1<<30)),1<<30)
        mids=[(ref[i][k].a+ref[i][k].b)/2 for k in ['x','y']]
        ij=[min(5,max(0,int((z-F(1,2))*6/(um-1)))) for z in mids]
        tile=ij[0]+6*ij[1];angle=min(3,max(0,int((t+A)/(A/2))))
        box=[F(1,2)+ij[0]*STEP,F(1,2)+(ij[0]+1)*STEP,F(1,2)+ij[1]*STEP,F(1,2)+(ij[1]+1)*STEP]
        family.append({'id':i,'tile':tile,'angle_class':angle,'literal':tile+36*angle,'t':str(t),'box':list(map(str,box)), 'seed':list(map(str,[F(1,2)+(z-F(1,2))*(L-1)/(um-1) for z in mids]))})
    if len({q['tile'] for q in family})!=17:raise ValueError('Repeated tile')
    frozen={'L':str(L),'grid':6,'angle_edges':list(map(str,[-A,-A/2,F(0),A/2,A])),'family':family,'subsets':[list(s) for s in itertools.combinations(range(17),15)],'statement':'Discrete17-parent assignment, not a common packing'}
    payload=json.dumps(frozen,sort_keys=True).encode();(ROOT/'FAMILY.json').write_bytes(payload+b'\n');(ROOT/'FAMILY.sha256').write_text(hashlib.sha256(payload+b'\n').hexdigest()+'\n')
    rows=[]
    with (ROOT/'witnesses.jsonl').open('w') as out:
        for count,subset in enumerate(frozen['subsets']):
            n=len(subset); mat=[];rhs=[]
            for j,i in enumerate(subset):
                q=family[i];t=F(q['t']);c,s=cs(t);rad=(abs(c)+abs(s))/2;box=list(map(F,q['box']))
                for k in range(2):
                    lo=max(rad,box[2*k]);hi=min(L-rad,box[2*k+1]);v=[F(0)]*(2*n+1);v[2*j+k]=1;v[-1]=1;mat.append(v);rhs.append(hi)
                    v=[F(0)]*(2*n+1);v[2*j+k]=-1;v[-1]=1;mat.append(v);rhs.append(-lo)
            for a,b in itertools.combinations(range(n),2):
                ia,ib=subset[a],subset[b];ta,tb=F(family[ia]['t']),F(family[ib]['t']);pa=list(map(F,family[ia]['seed']));pb=list(map(F,family[ib]['seed']));d=[pb[k]-pa[k] for k in range(2)]
                options=[n for t in [ta,tb] for ax in axes(t) for n in [ax,tuple(-v for v in ax)]]
                normal=max(options,key=lambda v:dot(d,v)-support(ta,v)-support(tb,v));h=support(ta,normal)+support(tb,normal)
                v=[F(0)]*(2*n+1)
                for k in range(2):v[2*a+k]=normal[k];v[2*b+k]=-normal[k]
                v[-1]=1;mat.append(v);rhs.append(-h)
            ans=linprog([0]*(2*n)+[-1],A_ub=np.array(mat,dtype=float),b_ub=np.array(rhs,dtype=float),bounds=[(None,None)]*(2*n)+[(0,None)],method='highs',options={'threads':1})
            row={'subset':subset,'status':'OPEN','solver_status':int(ans.status)}
            if ans.success:
                for bits in [32,40,48]:
                    points=[[F(round(float(ans.x[2*j+k])*(1<<bits)),1<<bits) for k in range(2)] for j in range(n)]
                    margin=margins(family,subset,points)
                    if margin>=0:
                        row.update(status='EXACT_FEASIBLE',points=[[str(x) for x in p] for p in points],minimum_margin=str(margin));break
            rows.append(row);out.write(json.dumps(row)+'\n');out.flush()
            if count%200==0:print(count,row['status'],time.process_time()-start,flush=True)
    result={'subsets':len(rows),'exact_feasible':sum(r['status']=='EXACT_FEASIBLE' for r in rows),'open':sum(r['status']=='OPEN' for r in rows),'cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall,'L':str(L),'all_subsets_feasible':all(r['status']=='EXACT_FEASIBLE' for r in rows),'is_common_17_packing':False}
    (ROOT/'PRODUCTION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
