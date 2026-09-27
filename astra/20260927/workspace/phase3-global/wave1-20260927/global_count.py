from pathlib import Path
from fractions import Fraction
from math import comb
from itertools import product, combinations
import json, hashlib, time

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'master/run_quarter'

def main():
    start=time.process_time()
    rows=[json.loads(x) for x in (SOURCE/'training.jsonl').read_text().splitlines()]
    closed=[r for r in rows if r['status']=='CLOSED']
    clauses={tuple(r['tiles']) for r in closed}
    allowed=[0,1,6,7,12,13]
    hit=[0]*7
    total=[0]*7
    for choices in product(range(-1,4),repeat=6):
        literals=[tile+36*k for tile,k in zip(allowed,choices) if k>=0]
        m=len(literals); total[m]+=1
        if any(sub in clauses for n in [3,4] for sub in combinations(literals,n)):
            hit[m]+=1
    weights=[comb(30,17-m)*4**(17-m) for m in range(7)]
    denominator=sum(n*w for n,w in zip(total,weights))
    if denominator!=comb(36,17)*4**17:
        raise ValueError('Vandermonde count failed')
    numerator=sum(n*w for n,w in zip(hit,weights))
    ratio=Fraction(numerator,denominator)
    result={'status':'EXACT_COMBINATORIAL_SCOPE_PENDING_OR_REQUIRING_INDEPENDENT_CERT_REPLAY',
            'target':'467/100','registered_training_rows':len(rows),'clauses':len(clauses),
            'local_states':sum(total),'local_total_by_occupied':total,'local_hit_by_occupied':hit,
            'root_cells':str(denominator),'excluded_root_cells':str(numerator),
            'remaining_root_cells':str(denominator-numerator),'exact_fraction':str(ratio),
            'percent_root_cells':float(100*ratio),'cpu_s':time.process_time()-start,
            'source_sha256':hashlib.sha256((SOURCE/'training.jsonl').read_bytes()).hexdigest(),
            'is_global_compute_saving':False,'is_optimality_progress_percent':False,
            'novel_vs_all_historical_clauses_established':False,
            'scope':'All formal 17-of-36 tile cells and four angle bins at exactly L=4.67; only six fixed corner tiles use learned clauses. Geometric boundary duplication allowed.'}
    (ROOT/'GLOBAL_COUNT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
