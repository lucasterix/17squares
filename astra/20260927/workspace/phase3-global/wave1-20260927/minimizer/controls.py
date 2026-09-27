from pathlib import Path
import json,time,copy
from fractions import Fraction as F
from checker import verify
P=Path(__file__).resolve().parent;t0=time.process_time();w0=time.monotonic()
boxes={b['id']:b for b in json.loads((P/'FAMILY.json').read_text())['boxes']};cs={c['id']:c for c in map(json.loads,(P/'certificates.jsonl').read_text().splitlines())}
res=[]
def run(name,b,c,expected):
 ok,d=verify(b,c);res.append({'name':name,'expected_accept':expected,'accepted':ok,'pass':ok==expected,'detail':d})
for id in ['transit0_ownL','transit60_ownL','transit120_ownL']:
 b=boxes[id];c=cs[id];run(id+'_positive',b,c,True)
 bad=copy.deepcopy(c);bad['v']=[str(-F(x)) for x in c['v'][:-1]]+['-1'];run(id+'_reverse_pose_velocity',b,bad,False)
 bad=copy.deepcopy(c);bad['v'][-1]='0';run(id+'_no_L_descent',b,bad,False)
 # Correct direction copied into pre-frozen primary box of same historical pose: forbidden scope extension.
 run(id+'_promote_to_primary',boxes[id.replace('_ownL','_narrow')],c,False)
 bad=copy.deepcopy(c);bad['v']=['0']*(len(c['v'])-1)+['-1'];run(id+'_zero_pose_velocity',b,bad,False)
res={'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0,'all_pass':all(r['pass'] for r in res),'checks':res}
(P/'CONTROLS.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:res[k] for k in ['cpu_s','wall_s','all_pass']}));raise SystemExit(0 if res['all_pass'] else 1)
