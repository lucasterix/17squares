"""Positive infrastructure control, explicitly outside the nine primary cases."""
import json,copy,time
from branch_core import P,S,load,make,verify,F
t0,w0=time.process_time(),time.monotonic();boxes,_=load()
box=boxes['axis4_loose'];model=make(box,{'terms':[]})
old=next(json.loads(s) for s in (S/'certificates.jsonl').read_text().splitlines()
         if json.loads(s)['id']=='axis4_loose')
pos={'kind':'NO_MINIMIZER_BRANCH','branch':[],'v':old['v']}
ok,detail=verify(model,(),pos,len(box['sq']))
controls=[{'type':'positive_loose_grid_calibration','accepted':ok,'detail':detail}]
for mode in ('reverse','zero','zero_L','wrong_branch_binding'):
    bad=copy.deepcopy(pos)
    if mode=='reverse':bad['v']=[str(-F(x)) for x in bad['v']]
    if mode=='zero':bad['v']=['0']*(len(bad['v'])-1)+['-1']
    if mode=='zero_L':bad['v'][-1]='0'
    if mode=='wrong_branch_binding':bad['branch']=[[0,1,0]]
    accepted,reason=verify(model,(),bad,len(box['sq']))
    controls.append({'type':mode,'rejected':not accepted,'reason':reason})
r={'ok':ok and all(x['rejected'] for x in controls[1:]),
   'scope':'Infrastructure calibration only; no extra primary closure',
   'controls':controls,'cpu_s':time.process_time()-t0,'wall_s':time.monotonic()-w0}
(P/'BRANCH_CONTROLS.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
raise SystemExit(0 if r['ok'] else 1)
