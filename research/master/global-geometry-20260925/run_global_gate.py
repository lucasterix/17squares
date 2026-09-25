"""One bounded complete-scope attempt, not a proof until all rows pass.

Two processes maximum; 1000 elapsed seconds maximum. Any failed row aborts
that range. Existing accepted computations are not repeated at their old L.
"""
import concurrent.futures
import hashlib
import json
import subprocess
import time
from pathlib import Path

BASE=Path(__file__).resolve().parent
CERT=BASE/'candidate_46198.json'
NODE='/Users/lucas/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
OUT=BASE/'global_gate';OUT.mkdir(exist_ok=True)
sha=hashlib.sha256(CERT.read_bytes()).hexdigest()
start=time.monotonic()
def run(bounds):
    a,b=bounds;stem=OUT/f'range-{a}-{b}'
    cmd=[NODE,str(BASE/'scan_bounded_L.js'),'--certificate',str(CERT),
         '--expected-sha',sha,'--A','99853/100000','--measure','combined',
         '--start',str(a),'--stop',str(b)]
    with stem.with_suffix('.json').open('w') as stdout,stem.with_suffix('.stderr.txt').open('w') as stderr:
        try:
            p=subprocess.run(cmd,stdout=stdout,stderr=stderr,timeout=1000)
            code=p.returncode;timeout=False
        except subprocess.TimeoutExpired:
            code=None;timeout=True
    record=dict(range=[a,b],command=cmd,exit_code=code,timeout=timeout)
    stem.with_suffix('.run.json').write_text(json.dumps(record,indent=2)+'\n')
    return record
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    records=list(pool.map(run,[(0,3926),(3926,7853)]))
result=dict(kind='bounded_exact_attempt_requires_complete_coverage_and_audit',
            certificate_sha256=sha,elapsed_seconds=time.monotonic()-start,runs=records)
(OUT/'RUN.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
