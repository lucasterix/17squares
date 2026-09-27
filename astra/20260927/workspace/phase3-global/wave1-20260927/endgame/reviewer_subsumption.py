from pathlib import Path
from itertools import product
import json,time,hashlib
start=time.process_time(); root=Path(__file__).resolve().parent.parent
rows=[json.loads(x) for x in (root/'master/run_quarter/training.jsonl').read_text().splitlines()]
proofs={r['cert']:frozenset(r['tiles']) for r in rows if r['status']=='CLOSED'}
report=json.loads((root/'CLAUSE_COMPRESSION.json').read_text())
kept={r['proof']:frozenset(r['literals']) for r in report['retained_clauses']}
assert len(proofs)==967 and len(kept)==430
for key,clause in kept.items():
 assert clause==proofs[key]
 assert not any(other<clause for other in proofs.values())
assert set(report['mapping_removed_or_retained_to_retained_proof'])==set(proofs)
for key,target in report['mapping_removed_or_retained_to_retained_proof'].items(): assert kept[target]<=proofs[key]
# Source tuples are sorted by spatial tile, not integer literal value.
assert all(r['tiles']==sorted(r['tiles'],key=lambda x:x%36) for r in rows)
tiles=(0,1,6,7,12,13); powers=[5**i for i in range(6)]
def predicate(cs):
 out=bytearray(5**6)
 for clause in cs:
  fixed={tiles.index(x%36):x//36+1 for x in clause}; free=[i for i in range(6) if i not in fixed]
  base=sum(powers[i]*v for i,v in fixed.items())
  for ext in product(range(5),repeat=len(free)): out[base+sum(powers[i]*v for i,v in zip(free,ext))]=1
 return out
old,new=predicate(proofs.values()),predicate(kept.values()); assert old==new and sum(old)==8231
payload=sum((root/'master/run_quarter/certs'/f'{key}.json').stat().st_size for key in kept)
assert payload==report['retained_training_certificate_bytes']
r=dict(status='PASS_INDEPENDENT_SET_SUBSUMPTION',original=967,retained=430,local_states_checked=len(old),identical_hit_states=sum(old),retained_certificate_payload_bytes=payload,cpu_s=time.process_time()-start,compression_sha256=hashlib.sha256((root/'CLAUSE_COMPRESSION.json').read_bytes()).hexdigest())
(root/'endgame/SUBSUMPTION_INDEPENDENT_REPLAY.json').write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps(r,indent=2))
