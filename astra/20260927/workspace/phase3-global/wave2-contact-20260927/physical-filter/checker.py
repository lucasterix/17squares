from core import P,load,prepare,verify
import json,time,resource
resource.setrlimit(resource.RLIMIT_CPU,(270,275))
start=time.process_time();boxes=load();certs=[json.loads(s) for s in (P/'certificates.jsonl').read_text().splitlines()]
expected={(b['id'],s) for b in boxes for s in ('old_union','physical')};seen=set();out=[]
byid={b['id']:b for b in boxes};models={}
for c in certs:
    key=(c['id'],c['stage'])
    if key not in expected or key in seen:raise ValueError('foreign/duplicate certificate')
    seen.add(key);b=byid[c['id']]
    if c['id'] not in models:models[c['id']]=prepare(b)
    ok,detail=verify(models[c['id']],b,c);out.append({'id':b['id'],'stage':c['stage'],'kind':c['kind'],'ok':ok,'detail':detail})
complete=seen==expected;good=complete and all(r['ok'] for r in out)
res={'ok':good,'complete':complete,'records':out,'checked':len(out),'cpu_s':time.process_time()-start,'scope':'Producer-independent arithmetic replay, shared core geometry; external review still required'}
(P/'CHECK.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k!='records'}));raise SystemExit(0 if good else 1)
