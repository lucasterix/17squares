#!/usr/bin/env python3
"""One bounded replay of the unchanged independent GDEF control script."""
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = HERE / 'inputs/check_addenda.py'


def verify_inputs():
    p = json.loads((HERE / 'PROVENANCE.json').read_text())
    for name, x in p['source_snapshots'].items():
        raw = (HERE / 'inputs' / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == x['sha256']
        assert raw == subprocess.check_output(
            ['git', 'show', x['source_commit'] + ':' + x['source_path']], cwd=ROOT)
    for x in p['checker_read_inputs']:
        raw = subprocess.check_output(
            ['git', 'show', x['source_commit'] + ':' + x['source_path']], cwd=ROOT)
        assert len(raw) == x['bytes'] and hashlib.sha256(raw).hexdigest() == x['sha256']


def child():
    resource.setrlimit(resource.RLIMIT_CPU, (45, 45))
    spec = importlib.util.spec_from_file_location('independent_gdef_controls', SOURCE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.ROOT, mod.HERE = ROOT, HERE
    try:
        mod.main()
    finally:
        (HERE / 'REPLAY.log').write_text('\n'.join(mod.LOG) + '\n')


if __name__ == '__main__':
    if sys.argv[1:] == ['--child']:
        child()
    else:
        verify_inputs()
        start = time.monotonic()
        cpu0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        with (HERE / 'STDOUT.log').open('w') as out, (HERE / 'STDERR.log').open('w') as err:
            try:
                run = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--child'],
                                     cwd=ROOT, stdout=out, stderr=err, timeout=60)
                rc = run.returncode
            except subprocess.TimeoutExpired:
                rc = 'elapsed_cap'
        cpu1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        elapsed = time.monotonic() - start
        ok = rc == 0 and (HERE / 'REPLAY.log').read_text().endswith('GDEF ADDENDA CHECKS PASS\n')
        data = {'exit_code': rc, 'pass': ok, 'elapsed_seconds': elapsed,
                'cpu_seconds': cpu1.ru_utime + cpu1.ru_stime - cpu0.ru_utime - cpu0.ru_stime,
                'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                'scope': 'Exact controls and finite sanity samples; analytic proofs audited separately.'}
        (HERE / 'REPLAY.json').write_text(json.dumps(data, indent=2) + '\n')
        print(json.dumps(data))
        sys.exit(0 if ok else 1)
