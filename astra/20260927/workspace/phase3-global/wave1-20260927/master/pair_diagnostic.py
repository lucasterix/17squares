#!/usr/bin/env python3
if not __debug__: raise RuntimeError('Do not run with -O')
import itertools,json,time
from pathlib import Path
from pilot_quarter import ROOT,L,TILES,members,check_cert,enc,write,F,T0,CW,K
from vendor.cegar import Oracle
out=ROOT/'pair_diagnostic'; out.mkdir(exist_ok=False)
t=time.process_time(); wall=time.perf_counter(); rows=[]; excluded={}; status={}
for pair in itertools.combinations(TILES,2):
 for signs in itertools.product(range(4),repeat=2):
  literals=[x+36*s for x,s in zip(pair,signs)]; mem=members(literals); oracle=Oracle(L,256)
  st,pf=oracle.solve([a[1] for a in mem],[a[2] for a in mem]); key=tuple(sorted(literals)); row=dict(literals=literals,status=st)
  if st=='INF':
   cert=dict(L=str(L),T0=str(T0),CW=str(CW),k=K,tiles=literals,members=json.loads(enc(mem)),proof=pf)
   try: check_cert(cert)
   except Exception as e: row.update(status='CERT_REJECTED',error=repr(e))
   else: row['certificate']=cert; excluded[key]=True
  status[key]=row['status']; rows.append(row)
paired=[json.loads(l) for l in (ROOT/'run_quarter/paired.jsonl').read_text().splitlines()]
counts={}
for row in paired:
 r=row['reuse']
 if r.get('method')!='IMPORT': continue
 # Pair statuses are not geometric feasibility certificates. No false minimality claim.
 keys=[tuple(sorted(p)) for p in itertools.combinations(row['tiles'],2)]
 kind='has_certified_pair_conflict' if any(p in excluded for p in keys) else 'all_pairs_relaxed_feasible' if all(status[p]=='FEAS' for p in keys) else 'pair_status_unknown'
 counts[kind]=counts.get(kind,0)+1
write(out/'pairs.json',rows)
write(out/'summary.json',dict(cpu_s=time.process_time()-t,wall_s=time.perf_counter()-wall,pairs=len(rows),certified_pair_conflicts=len(excluded),imported_queries=counts,
 caveat='FEAS means pair relaxation feasible, not a certified geometric packing; support minimality is not proved'))
print((out/'summary.json').read_text())
