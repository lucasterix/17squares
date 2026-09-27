from coverage_extend import *
ROOT=Path(__file__).resolve().parent/'angle-extension'
resource.setrlimit(resource.RLIMIT_CPU,(30,35));start=time.process_time()
frozen=json.loads((ROOT/'family_41.json').read_text());family=frozen['family'];rows=[]
with (ROOT/'fifteen_witnesses.jsonl').open('w') as out:
    for subset in itertools.combinations(range(17),15):
        r=search(family,subset);r['family_file']='family_41.json';rows.append(r);out.write(json.dumps(r)+'\n');out.flush()
r={'attempts':len(rows),'feasible':sum(r['status']=='EXACT_FEASIBLE' for r in rows),'cpu_s':time.process_time()-start}
(ROOT/'FIFTEEN_PRODUCTION.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
