"""run the independent checkers on every certificate of g10; writes logs/checks.jsonl (one record per certificate,
with exit code, sha256 and the checker's summary).  usage: verify_all.py [glob ...]"""
import sys
import os
import glob
import json
import hashlib
import subprocess
import time

PY = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
B = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover/g10work'
args = sys.argv[1:]
recheck_failed = '--recheck-failed' in args      # attempt 3: re-run certificates whose LATEST record has exit != 0
args = [a for a in args if a != '--recheck-failed']
pats = args or ['certs/node_*.json', 'certs/chain2/*.json', 'certs/chain_symm/*.json', 'certs/annulus_*.json']
out = B + '/logs/checks.jsonl'
done = set()
latest = {}
if os.path.exists(out):
    for l in open(out):
        r = json.loads(l)
        done.add((r['path'], r['sha256']))
        latest[(r['path'], r['sha256'])] = r['exit']
if recheck_failed:
    done = set(k for k in done if latest.get(k) == 0)
n_ok = n_bad = 0
for pat in pats:
    for fn in sorted(glob.glob(B + '/' + pat)):
        rel = os.path.relpath(fn, B)
        h = hashlib.sha256(open(fn, 'rb').read()).hexdigest()
        if (rel, h) in done:
            continue
        kind = json.load(open(fn)).get('kind', 'node')
        chk = B + ('/check2/check_chain.py' if kind == 'chain' else '/check2/check_node.py')
        t = time.time()
        p = subprocess.run([PY, chk, fn], capture_output=True, text=True)
        try:
            summ = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            summ = {'raw': p.stdout[-300:] + p.stderr[-300:]}
        rec = {'path': rel, 'sha256': h, 'kind': kind, 'exit': p.returncode, 'time': round(time.time() - t, 2),
               'summary': summ}
        with open(out, 'a') as f:
            f.write(json.dumps(rec) + '\n')
        if p.returncode == 0:
            n_ok += 1
        else:
            n_bad += 1
        print(rel, 'exit', p.returncode, flush=True)
print(json.dumps({'checked_now_ok': n_ok, 'checked_now_bad': n_bad}))
