"""Root-agent review: regenerate the quarter-domain independently; replay proofs.
Does not import a producer/pilot module or use its domain builder.
"""
from pathlib import Path
from fractions import Fraction as F
import hashlib
import itertools
import json
import sys
import time

if not __debug__:
    raise RuntimeError('Optimized Python is not allowed')
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'))
from check_proof import Checker

def require(condition, message):
    if not condition:
        raise ValueError(message)

def serial(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),default=str).encode()

def sha(obj):
    return hashlib.sha256(serial(obj)).hexdigest()

def domain(n):
    space=[0,1,6,7,12,13]
    return [[tile+36*a for tile,a in zip(subset,angles)]
            for subset in itertools.combinations(space,n)
            for angles in itertools.product(range(4),repeat=n)]

def geometry(literals):
    h=F(367,600)
    a=F(4143,10000)
    out=[]
    require(len(set(q%36 for q in literals))==len(literals),'Repeated spatial tile')
    for literal in literals:
        tile,k=literal%36,literal//36
        require(tile in [0,1,6,7,12,13] and k in range(4),'Invalid literal')
        x,y=tile%6,tile//6
        box=(F(1,2)+x*h,F(1,2)+(x+1)*h,F(1,2)+y*h,F(1,2)+(y+1)*h)
        angle=(-a+F(k,2)*a,-a+F(k+1,2)*a)
        out.append((tile,box,angle))
    return out

def run():
    start=time.process_time(); wall=time.perf_counter()
    out=ROOT/'run_quarter'
    m=json.loads((out/'manifest.json').read_text())
    require(m['train']==domain(3)+domain(4),'Training cover differs')
    require(m['test']==domain(5),'Heldout cover differs')
    require((out/'manifest.sha256').read_text().strip()==sha(m),'Manifest hash differs')
    sources=json.loads((out/'sources.json').read_text())
    for path,expected in sources.items():
        require(hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,'Frozen source changed: '+path)
    certs={}
    for path in sorted((out/'certs').glob('*.json')):
        c=json.loads(path.read_text())
        require(sha(c)==path.stem,'Certificate digest differs')
        require(c['L']=='467/100' and c['k']==6 and c['T0']=='4143/10000' and c['CW']=='1/10','Certificate scope differs')
        mem=geometry(c['tiles'])
        require(c['members']==json.loads(serial(mem)),'Certificate geometric domain differs')
        checker=Checker({'n':len(mem),'L':'467/100','k':6,'T0':'4143/10000','CW':'1/10'})
        checker.verify_proof(c['proof'],mem)
        certs[path.stem]=c
    counts={arm:{'closed':0,'open':0,'imported':0,'cpu_s':0.0} for arm in ['baseline','reuse']}
    rows=[json.loads(line) for line in (out/'paired.jsonl').read_text().splitlines()]
    require(len(rows)==6144,'Missing heldout rows')
    train_set=set(map(tuple,m['train']))
    for i,row in enumerate(rows):
        require(row['index']==i and row['tiles']==m['test'][i],'Heldout row identity mismatch')
        for arm in counts:
            r=row[arm]; counts[arm]['cpu_s']+=r.get('cpu_s',0)
            if r['status']=='CLOSED':
                c=certs[r['cert']]
                if r['method']=='IMPORT':
                    require(tuple(c['tiles']) in train_set,'Unregistered import source')
                    require(set(c['tiles']).issubset(row['tiles']),'Import not contained in query')
                    counts[arm]['imported']+=1
                else:
                    require(c['tiles']==row['tiles'],'Direct certificate on another query')
                counts[arm]['closed']+=1
            else:
                require(r['status'] in ['FEAS_OPEN','UNK','UNKNOWN_BUDGET','CERT_REJECTED','ERROR'],'Unknown status promoted')
                counts[arm]['open']+=1
    train=[json.loads(line) for line in (out/'training.jsonl').read_text().splitlines()]
    require(len(train)==5120,'Missing training records')
    for i,row in enumerate(train):
        require(row['index']==i and row['tiles']==m['train'][i],'Training identity differs')
        if row['status']=='CLOSED':
            require(certs[row['cert']]['tiles']==row['tiles'],'Training certificate on wrong query')
    # Geometric validity of subset import is monotone: adding parent squares cannot
    # realize an impossible subset with exactly the same boxes and angular intervals.
    metrics=json.loads((out/'metrics.json').read_text())
    for arm in counts:
        require(counts[arm]['closed']==metrics[arm]['closed'],'Metric count mismatch')
        require(abs(counts[arm]['cpu_s']-metrics[arm]['cpu_s'])<1e-8,'CPU ledger mismatch')
    result={'status':'PASS_INDEPENDENT_DOMAIN_AND_CERT_REPLAY','certificates':len(certs),
            'training_rows':5120,'heldout_rows':6144,'counts':counts,
            'cpu_s':time.process_time()-start,'wall_s':time.perf_counter()-wall,
            'scope':'Complete listed five-of-six local tile family; unresolved leaves remain; not global 17-square cover.',
            'new_global_optimality_proof':False}
    (ROOT/'INDEPENDENT_REPLAY.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    run()
