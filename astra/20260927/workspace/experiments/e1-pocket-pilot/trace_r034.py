from pathlib import Path
from fractions import Fraction as F
import json,sys,importlib.util
p=Path(__file__).parent
spec=importlib.util.spec_from_file_location('checker_r034',p/'check_loc_r034.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
d=[json.loads(l) for l in (p/'pilot_narrow_r034.jsonl').read_text().splitlines()]
h,r=d
seen={}
def trace(frame,event,arg):
 if frame.f_code.co_name=='check_tile' and event=='return':
  z=frame.f_locals
  if 'worst' in z:
   vals=[]
   for q in m.CORE:
    for ci,c in enumerate('xy'):
     j=m.vx(q,c);diff=(m.I.q(z['ref'][j])-z['pos'][q][ci]).absI().upper_frac()
     vals.append({'square':q,'axis':c,'index':j,'recomputed_W':str(z['W'][j]),'recorded_last_W':r['rounds'][-1][j],'reference_offset':str(diff),'total':str(z['W'][j]+diff),'total_float':float(z['W'][j]+diff)})
   seen.update(worst=str(z['worst']),ranked=sorted(vals,key=lambda v:-v['total_float']),n_rounds=z['nrounds'],alive=z['alive'])
 return trace
sys.settrace(trace)
ok,msg=m.check_tile(r,m.load_e1(),m.I.q(F(h['uloc'])),mode='loc')
sys.settrace(None)
seen.update(ok=ok,message=msg)
(p/'R034_TRACE.json').write_text(json.dumps(seen,indent=2)+'\n')
print(json.dumps({'ok':ok,'message':msg,'worst':seen.get('worst'),'top':seen.get('ranked',[None])[0]}))
