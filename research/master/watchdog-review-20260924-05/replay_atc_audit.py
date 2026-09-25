"""Replay selected unmodified audit files in an isolated temporary tree."""
from pathlib import Path
import json,hashlib,subprocess,tempfile,shutil,sys
HERE=Path(__file__).resolve().parent


def main():
    for row in json.loads((HERE/'INPUTS.json').read_text()):
        assert hashlib.sha256((HERE/row['local_path']).read_bytes()).hexdigest()==row['sha256']
    results=[]
    with tempfile.TemporaryDirectory(prefix='atc-master-replay-') as tmp:
        target=Path(tmp)/'inputs'
        shutil.copytree(HERE/'inputs',target)
        folder=target/'teams/team-a/runs/20260924-08/xaudit-interaction'
        for script,lastline in [('xa_lemma.py','XA LEMMA PASS'),('xa_cuts.py','XA CUTS PASS')]:
            r=subprocess.run([sys.executable,str(folder/script)],cwd=target,
                             text=True,capture_output=True,timeout=120)
            (HERE/(script+'.stdout.txt')).write_text(r.stdout)
            if r.returncode!=0 or not r.stdout.strip().endswith(lastline):
                raise RuntimeError(script+': '+r.stdout+'\n'+r.stderr)
            results.append({'script':script,'sha256':hashlib.sha256((folder/script).read_bytes()).hexdigest(),
                            'exit_code':r.returncode,'last_line':lastline})
            print(lastline,flush=True)
    (HERE/'ATC_REPLAY.json').write_text(json.dumps({'status':'SELECTED_UNMODIFIED_NONAUTHOR_REPLAYS_PASS',
        'runs':results,'scope':'Elementary numeric/control checks and all 24 counting certificates; no full fixed-tilt box search or continuum tilt-box pilot replay.'},indent=2)+'\n')


if __name__=='__main__':
    main()
