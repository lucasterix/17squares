"""Fresh short replay, arm-separated CPU, no production rerun."""
from pathlib import Path
import json,time,hashlib,importlib.util
P=Path(__file__).resolve().parent
prior=json.loads((P/'INDEPENDENT_CHECK.json').read_text());code=P/'independent_check.py'
if hashlib.sha256(code.read_bytes()).hexdigest()!=prior['sources'][str(code)]:raise ValueError('changed kernel')
s=importlib.util.spec_from_file_location('independent_arc_kernel',code);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
cases={c['id']:c for c in json.loads((P.parent/'joint-geometry/FAMILY.json').read_text())}
start=time.process_time();rows=[]
for c in map(json.loads,(P/'certificates.jsonl').read_text().splitlines()):
 t=time.process_time();ck=m.Exact(cases[c['id']],c['arm']=='merged')
 if c['kind']=='EMPTY':ck.check(c['proof'])
 rows.append({'id':c['id'],'arm':c['arm'],'kind':c['kind'],'cpu_s':time.process_time()-t})
result={'cpu_s':time.process_time()-start,'arms':{arm:{'cpu_s':sum(r['cpu_s'] for r in rows if r['arm']==arm),'closed':sum(r['kind']=='EMPTY' for r in rows if r['arm']==arm),'records':sum(r['arm']==arm for r in rows)} for arm in ['baseline','merged']},'rows':rows,'scope':'Fresh exact replay, no optimizer. Per-arm CPU includes local domain construction and exact proofs, excludes imports/shared input parsing. Existing INDEPENDENT_CHECK provides domain binding and controls.','sources':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),code,P/'INDEPENDENT_CHECK.json',P/'certificates.jsonl',P.parent/'joint-geometry/FAMILY.json']}}
(P/'REPLAY_TIMING.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ['rows','sources']},indent=2))
