from pathlib import Path
import subprocess,sys,json,time
p=Path(__file__).resolve().parent
spec=json.loads((p/'spec.json').read_text());spec[0][-1]='1/8'
(p/'spec_narrow.json').write_text(json.dumps(spec)+'\n')
start=time.time()
r=subprocess.run([sys.executable,'-u',str(p/'code/pocket.py'),str(p/'pilot_narrow_raw.jsonl'),json.dumps(spec)],stdout=(p/'production_narrow.log').open('w'),stderr=subprocess.STDOUT,timeout=180)
(p/'RUN_NARROW.json').write_text(json.dumps({'exit_code':r.returncode,'wall_seconds':time.time()-start})+'\n')
raise SystemExit(r.returncode)
