"""Exact joint-model certificate, with no optimizer dependency."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('core_replay',HERE.parent/'coreline-ceiling-20260924/check.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
def verify(d):
 old=base.replay(d);p=[(F(o['x']),F(o['y'])) for o in d['squares']];u=[(F(o['cos']),F(o['sin'])) for o in d['squares']];rows=[]
 for i,j in combinations(range(17),2):
  c=base.dot(u[i],u[j]);s=base.dot(base.J(u[i]),u[j]);threshold=(1+abs(c)+abs(s))/2
  square_distance=sum((p[i][k]-p[j][k])**2 for k in (0,1));slack=square_distance-threshold**2
  assert slack>=0,(i,j);assert square_distance<36 and threshold<2
  rows.append({'pair':[i,j],'squared_margin':str(slack)})
 minimum=min(F(r['squared_margin']) for r in rows);rho=F(1,10**8)
 # r+threshold<8, so distance slack >= squared slack/8 > 3rho.
 assert minimum/8>3*rho
 return {'status':'PASS','core_checks':old,'distance_checks':len(rows),'minimum_squared_distance_margin':str(minimum),'uniform_distance_margin_lower':str(minimum/8),'rho':str(rho),'rows':rows,'scope':'Owned-core-bars + full orientation-distance inequalities + walls + S1/S2 + listed rank screens. Not full squares or all chord constraints. Independent audit pending.'}
if __name__=='__main__':
 d=json.loads((HERE/'WITNESS_SIMPLE.json').read_text());out=verify(d);(HERE/'EXACT_CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k not in ['rows','core_checks']})
