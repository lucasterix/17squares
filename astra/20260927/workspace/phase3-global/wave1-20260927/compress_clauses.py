"""Lossless subset subsumption of the measured training clause library.
No new geometry, no re-estimation of previously measured CPU costs.
"""
from pathlib import Path
from itertools import combinations, product
import json,hashlib,time

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'master/run_quarter'

def main():
    start=time.process_time()
    rows=[json.loads(line) for line in (SOURCE/'training.jsonl').read_text().splitlines()]
    proofs={tuple(r['tiles']):r['cert'] for r in rows if r['status']=='CLOSED'}
    clauses=set(proofs)
    kept={c for c in clauses if not any(sub in clauses for n in range(1,len(c)) for sub in combinations(c,n))}
    mapping={}
    for c in clauses:
        sub=next((s for n in range(1,len(c)+1) for s in combinations(c,n) if s in kept),None)
        if sub is None:raise ValueError('Lost proof coverage')
        mapping[proofs[c]]=proofs[sub]
    # Exhaustive comparison over the six relevant tiles, not selected test rows.
    tiled=[0,1,6,7,12,13]
    hits=0
    for choices in product(range(-1,4),repeat=6):
        lits=[t+36*k for t,k in zip(tiled,choices) if k>=0]
        subsets=[s for n in [3,4] for s in combinations(lits,n)]
        before=any(s in clauses for s in subsets)
        after=any(s in kept for s in subsets)
        if before!=after:raise ValueError('Coverage differs')
        hits+=before
    old=sum((SOURCE/'certs'/f'{key}.json').stat().st_size for key in proofs.values())
    new=sum((SOURCE/'certs'/f'{proofs[c]}.json').stat().st_size for c in kept)
    data={'status':'LOSSLESS_SUBSUMPTION_VERIFIED_ON_ALL_LOCAL_STATES',
          'before_clauses':len(clauses),'after_clauses':len(kept),
          'retained_support_sizes':{str(k):sum(len(c)==k for c in kept) for k in [3,4]},
          'clause_count_reduction_percent':100*(1-len(kept)/len(clauses)),
          'original_training_certificate_bytes':old,'retained_training_certificate_bytes':new,
          'certificate_byte_reduction_percent':100*(1-new/old),
          'local_states_checked':15625,'identical_hit_states':hits,
          'cpu_s':time.process_time()-start,'mapping_removed_or_retained_to_retained_proof':mapping,
          'retained_clauses':[{'literals':list(c),'proof':proofs[c]} for c in sorted(kept)],
          'source_sha256':hashlib.sha256((SOURCE/'training.jsonl').read_bytes()).hexdigest(),
          'scope':'Same local conflict predicate; proof subset monotonicity only. Storage counts certificate payloads, not manifests. Prior runtime measurements unchanged.'}
    (ROOT/'CLAUSE_COMPRESSION.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({k:v for k,v in data.items() if k not in ['mapping_removed_or_retained_to_retained_proof','retained_clauses']},indent=2))

if __name__=='__main__':main()
