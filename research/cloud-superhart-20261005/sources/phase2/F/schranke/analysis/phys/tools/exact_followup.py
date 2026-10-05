"""Eigene neue positive Gewichte prüfen und als partielle Überdeckung sammeln."""
import datetime,json,os,resource,subprocess,time
from pathlib import Path
S=Path(os.environ['S']);specs=[(0,'radius3'),(3,'radius3'),(2,'radius2warm'),(0,'support4'),(3,'support4'),(2,'support2')];pending=specs.copy();running=[];reports=[];cpu=time.process_time();r0=resource.getrusage(resource.RUSAGE_CHILDREN);cutoff=datetime.datetime.fromisoformat('2026-10-03T01:55:35+00:00').timestamp()-1800
def save():
 r=resource.getrusage(resource.RUSAGE_CHILDREN);(S/'data/exact_followup.json').write_text(json.dumps(dict(pending=pending,running=[dict(index=i,label=l,pid=p.pid) for i,l,p,f in running],reports=reports,cpu=time.process_time()-cpu+r.ru_utime+r.ru_stime-r0.ru_utime-r0.ru_stime),indent=2))
while pending or running:
 for index,label in list(pending):
  if time.time()>cutoff:reports.append(dict(index=index,label=label,status='NOT_STARTED_DEADLINE_RESERVE'));pending.remove((index,label));continue
  if len(running)>=3:break
  path=S/'data'/f'robust_{index}_{label}.json'
  try:d=json.load(open(path))
  except (OSError,ValueError):continue
  pending.remove((index,label))
  if d['seed_margin']<=1e-5:reports.append(dict(index=index,label=label,status='NO_POSITIVE_SEED'));continue
  f=open(S/'logs'/f'exact_{index}_{label}.log','w');env=dict(os.environ,ENVSH=str(S/'env.sh'));p=subprocess.Popen(['nice','-n','15','bash',str(S/'tools/cert_batch.sh'),d['state']],stdout=f,stderr=subprocess.STDOUT,cwd=S,env=env)
  with open(S/'own_pids.txt','a') as reg:reg.write(f'{p.pid} AP{index}_{label}_exact\n')
  running.append((index,label,p,f));save()
 for index,label,p,f in list(running):
  if p.poll() is None:continue
  f.close();running.remove((index,label,p,f));d=json.load(open(S/'data'/f'robust_{index}_{label}.json'));base=Path(d['state']).stem
  try:
   v=json.load(open(S/'certs'/f'{base}_verify.json'));j=json.load(open(S/'certs'/f'{base}_js_out.json'));assert v['status']==j['status']=='PASS'
   cmds=[[os.environ['PY'],str(S/'tools/pool_leaf_package.py'),str(index),d['state']],['node',str(S/'tools/verify_pool_leaf.js'),str(S/'data'/f'{base}_multi_profile.json')],[os.environ['PY'],str(S/'tools/profile_replay.py'),'--build',str(index),'--state',d['state']]]
   for cmd in cmds:
    q=subprocess.run(cmd,capture_output=True,text=True,cwd=S);assert q.returncode==0,q.stderr;print(q.stdout.strip(),flush=True)
   reports.append(dict(index=index,label=label,status='PASS_GEOMETRY_BIGINT_REPLAY',base=base))
  except Exception as e:reports.append(dict(index=index,label=label,status='CHECK_OR_PACKAGE_ERROR',reason=str(e)))
  save()
 save()
 if pending or running:time.sleep(10)
save()
