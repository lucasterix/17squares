# cond_vgmin.py -- g9 (attempt D): run verify_globalmin.py (path B) for a pure-class exclusion ONLY if the path-A table
# already shows 17*min > M for that class (kvec_check exit 0); otherwise report 'skipped' (exit 1).
# usage: cond_vgmin.py LABEL CLASS      (bundle out/lp/LABEL_bundle.json, table tables/LABEL.json, n = 6)
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
lab, k = sys.argv[1], int(sys.argv[2])
kv = ['0'] * 4; kv[k] = '17'
r = subprocess.run([PY, os.path.join(HERE, 'src', 'kvec_check.py'), '--tables', os.path.join(HERE, 'tables', lab + '.json'),
                    '--n', '6', '--kvec', ','.join(kv)], capture_output=True, text=True)
print(r.stdout.strip()[-400:])
if r.returncode != 0:
    print(json.dumps(dict(status='skipped', reason='kvec_check exit %d' % r.returncode)))
    sys.exit(1)
M = int(json.load(open(os.path.join(HERE, 'tables', lab + '.json')))['M'])
need = M // 17 + 1
r2 = subprocess.run([PY, os.path.join(HERE, 'src', 'verify_globalmin.py'), '--bundle', os.path.join(HERE, 'out', 'lp', lab + '_bundle.json'),
                     '--tables', os.path.join(HERE, 'tables', lab + '.json'), '--n', '6', '--classes', str(k), '--need', str(need)],
                    capture_output=True, text=True)
print(r2.stdout.strip()[-600:])
sys.exit(r2.returncode)
