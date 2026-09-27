"""Exact branch scope and descent verification, deliberately no optimization."""
if not __debug__:
    raise SystemExit('Validation requires normal Python, not -O/-OO.')
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import defaultdict
import importlib.util, hashlib, json

P=Path(__file__).resolve().parent
S=P.parents[1]/'wave1-20260927'/'minimizer'
spec=importlib.util.spec_from_file_location('pinned_wave1_checker',S/'checker.py')
checker=importlib.util.module_from_spec(spec); spec.loader.exec_module(checker)
I,trig,dot=checker.I,checker.trig,checker.dot

def load():
    freeze=json.loads((P/'BRANCH_FREEZE.json').read_text())
    for rel,sha in freeze['source_sha256'].items():
        if hashlib.sha256((S/rel).read_bytes()).hexdigest()!=sha:
            raise ValueError('Changed source '+rel)
    boxes={b['id']:b for b in json.loads((S/'FAMILY.json').read_text())['boxes']}
    certs=[json.loads(s) for s in (S/'obstructions.jsonl').read_text().splitlines()]
    return boxes,certs

def split_pairs(dual):
    d=defaultdict(set)
    for t in dual['terms']:
        r=t['row']
        if r[0]=='pair' and F(t['lambda'])>0:
            d[tuple(sorted(r[1:3]))].add(tuple(r[1:4]))
    return sorted(pair for pair,pieces in d.items() if len(pieces)>1)

def make(box,dual):
    base,rows=checker.geom(box)
    poses=[]
    for q in box['sq']:
        c,s=trig(I(*q['t'])); u,v=(c,s),(-s,c)
        verts=[tuple((a*u[j]+b*v[j])*F(1,2) for j in (0,1))
               for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        poses.append(((I(*q['x']),I(*q['y'])),(u,v,(-c,-s),(s,-c)),verts))
    pp=split_pairs(dual); choices=[]
    for i,j in pp:
        pieces=[]
        for a,b in [(i,j),(j,i)]:
            ca,_,va=poses[a];cb,nb,_=poses[b]
            for e,nrm in enumerate(nb):
                gs=[dot(nrm,tuple(ca[h]-cb[h]+w[h] for h in (0,1)))-F(1,2) for w in va]
                if all(g.hi>=0 for g in gs): pieces.append((a,b,e))
        choices.append(pieces)
    branches=list(product(*choices))
    return {'base':base,'rows':rows,'pairs':pp,'choices':choices,'branches':branches}

def active_rows(model,branch):
    selected={pair:piece for pair,piece in zip(model['pairs'],branch)}
    return [(desc,g) for desc,g in model['rows'] if desc[0]!='pair'
        or tuple(sorted(desc[1:3])) not in selected
        or tuple(desc[1:4])==selected[tuple(sorted(desc[1:3]))]]

def key(branch): return '|'.join(','.join(map(str,piece)) for piece in branch)

def verify(model,branch,certificate,n):
    if branch not in model['branches']: return False, 'unknown branch'
    if certificate.get('branch')!=[list(x) for x in branch]: return False,'branch binding mismatch'
    if certificate['kind']=='OPEN': return True,'no closure claimed'
    if certificate['kind']!='NO_MINIMIZER_BRANCH': return False,'unknown kind'
    try: v=[F(x) for x in certificate['v']]
    except Exception: return False,'invalid vector'
    if len(v)!=3*n+1 or v[-1]!=-1: return False,'wrong dimension or L derivative'
    margins=[]
    for desc,g in active_rows(model,branch):
        q=sum((val*v[k] for k,val in g.items()),I(0))
        if q.lo<=0: return False,{'row':desc,'lower':str(q.lo)}
        margins.append(q.lo)
    return True,{'margin':str(min(margins)) if margins else None,'rows':len(margins)}

def coverage(model,records):
    seen=[key(tuple(tuple(p) for p in r['branch'])) for r in records]
    expected={key(b) for b in model['branches']}
    return len(seen)==len(set(seen)) and set(seen)==expected
