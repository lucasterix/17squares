"""mutate_check.py -- negative controls for check_coverage3.py (worker coverage-map-v3).
Each mutation of coverage3.json must make the checker report FAILURES.  Mutated copies are
written to the directory given as argv[1] (default: this directory's mut/ subfolder).
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 mutate_check.py [OUTDIR]
"""
import sys
sys.dont_write_bytecode = True
import os, json, copy, subprocess
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'mut')
os.makedirs(OUT, exist_ok=True)
base = json.load(open(os.path.join(HERE, 'coverage3.json')))


def m1(d):
    d['per_k_thresholds']['L0']['5']['T_star_1e4'] += 1
    d['per_k_thresholds']['L0']['5']['true_survivor_1e4'] += 1


def m2(d):
    e = d['tau2_staircases']['L0H']['3']['9.5']
    e['x_excl_centi'] += 1
    e['true_survivor_centi'] += 1


def m3(d):
    a, b = d['width_thresholds_deg']['CM9 w=2289/2000']
    d['width_thresholds_deg']['CM9 w=2289/2000'] = [str(Fr(a) + Fr(1, 10 ** 7)), str(Fr(b) + Fr(1, 10 ** 7))]


def m4(d):
    d['requirement_tables']['L1H']['10']['5'] += 1


def m5(d):
    k = list(d['packings'])[0]
    d['packings'][k]['possibly_excluded_by_L0'] = ['CM9']


def m6(d):
    d['per_k_thresholds']['L1']['3']['T_star_1e4'] += 50
    d['per_k_thresholds']['L1']['3']['true_survivor_1e4'] += 50


res = []
for f in (m1, m2, m3, m4, m5, m6):
    d = copy.deepcopy(base)
    f(d)
    path = os.path.join(OUT, 'coverage3_%s.json' % f.__name__)
    json.dump(d, open(path, 'w'))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_coverage3.py'), path],
                       capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
    fails = [l for l in r.stdout.splitlines() if l.startswith('FAIL')][:3]
    res.append((f.__name__, r.returncode, last, fails))
    print(f.__name__, r.returncode, last, fails)
print('MUTATION CONTROLS:', 'ALL DETECTED' if all(x[1] != 0 for x in res) else 'SOME MISSED')
