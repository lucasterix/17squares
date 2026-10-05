"""Nur eigene registrierte PIDs überwachen. Harte Wanduhrgrenze; keine fremden Prozesse anfassen."""
import datetime,json,os,time,re
from pathlib import Path
S=Path(os.environ['S']).resolve();deadline=datetime.datetime.fromisoformat('2026-10-03T01:55:35+00:00').timestamp();ticks=os.sysconf('SC_CLK_TCK');ledger={}
previous=S/'data/own_monitor.json'
if previous.exists():
 for rec in json.loads(previous.read_text()).get('ledger',[]):ledger[rec['key'] if 'key' in rec else str(rec['pid'])+':legacy']=rec
while True:
 live={}
 pending=[(int(line.split(maxsplit=1)[0]),line.split(maxsplit=1)[1]) for line in (S/'own_pids.txt').read_text().splitlines()];seen=set()
 while pending:
  pid,label=pending.pop(0)
  if pid in seen:continue
  seen.add(pid)
  try:
   if Path(f'/proc/{pid}/cwd').resolve()!=S:continue
   raw=Path(f'/proc/{pid}/stat').read_text();parts=raw[raw.rfind(')')+2:].split();start=parts[19];cpu=(int(parts[11])+int(parts[12]))/ticks
   key=f'{pid}:{start}';legacy=ledger.pop(str(pid)+':legacy',None);rec=ledger.setdefault(key,legacy or dict(pid=pid,label=label,cpu=0.,first_seen=time.time()));rec['key']=key;rec['cpu']=max(rec['cpu'],cpu);live[pid]=label
   if 'pilot_index' not in rec:
    match=re.search(r'(?:adaptive_|pool_|robust_|radius[23]_|angular_|persistent_|census_|A|AP)([0-4])',label)
    if match:rec['pilot_index']=match[1]
    elif '/child' in label:
     match=re.search(r'(?:AP|A|B)([0-4])',Path(f'/proc/{pid}/cmdline').read_bytes().replace(b'\0',b' ').decode(errors='replace'))
     if match:rec['pilot_index']=match[1]
   for child in Path(f'/proc/{pid}/task/{pid}/children').read_text().split():pending.append((int(child),label+'/child'))
  except (FileNotFoundError,ProcessLookupError,PermissionError):continue
 by_index={}
 for rec in ledger.values():
  m=re.search(r'(?:adaptive_|pool_|robust_|radius[23]_|angular_|persistent_|census_|A|AP)([0-4])',rec['label']);index=rec.get('pilot_index',m[1] if m else None)
  if index is not None:by_index[index]=by_index.get(index,0.)+rec['cpu']
 report=dict(deadline_utc=datetime.datetime.fromtimestamp(deadline,datetime.timezone.utc).isoformat(),timestamp=time.time(),ledger=list(ledger.values()),live=live,cpu_observed=sum(r['cpu'] for r in ledger.values()),cpu_by_index=by_index,scope='Beobachtete eigene CPU inklusive registrierter Kinder; abgeschlossene frühe Piloten separat in Logs.')
 temp=S/'data/own_monitor.tmp';temp.write_text(json.dumps(report,indent=2));temp.replace(S/'data/own_monitor.json')
 if time.time()>=deadline or report['cpu_observed']>=280*3600 or any(v>=19*3600 for v in by_index.values()):
  for pid in sorted(live,reverse=True):
   try:
    if Path(f'/proc/{pid}/cwd').resolve()==S:os.kill(pid,15)
   except (FileNotFoundError,ProcessLookupError,PermissionError):pass
  (S/'data/deadline_stop.json').write_text(json.dumps(report,indent=2));break
 time.sleep(5)
