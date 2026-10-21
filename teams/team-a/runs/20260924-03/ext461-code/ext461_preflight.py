#!/usr/bin/env python3
"""ext461-code preflight (our own code, stdlib only). Executes NO EXT461 code.

Checks, before any external execution, that the fresh copy SRC of the pinned
release is byte-exact, free of caches/hooks, that the upstream JS source is the
pinned file, that the venv is isolated, and records node/python identities.
It runs only two interpreters with trivial probes: the venv python with a
sys.path probe (no third-party import) and `node --version`.

Usage:
  /opt/homebrew/bin/python3 ext461_preflight.py --src SRC --venv VENV \
      --source-js JS --bin BIN --cwd CWD --home HOME --tmp TMP \
      --verify-out OUTDIR --record RECORD.json
Exit 0 and prints PREFLIGHT PASS only if every check holds.
"""
import argparse, hashlib, json, os, subprocess, sys

sys.dont_write_bytecode = True  # never write __pycache__ into the ext461-code directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ext461_guard import clean_env  # our own module

PIN_COMMIT = 'a499e2c739ce7853fa04c8bcdc85caf1c2b01b37'
MANIFEST_SHA = '0b200b9ea5ae55cb4be66e06868919e650179c528911f414213959c22d719eb7'
CERT_SHA = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
SOURCE_SHA = '63e858e28c4dee40f5763a832e1cfdf1f1fce3a1e5c632d087525bf1ee20ed14'
RESULT_SHA = 'b145b1ebbb2d3a0dccba62ee7b5ed64403bf0542ce5e8ee87113977df917faa4'
VENV_ENTRIES = {'llvmlite', 'llvmlite-0.49.0.dist-info', 'numba', 'numba-0.67.0.dist-info',
                'numpy', 'numpy-2.3.5.dist-info', 'pip', 'pip-25.0.1.dist-info'}
FORBIDDEN = {'.cache', '__pycache__', '.replay-runs', '.numba_config.yaml', 'package.json', 'node_modules', '.venv'}


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def tree(src):
    files, bad = [], []
    for d, ds, fs in os.walk(src):
        if '.git' in ds:
            ds.remove('.git')
        for n in ds + fs:
            if n in FORBIDDEN or n.endswith('.pyc'):
                bad.append(os.path.relpath(os.path.join(d, n), src))
        for n in fs:
            files.append(os.path.relpath(os.path.join(d, n), src))
    return sorted(files), sorted(bad)


def main():
    ap = argparse.ArgumentParser()
    for k in ('src', 'venv', 'source-js', 'bin', 'cwd', 'home', 'tmp', 'verify-out', 'record'):
        ap.add_argument('--' + k, required=True)
    a = ap.parse_args()
    fails, rec = [], {'pin_commit': PIN_COMMIT}

    def check(ok, msg):
        if not ok:
            fails.append(msg)

    # 1. Byte-exact release copy.
    files, bad = tree(a.src)
    check(not bad, 'forbidden cache/hook paths in src: %s' % bad)
    man_path = os.path.join(a.src, 'MANIFEST.json')
    check(sha(man_path) == MANIFEST_SHA, 'MANIFEST.json differs from pinned bytes')
    man = json.load(open(man_path))
    names = [e['path'] for e in man['files']]
    check(len(set(names)) == len(names) == 81, 'manifest entry count/duplicates')
    check(set(files) == set(names) | {'MANIFEST.json'}, 'src file set differs from manifest: extra=%s missing=%s'
          % (sorted(set(files) - set(names) - {'MANIFEST.json'}), sorted(set(names) - set(files))))
    for e in man['files']:
        p = os.path.join(a.src, e['path'])
        if os.path.isfile(p):
            b = open(p, 'rb').read()
            check(len(b) == e['bytes'] and hashlib.sha256(b).hexdigest() == e['sha256'], 'hash mismatch ' + e['path'])
    check(sha(os.path.join(a.src, 'global-certificate.json')) == CERT_SHA, 'certificate sha')
    rec['src_files'] = len(files)
    # 2. Upstream JS source.
    check(sha(a.source_js) == SOURCE_SHA and os.path.getsize(a.source_js) == 5594, 'upstream JS source sha/size')
    # 3. Venv isolation (file-level).
    cfg = open(os.path.join(a.venv, 'pyvenv.cfg')).read()
    rec['pyvenv_cfg'] = cfg.strip().splitlines()
    check('include-system-site-packages = false' in cfg, 'venv includes system site-packages')
    sp = os.path.join(a.venv, 'lib', 'python3.12', 'site-packages')
    entries = set(os.listdir(sp))
    check(entries == VENV_ENTRIES, 'unexpected venv site-packages entries: %s' % sorted(entries ^ VENV_ENTRIES))
    # 4. Interpreter probes in the SAME whitelisted environment as the guard.
    env = clean_env(a.home, a.tmp, a.bin)
    probe = ('import sys,json,importlib.util as u;print(json.dumps({"version":sys.version,"executable":sys.executable,'
             '"prefix":sys.prefix,"base_prefix":sys.base_prefix,"path":sys.path,"optimize":sys.flags.optimize,'
             '"yaml_importable":u.find_spec("yaml") is not None}))')
    py = os.path.join(a.venv, 'bin', 'python')
    r = subprocess.run([py, '-c', probe], cwd=a.cwd, env=env, capture_output=True, text=True, timeout=60)
    check(r.returncode == 0, 'venv probe failed: ' + r.stderr[-300:])
    if r.returncode == 0:
        pr = json.loads(r.stdout)
        rec['venv_probe'] = pr
        check(pr['version'].startswith('3.12.13'), 'venv python version')
        check(pr['optimize'] == 0, 'python optimize flag set')
        check(not pr['yaml_importable'], 'yaml importable inside venv (numba would read .numba_config.yaml)')
        check(all(not p.startswith(pr['base_prefix']) or 'site-packages' not in p for p in pr['path']),
              'base interpreter site-packages on sys.path')
    node = os.path.join(a.bin, 'node')
    real = os.path.realpath(node)
    rec['node'] = {'link': node, 'realpath': real, 'sha256': sha(real)}
    r = subprocess.run(['node', '--version'], cwd=a.cwd, env=env, capture_output=True, text=True, timeout=60)
    rec['node']['version'] = r.stdout.strip()
    check(r.returncode == 0 and r.stdout.strip() == 'v26.0.0', 'node version (expected v26.0.0 locally)')
    check(sorted(os.listdir(a.bin)) == ['node'], 'bin dir must contain only the node link')
    # 5. Fresh directories.
    check(os.listdir(a.cwd) == [], 'cwd not empty')
    check(not os.path.exists(a.verify_out), 'verify output directory already exists (must be fresh)')
    rec['fails'] = fails
    rec['status'] = 'PREFLIGHT PASS' if not fails else 'PREFLIGHT FAIL'
    with open(a.record, 'w') as f:
        json.dump(rec, f, indent=1)
        f.write('\n')
    print(rec['status'])
    for m in fails:
        print('  FAIL: ' + m)
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
