# controls.py -- g9: negative controls for verify.py (each tamper must be rejected with exit 3; the
# untampered pair must pass with exit 0).  Usage: python controls.py <label> <n>
import sys, os, json, copy, subprocess, hashlib
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
lab, n = sys.argv[1], int(sys.argv[2])
B = os.path.join(HERE, 'out', 'lp', lab + '_bundle.json')
TB = os.path.join(HERE, 'tables', lab + '.json')
OUT = os.path.join(HERE, 'out', 'controls', lab)
os.makedirs(OUT, exist_ok=True)
cert = json.load(open(B))
tab = json.load(open(TB))
key = 'n%d' % n


def write(obj, name):
    p = os.path.join(OUT, name)
    raw = json.dumps(obj, separators=(',', ':')).encode()
    open(p, 'wb').write(raw)
    return p, hashlib.sha256(raw).hexdigest()


def run(bundle, table, extra=()):
    r = subprocess.run([PY, os.path.join(HERE, 'src', 'verify.py'), '--bundle', bundle, '--tables', table, '--n', str(n),
                        '--nsample', '4'] + list(extra), capture_output=True, text=True)
    return r.returncode, (r.stdout.strip().splitlines() or [''])[-1][:200]


res = []
# 0. positive control
res.append(('untampered', run(B, TB)))
# 1. class-table entry +1 (re-assembly must fail)
t1 = copy.deepcopy(tab); t1[key]['cls'][0][0] += 1
p1, _ = write(t1, 't1_table.json'); res.append(('cls entry +1', run(B, p1, ['--skip_b'])))
# 2. binding per-interval entry -1 with consistent class tables (path B must fail)
t2 = copy.deepcopy(tab)
per = t2[key]['per_interval']
# binding entry of class 0 at quadrant cell 0 (argmin over its intervals)
vals = sorted((v[0], int(I)) for I, v in per.items() if v[0] is not None)
vmin, Imin = vals[0]
per[str(Imin)][0] = vmin - 1
for kap in range(4):
    for k, v in enumerate(t2[key]['cls'][kap]):
        if v == vmin:
            t2[key]['cls'][kap][k] = vmin - 1
    for k, v in enumerate(t2[key]['uns'][kap]):
        if v == vmin:
            t2[key]['uns'][kap][k] = vmin - 1
t2[key]['all'] = [vmin - 1 if v == vmin else v for v in t2[key]['all']]
p2, _ = write(t2, 't2_table.json')
r2 = subprocess.run([PY, os.path.join(HERE, 'src', 'verify.py'), '--bundle', B, '--tables', p2, '--n', str(n), '--nsample', '40'],
                    capture_output=True, text=True)
res.append(('binding per-interval -1 (path B)', (r2.returncode, r2.stdout.strip()[-200:])))
# 3. bundle weight +1 (sha mismatch; with sha updated: budget mismatch)
c3 = copy.deepcopy(cert); c3['threshold_orbits'][0]['weight'] += 1
p3, sha3 = write(c3, 'c3_bundle.json')
res.append(('weight +1 (sha)', run(p3, TB, ['--skip_b'])))
t3 = copy.deepcopy(tab); t3['bundle_sha256'] = sha3
p3t, _ = write(t3, 't3_table.json')
res.append(('weight +1 (sha updated -> budget)', run(p3, p3t, ['--skip_b'])))
# 4. drop one D4 image of a rule orbit, budget recomputed (D4 closure must fail)
c4 = copy.deepcopy(cert)
e = next(e for e in c4['threshold_orbits'] if len(e['sets']) == 8)
e['sets'] = e['sets'][:-1]
bud = 0
for ee in c4['threshold_orbits']:
    nn = len(ee['sets'][0])
    per_img = 1 if 'winning_masks' in ee else sum(ee.get('coefficients', [1] * nn)) // ee['threshold']
    bud += ee['weight'] * per_img * len(ee['sets'])
c4['budget_units'] = bud
p4, sha4 = write(c4, 'c4_bundle.json')
t4 = copy.deepcopy(tab); t4['bundle_sha256'] = sha4; t4['M'] = bud; t4[key]['M'] = bud
p4t, _ = write(t4, 't4_table.json')
res.append(('drop D4 image, budget recomputed', run(p4, p4t, ['--skip_b'])))
# 5. inflated tables (x2, consistent) -> E1 control must reject (only when T >= T_U)
t5 = copy.deepcopy(tab)
for I in t5[key]['per_interval']:
    t5[key]['per_interval'][I] = [None if v is None else 2 * v for v in t5[key]['per_interval'][I]]
for kap in range(4):
    t5[key]['cls'][kap] = [None if v is None else 2 * v for v in t5[key]['cls'][kap]]
    t5[key]['uns'][kap] = [None if v is None else 2 * v for v in t5[key]['uns'][kap]]
t5[key]['all'] = [None if v is None else 2 * v for v in t5[key]['all']]
p5, _ = write(t5, 't5_table.json')
res.append(('tables x2 (E1 control)', run(B, p5, ['--skip_b'])))
ok = res[0][1][0] == 0 and all(r[1][0] == 3 for r in res[1:])
json.dump(dict(label=lab, n=n, results=[[a, b[0], b[1]] for a, b in res], all_as_expected=ok),
          open(os.path.join(OUT, 'controls_report.json'), 'w'), indent=1)
for a, b in res:
    print(b[0], a, '|', b[1][:120])
print('ALL AS EXPECTED' if ok else 'UNEXPECTED')
sys.exit(0 if ok else 1)
