import json,time,copy,resource
from branch_core import P,load,make,verify,coverage
resource.setrlimit(resource.RLIMIT_CPU,(270,275))
t0,w0=time.process_time(),time.monotonic();boxes,duals=load()
cs=[json.loads(s) for s in (P/'branch_certificates.jsonl').read_text().splitlines()]
out=[];controls=[]
for dual in duals:
    box=boxes[dual['id']];m=make(box,dual);cc=[c for c in cs if c['id']==box['id']]
    results=[]
    for c in cc:
        b=tuple(tuple(p) for p in c['branch']);ok,detail=verify(m,b,c,len(box['sq']))
        results.append({'branch':c['branch'],'kind':c['kind'],'ok':ok,'detail':detail})
    full=coverage(m,cc)
    out.append({'id':box['id'],'coverage':full,'results':results,
                'fully_closed':full and bool(results) and all(r['ok'] and r['kind']=='NO_MINIMIZER_BRANCH' for r in results)})
    controls.append({'id':box['id'],'type':'omit_branch','rejected':not coverage(m,cc[:-1])})
    fake=copy.deepcopy(cc[0]);fake['branch'][0]=[99,98,0]
    controls.append({'id':box['id'],'type':'wrong_piece','rejected':not verify(m,tuple(tuple(p) for p in fake['branch']),fake,len(box['sq']))[0]})
    pos=next((c for c in cc if c['kind']=='NO_MINIMIZER_BRANCH'),None)
    if pos:
        for mode in ('reverse','zero','zero_L'):
            bad=copy.deepcopy(pos)
            if mode=='reverse':bad['v']=[str(-int(x)) if '/' not in x else str(-__import__('fractions').Fraction(x)) for x in bad['v']]
            if mode=='zero':bad['v']=['0']*(len(bad['v'])-1)+['-1']
            if mode=='zero_L':bad['v'][-1]='0'
            controls.append({'id':box['id'],'type':mode,'rejected':not verify(m,tuple(tuple(p) for p in bad['branch']),bad,len(box['sq']))[0]})
ok=len(cs)==sum(len(r['results']) for r in out) and len(out)==9 and all(r['coverage'] and all(q['ok'] for q in r['results']) for r in out) and all(c['rejected'] for c in controls)
r={'ok':ok,'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,
   'fully_closed_boxes':sum(x['fully_closed'] for x in out),'checked_branches':len(cs),
   'controls':controls,'results':out}
(P/'BRANCH_CHECK.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({k:r[k] for k in ['ok','cpu_s','wall_s','fully_closed_boxes','checked_branches']}))
raise SystemExit(0 if ok else 1)
