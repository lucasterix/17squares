"""Eigene Prüfresultate einsammeln; keine fremden Zustände ändern."""
import json,os,resource,subprocess,time
from pathlib import Path
S=Path(os.environ['S']);cpu=time.process_time();start=resource.getrusage(resource.RUSAGE_CHILDREN);pending=[(2,'f9_c4_AP2_robust'),(0,'f10_c3_AP0_radius2'),(3,'f10_c3_AP3_radius2'),(2,'f9_c4_AP2_radius2')];reports=[]
while pending:
 for index,base in list(pending):
  try:v=json.load(open(S/'certs'/f'{base}_verify.json'));j=json.load(open(S/'certs'/f'{base}_js_out.json'))
  except (OSError,ValueError):continue
  if v['status']!='PASS' or j['status']!='PASS':reports.append(dict(base=base,status='GEOMETRIC_CHECK_FAIL'));pending.remove((index,base));continue
  state=S/'state'/f'{base}.pkl';commands=[[os.environ['PY'],str(S/'tools/pool_leaf_package.py'),str(index),str(state)],['node',str(S/'tools/verify_pool_leaf.js'),str(S/'data'/f'{base}_multi_profile.json')],[os.environ['PY'],str(S/'tools/profile_replay.py'),'--build',str(index),'--state',str(state)]]
  try:
   for cmd in commands:
    p=subprocess.run(cmd,capture_output=True,text=True,cwd=S);assert p.returncode==0,p.stderr;print(p.stdout.strip(),flush=True)
   reports.append(dict(base=base,status='PASS_PACKAGE_BIGINT_REPLAY'))
  except Exception as e:reports.append(dict(base=base,status='PACKAGE_ERROR',reason=str(e)))
  pending.remove((index,base));(S/'data/exact_gather.json').write_text(json.dumps(dict(reports=reports,pending=pending),indent=2))
 if pending:time.sleep(10)
end=resource.getrusage(resource.RUSAGE_CHILDREN);(S/'data/exact_gather.json').write_text(json.dumps(dict(reports=reports,pending=[],cpu=time.process_time()-cpu+end.ru_utime+end.ru_stime-start.ru_utime-start.ru_stime),indent=2))
