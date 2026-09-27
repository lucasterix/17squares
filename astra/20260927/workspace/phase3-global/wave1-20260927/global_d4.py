from pathlib import Path
from fractions import Fraction
from itertools import product, combinations
from math import comb
import json,hashlib,time

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'master/run_quarter/training.jsonl'
TILES=[0,1,6,7,12,13]

def mul(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out

def main():
    start=time.process_time()
    rows=[json.loads(line) for line in SOURCE.read_text().splitlines()]
    clauses={tuple(row['tiles']) for row in rows if row['status']=='CLOSED'}
    def permitted(values):
        literals=[tile+36*k for tile,k in zip(TILES,values) if k>=0]
        return not any(c in clauses for n in [3,4] for c in combinations(literals,n))
    # Cache all 5^6 assignments once. The source-strip and its reflected image
    # have exactly the same canonical lookup after coordinate/angle mapping.
    cache={v:permitted(v) for v in product(range(-1,4),repeat=6)}
    flip=lambda k:-1 if k<0 else 3-k
    p=[0]*10
    for shared in product(range(-1,4),repeat=4):
        transformed=(flip(shared[0]),flip(shared[2]),flip(shared[1]),flip(shared[3]))
        na=[0]*3; nb=[0]*3
        for ext in product(range(-1,4),repeat=2):
            occupied=sum(k>=0 for k in ext)
            if cache[shared+ext]:na[occupied]+=1
            if cache[transformed+tuple(map(flip,ext))]:nb[occupied]+=1
        extpoly=mul(mul(na,nb),[1,4])
        offset=sum(k>=0 for k in shared)
        for i,count in enumerate(extpoly):p[offset+i]+=count
    # With no clauses this factorization must regenerate (1+4z)^9.
    unrestricted=[comb(9,k)*4**k for k in range(10)]
    if any(a>b for a,b in zip(p,unrestricted)):
        raise ValueError('Survivor polynomial exceeds unrestricted domain')
    global_poly=mul(mul(p,p),mul(p,p))
    total=comb(36,17)*4**17
    rest=global_poly[17]
    eliminated=Fraction(total-rest,total)
    result={'status':'EXACT_D4_COMBINATORIAL_COUNT_REQUIRES_CERT_AND_MATH_REVIEW',
            'target':'467/100','source_clauses':len(clauses),
            'd4_transports_per_clause':8,'local_states_enumerated':len(cache),
            'corner_survivor_polynomial_coefficients':list(map(str,p)),
            'corner_unrestricted_polynomial_coefficients':list(map(str,unrestricted)),
            'root_cells':str(total),'remaining_root_cells':str(rest),
            'excluded_root_cells':str(total-rest),'excluded_fraction':str(eliminated),
            'excluded_percent':float(100*eliminated),'cpu_s':time.process_time()-start,
            'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'is_compute_saving':False,'is_optimality_progress_percent':False,
            'scope':'Exact count of formal coarse root cells at L=4.67 after eight D4 transports of the same learned local clauses. Not geometric volume or all-historical novelty.'}
    (ROOT/'GLOBAL_D4.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
