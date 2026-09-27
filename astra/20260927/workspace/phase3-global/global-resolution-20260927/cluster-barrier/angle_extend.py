from coverage_extend import *
ROOT=Path(__file__).resolve().parent/'angle-extension'
import copy
resource.setrlimit(resource.RLIMIT_CPU,(30,35))
start=time.process_time()
frozen=json.loads((ROOT.parent/'arity15/FAMILY.json').read_text()); rows=[]
for a in range(-41,-20,2):
    family=copy.deepcopy(frozen['family'])
    for q in family:
        if q['angle_class']==0:q['t']=str(F(a,100))
    name=f'family_{-a}.json'
    (ROOT/name).write_text(json.dumps({**frozen,'family':family},indent=2)+'\n')
    r=search(family,[0,2,3,6,8,14]);r['family_file']=name;rows.append(r)
    print(a,r['status'],flush=True)
    if r['status']=='EXACT_FEASIBLE':break
(ROOT/'witnesses.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
(ROOT/'PRODUCTION.json').write_text(json.dumps({'attempts':len(rows),'feasible':sum(r['status']=='EXACT_FEASIBLE' for r in rows),'cpu_s':time.process_time()-start,'common17_packing_claimed':False},indent=2)+'\n')
