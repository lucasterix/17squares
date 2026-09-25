#!/usr/bin/env python3
"""Exact released-source/domain reconciliation, NOT a geometric tree checker.

The selected release is already downloaded. No network calls, kernel imports,
or certificate generation. Default cache is master-owned Git metadata.
"""
import argparse
from fractions import Fraction as Q
from pathlib import Path
import hashlib,itertools,json,gzip
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ap=argparse.ArgumentParser()
ap.add_argument('--cache',type=Path,default=ROOT/'.git/master-cache/si4-20260925/members')
ap.add_argument('--out',type=Path,default=HERE/'DOMAIN_CHECKS.json')
a=ap.parse_args()
if not __debug__:raise RuntimeError('Assertions must be enabled.')
pins=json.loads((HERE/'ASSET_BINDING.json').read_text())['members']
byname={Path(x['member']).name:x for x in pins}
assert len(byname)==len(pins)
def bound(name):
 r=byname[name];p=a.cache/r['member']
 assert p.stat().st_size==r['bytes']
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['sha256']
 return p
singles=[x for x in json.loads(bound('msingles_summary.json').read_text()) if x['si']==4]
triples=json.loads(bound('mtriples_summary.json').read_text())
assert len(singles)==24
NAMES=sorted(n[:-9] for n in byname if n.startswith('mtriples_04_') and n.endswith('.jsonl.gz'))
assert len(NAMES)==10
fd={};ss=[]
LOW,HIGH=Q(1,128),Q(20711,50000)
for x in singles:
 assert len(x['regions'])==len(x['signs'])==1
 key=(tuple(x['regions'][0]),x['signs'][0]);assert key not in fd
 f=[]
 for entry in x['open']:
  assert entry[1]=='F' and len(entry)==2
  f.append(tuple(map(Q,entry[0])))
 cert=[]
 with gzip.open(bound(x['job']+'.jsonl.gz'),'rt') as g:
  for line in g:
   rec=json.loads(line);assert len(rec['box'])==1
   cert.append(tuple(map(Q,rec['box'][0])))
 intervals=sorted(cert+f)
 assert len(intervals)==len(set(intervals))
 cur=LOW
 for lo,hi in intervals:
  assert lo==cur and lo<hi<=HIGH,(x['job'],cur,lo,hi)
  cur=hi
 assert cur==HIGH
 fd[key]=f
 ss.append({'job':x['job'],'certified_root_records':len(cert),'F_intervals':len(f),'exact_closed_partition':True,'geometric_tree_validity_rechecked':False})
trip=[]
for name in NAMES:
 x=next(x for x in triples if x['job']==name)
 assert x['si']==4 and len(x['regions'])==len(x['signs'])==3 and not x['open']
 expect=set(itertools.product(*(fd[(tuple(c),s)] for c,s in zip(x['regions'],x['signs']))))
 got=[tuple(tuple(map(Q,v)) for v in b) for b in x['init_boxes']]
 assert len(got)==len(set(got)) and set(got)==expect and expect
 p=bound(name+'.jsonl.gz')
 with gzip.open(p,'rt') as g:rec=json.loads(g.readline())
 box=tuple(tuple(map(Q,v)) for v in rec['box'])
 assert sum(all(l<=a<b<=h for (l,h),(a,b) in zip(root,box)) for root in got)==1
 trip.append({'job':name,'initial_boxes':len(got),'init_equals_exact_F_product':True,'first_root_inside_exactly_one_initial_box':True,'first_root_only':True,'full_tree_coverage_replayed':False,'cert_sha256':byname[name+'.jsonl.gz']['sha256']})
out={'status':'EXACT_SINGLE_PARTITIONS_AND_TRIPLE_INITIAL_F_DOMAINS_PASS','singles':ss,'triples':trip,'nonempty_F_domains':sum(bool(v) for v in fd.values()),'geometry_replayed':False,'all_triple_root_records_replayed':False,'C14_exclusion_admitted':False}
a.out.write_text(json.dumps(out,indent=2)+'\n')
print('PASS:',len(ss),'exact single partitions;',len(trip),'exact triple F-products;',out['nonempty_F_domains'],'nonempty F-domains. No full geometry or triple-root tiling replay.')
