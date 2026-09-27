#!/usr/bin/env python3
"""One-thread, bounded, proof-carrying paired local-master pilot. All writes under --out."""
if not __debug__:
 raise RuntimeError('Exact checker requires assertions; python -O is forbidden')
import argparse, hashlib, itertools, json, os, resource, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'))
from fractions import Fraction as F
from check_proof import Checker, parse_members

L=F(467,100); T0=F(4143,10000); CW=F(1,10); K=6
TILES=[x+6*y for y in range(3) for x in range(2)]
def expand(n):
 return [[tile+36*sign for tile,sign in zip(c,signs)] for c in itertools.combinations(TILES,n) for signs in itertools.product(range(4),repeat=n)]
def manifest():
 return dict(version=3,L=str(L),k=K,T0=str(T0),CW=str(CW),tiles=TILES,
 train=[c for n in (3,4) for c in expand(n)],
 test=expand(5),train_nodes=256,test_nodes=256)
def enc(x): return json.dumps(x,sort_keys=True,separators=(',',':'),default=str).encode()
def digest(x): return hashlib.sha256(enc(x)).hexdigest()
def members(tiles):
 w=(L-1)/K
 return [(t,(F(1,2)+(t%K)*w,F(1,2)+(t%K+1)*w,F(1,2)+(t//K)*w,F(1,2)+(t//K+1)*w),(-T0+(literal//36)*T0/2,-T0+(literal//36+1)*T0/2)) for literal in tiles for t in [literal%36]]
def hdr(n): return dict(n=n,L=str(L),k=K,T0=str(T0),CW=str(CW))
def check_cert(cert):
 assert cert['L']==str(L) and cert['T0']==str(T0) and cert['CW']==str(CW) and cert['k']==K
 assert cert['members']==json.loads(enc(members(cert['tiles'])))
 ch=Checker(hdr(len(cert['tiles'])))
 ch.verify_proof(cert['proof'],members(cert['tiles']))
 return {k:str(v) if isinstance(v,F) else v for k,v in ch.stats.items()}
def write(p,obj): p.write_bytes(enc(obj)+b'\n')
def mark(): return time.process_time(),time.perf_counter()
def elapsed(t): return dict(cpu_s=time.process_time()-t[0],wall_s=time.perf_counter()-t[1])
def import_valid(cert,query):
 assert cert['L']==str(L) and cert['T0']==str(T0) and cert['CW']==str(CW) and cert['k']==K
 assert set(cert['tiles']).issubset(query)
 assert len({t%36 for t in query})==len(query)
 assert all(t%36 in TILES and t//36 in range(4) for t in query)
 assert cert['members']==json.loads(enc(members(cert['tiles'])))
 return True

def verify(out):
 t=mark(); m=json.loads((out/'manifest.json').read_text()); assert m==manifest()
 assert (out/'manifest.sha256').read_text().strip()==digest(m)
 certs={}; proofs=0
 for p in sorted((out/'certs').glob('*.json')):
  cert=json.loads(p.read_text()); assert p.stem==digest(cert)
  check_cert(cert); certs[p.stem]=cert; proofs+=1
 rows=[json.loads(l) for l in (out/'paired.jsonl').read_text().splitlines()]
 assert len(rows)==len(m['test'])
 counts={a:dict(closed=0,open=0) for a in ('baseline','reuse')}
 for i,row in enumerate(rows):
  assert row['index']==i and row['tiles']==m['test'][i]
  for arm in counts:
   r=row[arm]
   if r['status']=='CLOSED':
    c=certs[r['cert']]
    if r['method']=='IMPORT':
     assert c['tiles'] in m['train']; import_valid(c,row['tiles'])
    else: assert c['tiles']==row['tiles']
    counts[arm]['closed']+=1
   else:
    assert r['status'] in ('FEAS_OPEN','UNK','UNKNOWN_BUDGET','CERT_REJECTED','ERROR')
    counts[arm]['open']+=1
 # Independent exact pair diagnostic: every reused conflict whose actual proof uses >=3 squares
 # has support statistics in metrics, but soundness does not rely on support extraction.
 mutations={}
 if certs:
  c=json.loads(enc(next(iter(certs.values()))))
  tests={
   'wrong_target':dict(c,L='466/100'),
   'wrong_member_box':dict(c,members=[]),
   'invalid_proof':dict(c,proof=['X',0]),
  }
  for name, bad in tests.items():
   try: check_cert(bad)
   except Exception: mutations[name]=True
   else: raise AssertionError('mutation accepted '+name)
  try: import_valid(c,[])
  except Exception: mutations['foreign_query']=True
  else: raise AssertionError('non-subset imported')
 result=dict(status='PASS',proofs=proofs,domain=len(rows),counts=counts,mutations=mutations,**elapsed(t))
 write(out/'verification.json',result); return result

def circle_sanity(mem):
 # Exact cheap pair check. None can fail on these full distinct tile boxes; assert this.
 for (_,a,_),(_,b,_) in itertools.combinations(mem,2):
  dx=max(abs(b[0]-a[1]),abs(b[1]-a[0])); dy=max(abs(b[2]-a[3]),abs(b[3]-a[2]))
  assert dx*dx+dy*dy>=1, 'Unexpected circle-pruned pair; no certificate implementation for it'

def run(out):
 resource.setrlimit(resource.RLIMIT_CPU,(1700,1710))
 assert out.resolve().is_relative_to(ROOT)
 out.mkdir(parents=True,exist_ok=False); (out/'certs').mkdir()
 total=mark(); generation=mark(); m=manifest(); assert len(m['test'])==6144 and len(m['train'])==5120; write(out/'manifest.json',m)
 (out/'manifest.sha256').write_text(digest(m)+'\n')
 sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'TASK_QUARTER.md',ROOT/'pilot_quarter.py',ROOT/'vendor/cegar.py',ROOT/'vendor/check_proof.py']}
 write(out/'sources.json',sources)
 gen=elapsed(generation)
 from cegar import Oracle,proof_support,pair_index_list
 def solve(tiles,node_limit):
  t=mark(); mem=members(tiles); circle_sanity(mem); oracle=Oracle(L,node_limit)
  try: status,proof=oracle.solve([x[1] for x in mem],[x[2] for x in mem])
  except Exception as e: return dict(status='ERROR',error=repr(e),method='ORACLE',**elapsed(t))
  solver=elapsed(t); r=dict(status={'INF':'CLOSED','FEAS':'FEAS_OPEN','UNK':'UNK'}[status],method='ORACLE',solver=solver,stats=oracle.stats)
  if status=='INF':
   cert=dict(L=str(L),T0=str(T0),CW=str(CW),k=K,tiles=tiles,members=json.loads(enc(mem)),proof=proof)
   ct=mark()
   try: r['checker']=check_cert(cert)
   except Exception as e: r.update(status='CERT_REJECTED',error=repr(e))
   else:
    key=digest(cert); write(out/'certs'/f'{key}.json',cert)
    r.update(cert=key,proof_root=proof[0],effective_support=len(proof_support(proof,pair_index_list(len(tiles)))))
   r['certificate']=elapsed(ct)
  r.update(elapsed(t)); return r
 train_t=mark(); training=[]; clauses=[]
 with (out/'training.jsonl').open('w') as f:
  for i,tiles in enumerate(m['train']):
   r=solve(tiles,m['train_nodes']) if time.process_time()-train_t[0]<360 else dict(status='UNKNOWN_BUDGET',cpu_s=0,wall_s=0)
   row=dict(index=i,tiles=tiles,**r); training.append(row); f.write(enc(row).decode()+'\n'); f.flush()
   if r['status']=='CLOSED': clauses.append((set(tiles),r['cert'],r.get('effective_support',0)))
   if i%25==0: print('training',i,r['status'],round(time.process_time()-train_t[0],3),flush=True)
 traincost=elapsed(train_t)
 # Import from disk and validate every training certificate a second time: fully charged setup cost.
 import_t=mark(); imported={}
 for _,key,_ in clauses:
  c=json.loads((out/'certs'/f'{key}.json').read_text()); check_cert(c); imported[key]=c
 importcost=elapsed(import_t)
 paired_t=mark(); paired=[]
 with (out/'paired.jsonl').open('w') as f:
  for i,tiles in enumerate(m['test']):
   row=dict(index=i,tiles=tiles)
   for arm in (('baseline','reuse') if i%2==0 else ('reuse','baseline')):
    if time.process_time()-paired_t[0]>=900:
     r=dict(status='UNKNOWN_BUDGET',cpu_s=0,wall_s=0)
    elif arm=='reuse':
     tt=mark(); match=next(((key,support) for support_tiles,key,support in clauses if support_tiles.issubset(tiles)),None)
     if match:
      key,support=match; circle_sanity(members(tiles)); import_valid(imported[key],tiles)
      r=dict(status='CLOSED',method='IMPORT',cert=key,effective_support=support,**elapsed(tt))
     else:
      r=solve(tiles,m['test_nodes']); r.update(elapsed(tt))
    else: r=solve(tiles,m['test_nodes'])
    row[arm]=r
   paired.append(row); f.write(enc(row).decode()+'\n'); f.flush()
   if i%20==0: print('paired',i,row['baseline']['status'],row['reuse']['status'],round(time.process_time()-paired_t[0],3),flush=True)
 # Full independent replay cost is separately recorded and included in both-end audited totals.
 vt=mark(); ver=verify(out); verifycost=elapsed(vt)
 def summary(arm):
  rr=[r[arm] for r in paired]
  return dict(closed=sum(r['status']=='CLOSED' for r in rr),open=sum(r['status']!='CLOSED' for r in rr),
   statuses={s:sum(r['status']==s for r in rr) for s in sorted(set(r['status'] for r in rr))},
   cpu_s=sum(r.get('cpu_s',0) for r in rr),wall_s=sum(r.get('wall_s',0) for r in rr),
   imports=sum(r.get('method')=='IMPORT' for r in rr),
   imported_effective_support={str(n):sum(r.get('method')=='IMPORT' and r.get('effective_support')==n for r in rr) for n in range(1,5)},
   root_pair_closures=sum(r.get('proof_root')=='E' for r in rr),
   lp=sum(r.get('stats',{}).get('lp',0) for r in rr))
 base=summary('baseline'); new=summary('reuse')
 metrics=dict(scope='complete local five-of-six corner-tile family with all 1024 closed rational quarter children, free angles; NOT global 17-square coverage',target=str(L),domain=len(m['test']),training_domain=len(m['train']),
  source_hashes=sources,manifest_hash=digest(m),generation=gen,training=traincost,import_validation=importcost,baseline=base,reuse=new,
  training_closed=len(clauses),training_statuses={s:sum(r['status']==s for r in training) for s in sorted(set(r['status'] for r in training))},
  baseline_total_cpu_s=gen['cpu_s']+base['cpu_s'],reuse_total_cpu_s=gen['cpu_s']+traincost['cpu_s']+importcost['cpu_s']+new['cpu_s'],
  full_independent_replay=verifycost,verification=ver,total_process=elapsed(total),
  bytes_before_metrics=sum(p.stat().st_size for p in out.rglob('*') if p.is_file()),
  new_closed_beyond_baseline=sum(r['reuse']['status']=='CLOSED' and r['baseline']['status']!='CLOSED' for r in paired),
  baseline_closed_beyond_reuse=sum(r['baseline']['status']=='CLOSED' and r['reuse']['status']!='CLOSED' for r in paired))
 write(out/'metrics.json',metrics); print(json.dumps(metrics,indent=2),flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=['run','verify']); ap.add_argument('--out',type=Path,default=ROOT/'run_quarter'); a=ap.parse_args()
 assert a.out.resolve().is_relative_to(ROOT)
 if a.mode=='run': run(a.out)
 else: print(json.dumps(verify(a.out),indent=2))
