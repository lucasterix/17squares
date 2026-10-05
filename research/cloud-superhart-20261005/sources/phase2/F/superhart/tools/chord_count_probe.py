"""Exakte ganzzahlige Zählregel aus dem BEWIESENen Wandsehnenlemma.
Die Zählmengen sind vollständig enumeriert; Float-LP-Überdeckung wird separat ausgewiesen.
"""
import json,math,os,sys,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
S=Path(os.environ['S']);sys.path.insert(0,str(S/'tools'))
from count_cover import comps
T=F(4675530093604551,10**15);t=F(1949,6000)
assert (1-t*t)/(1+t*t)<=F(500,613)
assert F(1413,1000)**2<2 and F(2339,500)>T
reports=[]
for idx,p in enumerate(json.load(open(S/'data/remote_preflight_snapshot.json'))['pilots']):
 cpu=time.process_time();classes=p['classes'];q=sum(c['n']*(2 if c['name'].startswith('corner') else 1) for c in classes if not c['name'].startswith('int'))
 limit=min(q,12,24-q);H=np.zeros(1,dtype=np.int16)
 for c in classes:
  per=np.array(list(comps(c['n'],4)),dtype=np.int16);mult=0 if c['name'].startswith('int') else 2 if c['name'].startswith('corner') else 1
  high=mult*(per[:,2]+per[:,3]);H=(H[:,None]+high[None,:]).ravel()
 bad=H>limit;counts={int(x):int(np.count_nonzero(H==x)) for x in np.unique(H)}
 rec=dict(index=idx,node=p['node'],frame_incidence=q,high_limit=limit,V=len(H),geometrically_empty=int(np.count_nonzero(bad)),remaining=int(np.count_nonzero(~bad)),high_histogram=counts,cpu=time.process_time()-cpu,evidence='VERIFIZIERT-EXAKT_ZAEHLUNG; geometrische Grundlage BEWIESEN in RESULT §3')
 reports.append(rec);print(json.dumps(rec),flush=True)
(S/'data/chord_count_probe.json').write_text(json.dumps(reports,indent=2))
