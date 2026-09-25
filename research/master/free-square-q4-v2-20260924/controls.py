"""Predeclared bounded controls, each run in a subprocess with a hard timeout."""
from pathlib import Path
from fractions import Fraction as F
from functools import cmp_to_key
import json,subprocess,sys,time
from rational_poly import *
here=Path(__file__).resolve().parent

def kernel_controls():
 tests=0
 # Rational roots, repeated roots, endpoints, zero rows, reducible polynomials.
 for rr in [(F(1,7),F(2,7),F(3,7),F(4,7)),(F(0),F(1,2),F(1,2),F(1))]:
  p=(F(1),)
  for x in rr:p=mul(p,(-x,F(1)))
  out=roots(p,F(0),F(1));expected=sorted(set(x for x in rr if 0<x<1))
  assert len(out)==len(expected)
  for x,y in zip(out,expected):assert cmp(x,y)==0;tests+=1
 # Irreducible quartic and duplicate representations of its root.
 p=P([-1,0,0,0,2]);a=roots(p,F(0),F(1))[0];b=roots(mul(p,P([1,1])),F(0),F(1))[0]
 assert cmp(a,b)==0 and sign_at(p,a)==0 and sign_at(P([-4,5]),a)>0;tests+=3
 # The two isolated square-orientation parameters.
 p=P([1,-6,7]);rr=roots(p,F(0),F(1));assert len(rr)==2 and cmp(rr[0],rr[1])<0
 for x in rr:assert sign_at(p,x)==0;tests+=1
 return tests

def sq(x,y,c='1',s='0',side='1'):return {'x':str(x),'y':str(y),'cos':str(c),'sin':str(s),'side':str(side)}
inputs=here/'controls';inputs.mkdir(exist_ok=True)
root=here.parents[2]
e1=json.loads((root/'research/master/spatial-structure-20260924/inputs/e1v.json').read_text())
cases={
 'empty_container':({'L':'1','obstacles':[]},'feasible'),
 'too_small_container':({'L':'9/10','obstacles':[]},'infeasible'),
 'four_square_block':({'L':'11689/2500','obstacles':[sq(2,2,side=4)]},'infeasible'),
 'rotated_only':({'L':'9/2','centre_box':['199/100','201/100','199/100','201/100'],'obstacles':[sq('29/10','29/10')]},'feasible'),
 'isolated_quadratic':({'L':'4','centre_box':['2','2','2','2'],'obstacles':[sq('19/6',2),sq('9/8','9/8')]},'feasible'),
 'orientation_lens':({'L':'4','centre_box':['39/20','41/20','39/20','41/20'],'obstacles':[sq('3001/1000',2),sq('6997/5000','3501/1250','-3/5','4/5')]},'infeasible'),
 'E1V_missing15':({'L':e1['L'],'obstacles':[o for i,o in enumerate(e1['squares']) if i!=15]},'feasible'),
}
summary={'kernel_checks':kernel_controls(),'controls':{}}
for name,(data,expected) in cases.items():
 inp=inputs/(name+'.json');out=inputs/(name+'_result.json');inp.write_text(json.dumps(data,indent=2)+'\n')
 start=time.monotonic()
 try:
  p=subprocess.run([sys.executable,'-B',str(here/'solver.py'),str(inp),str(out)],capture_output=True,text=True,timeout=60)
 except subprocess.TimeoutExpired:
  result={'status':'inconclusive','complete':False,'reason':'predeclared 60 second wall-time cap'};out.write_text(json.dumps(result,indent=2)+'\n')
  summary['controls'][name]={'status':'inconclusive','complete':False};break
 else:
  (inputs/(name+'.stdout.txt')).write_text(p.stdout+p.stderr)
  if p.returncode:
   summary['controls'][name]={'status':'implementation_failure','returncode':p.returncode,'error':p.stderr};print(name,'IMPLEMENTATION FAILURE',p.stderr,flush=True);break
  result=json.loads(out.read_text());assert result['status']==expected,(name,result['status'],expected)
 summary['controls'][name]={'status':result['status'],'complete':result['complete'],'seconds':time.monotonic()-start,'stats':result.get('stats')}
 print(name,result['status'],result.get('stats'),flush=True)
(here/'CONTROL_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
