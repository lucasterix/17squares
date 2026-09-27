from arity15_produce import *
ROOT=Path(__file__).resolve().parent/'coverage-extension'

def search(family,subset):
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
    return row

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(850,860))
    start=time.process_time();wall=time.perf_counter()
    frozen=json.loads((ROOT.parent/'arity15/FAMILY.json').read_text());family=frozen['family']
    rows=[json.loads(x) for x in (ROOT.parent/'arity15/witnesses.jsonl').read_text().splitlines()]
    masks=[sum(1<<i for i in r['subset']) for r in rows if r['status']=='EXACT_FEASIBLE']
    newrows=[];history=[]
    def covered(subset):
        m=sum(1<<i for i in subset)
        return any(m&~b==0 for b in masks)
    with (ROOT/'witnesses.jsonl').open('w') as out:
        for k in range(14,0,-1):
            tested=found=0
            for subset in itertools.combinations(range(17),k):
                if covered(subset):continue
                row=search(family,subset);newrows.append(row);tested+=1
                if row['status']=='EXACT_FEASIBLE':
                    masks.append(sum(1<<i for i in subset));found+=1
                out.write(json.dumps(row)+'\n');out.flush()
            missing=sum(not covered(x) for x in itertools.combinations(range(17),k))
            rec={'arity':k,'new_attempts':tested,'new_witnesses':found,'missing_at_arity':missing,'elapsed_cpu_s':time.process_time()-start};history.append(rec);print(rec,flush=True)
            (ROOT/'PROGRESS.json').write_text(json.dumps(history,indent=2)+'\n')
            if not missing:break
    result={'history':history,'complete_through_arity':k,'new_attempts':len(newrows),'new_exact_witnesses':sum(r['status']=='EXACT_FEASIBLE' for r in newrows),'cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall,'L':str(L),'common17_packing_claimed':False}
    (ROOT/'PRODUCTION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
