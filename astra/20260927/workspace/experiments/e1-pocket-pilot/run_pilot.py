from pathlib import Path
import subprocess,sys,json,time
p=Path(__file__).resolve().parent
start=time.time()
r=subprocess.run([sys.executable,'-u',str(p/'code/pocket.py'),str(p/'pilot_raw.jsonl'),(p/'spec.json').read_text()],stdout=(p/'production.log').open('w'),stderr=subprocess.STDOUT,timeout=180)
(p/'RUN.json').write_text(json.dumps({'exit_code':r.returncode,'wall_seconds':time.time()-start})+'\n')
raise SystemExit(r.returncode)
