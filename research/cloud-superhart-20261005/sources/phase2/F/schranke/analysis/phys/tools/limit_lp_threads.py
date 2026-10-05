"""Nur eigene laufende LP-Arbeiter: alle internen Threads auf einen CPU-Kern."""
import json,os
from pathlib import Path
S=Path(os.environ['S']).resolve();m=json.load(open(S/'data/own_monitor.json'));cores=sorted(os.sched_getaffinity(0));reports=[];jobs=(b'tools/robust_pool.py',b'tools/node_init.py',b'tools/persistent_pool.py',b'tools/angular_capacity_lp.py')
for pidstr in m['live']:
 pid=int(pidstr)
 try:
  q=Path(f'/proc/{pid}');assert (q/'cwd').resolve()==S;cmd=(q/'cmdline').read_bytes()
  if not any(job in cmd for job in jobs):continue
  tids=[int(p.name) for p in (q/'task').iterdir()];core=cores[len(reports)%len(cores)]
  for tid in tids:os.sched_setaffinity(tid,{core})
  reports.append(dict(pid=pid,threads=len(tids),cpu_core=core,status='OWN_LP_LIMITED_TO_ONE_CPU'))
 except (OSError,AssertionError):continue
(S/'data/thread_caps.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports))
