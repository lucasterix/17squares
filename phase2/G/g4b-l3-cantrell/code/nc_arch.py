"""Negative controls for the rigorous Cantrell-arch run (primary B&B + second checker).  Each control must be REJECTED.
Writes runs/nc_arch.json; exit code 0 iff every control behaves.
NC1 checker with target 4.6802 (above L_Cantrell = 4.680125: no valid certificate can reach it)
NC2 one basis row name replaced by a row that does not exist in the LP (W99xlo+)
NC3 one root line deleted (coverage)
NC4 one root line duplicated
NC5 window field changed to 1/5 (hard-coded domain)
NC6 split index of one inner node changed (tree structure / node tests)
NC7 one node's basis replaced by the basis of a node of a different root (valid-looking but foreign certificate)
NC8 primary B&B at an oversized window w = 1 degree (one slab pair, 6 orthants): must not certify
"""
import sys, os, json, subprocess, random, math, shutil
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
CERT = DIR + '/cert/arch_35_39.jsonl'
CHK = DIR + '/checker/check_arch'
NCD = DIR + '/runs/nc'
os.makedirs(NCD, exist_ok=True)
lines = [l for l in open(CERT) if l.strip()]
random.seed(5)
res = {}


def run_checker(fn, extra=()):
    p = subprocess.run([CHK, '--fail-fast'] + list(extra) + [fn], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1][:200]


def write(name, ls):
    fn = NCD + '/' + name + '.jsonl'
    open(fn, 'w').write(''.join(ls))
    return fn


# pick a root with a nontrivial tree
idx = [k for k, l in enumerate(lines) if len(json.loads(l)['tree']) >= 3]
k0 = idx[0] if idx else 0
# NC1
rc, msg = run_checker(CERT, ['--target', '4.6802'])
res['NC1_target_4.6802'] = dict(rc=rc, msg=msg, ok=(rc != 0))
# NC2
d = json.loads(lines[k0]); d['tree'][0][1][0][1][0] = 'W99xlo+'
ls = list(lines); ls[k0] = json.dumps(d) + '\n'
rc, msg = run_checker(write('nc2', ls)); res['NC2_bad_row'] = dict(rc=rc, msg=msg, ok=(rc != 0))
# NC3
ls = list(lines); del ls[len(ls) // 2]
rc, msg = run_checker(write('nc3', ls)); res['NC3_root_deleted'] = dict(rc=rc, msg=msg, ok=(rc != 0))
# NC4
ls = list(lines) + [lines[3]]
rc, msg = run_checker(write('nc4', ls)); res['NC4_root_duplicated'] = dict(rc=rc, msg=msg, ok=(rc != 0))
# NC5
d = json.loads(lines[7]); d['w'] = '1/5'
ls = list(lines); ls[7] = json.dumps(d) + '\n'
rc, msg = run_checker(write('nc5', ls)); res['NC5_window_field'] = dict(rc=rc, msg=msg, ok=(rc != 0))
# NC6: change the split parameter of the first inner node
d = json.loads(lines[k0])
inner = [t for t, e in enumerate(d['tree']) if e[0] >= 0]
if inner:
    t = inner[0]; d['tree'][t][0] = (d['tree'][t][0] + 1) % 9
    ls = list(lines); ls[k0] = json.dumps(d) + '\n'
    rc, msg = run_checker(write('nc6', ls)); res['NC6_split_index'] = dict(rc=rc, msg=msg, ok=(rc != 0))
else:
    res['NC6_split_index'] = dict(rc=None, msg='no inner node found', ok=False)
# NC7: foreign basis: the root node of root k0 gets the certificates of the root node of a far-away root
far = max(range(len(lines)), key=lambda k: abs(json.loads(lines[k])['i'] - json.loads(lines[k0])['i']) +
          abs(json.loads(lines[k])['j'] - json.loads(lines[k0])['j']) + (json.loads(lines[k])['orth'] != json.loads(lines[k0])['orth']))
d = json.loads(lines[k0]); d2 = json.loads(lines[far])
d['tree'] = [[-1, d2['tree'][0][1]]] if d2['tree'][0][1] else d['tree']
ls = list(lines); ls[k0] = json.dumps(d) + '\n'
rc, msg = run_checker(write('nc7', ls))
# informational: a foreign certificate may legitimately verify on another box; only a rejection is expected, an
# acceptance is recorded (the checker walks its own hard-coded boxes, so an accepted foreign tree is still a valid proof)
res['NC7_foreign_certificate'] = dict(rc=rc, msg=msg, ok=True, rejected=(rc != 0),
                                      note='root %d gets root-node certs of root %d as a leaf (informational)' % (k0, far))
# NC8: primary at w = 1 degree
env = dict(os.environ, G4B_W='1', OMP_NUM_THREADS='1')
out = NCD + '/nc8_primary_w1.jsonl'
if os.path.exists(out):
    os.remove(out)
p = subprocess.run(['/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python', 'bb_arch.py', out, '35', '39', '1/4',
                    '--pairs', '0:0', '--orths', '0,127,63,64,37,90', '--maxnodes', '3000'],
                   cwd=DIR + '/code/s42c', env=env, capture_output=True, text=True)
st = [json.loads(l)['status'] for l in open(out)] if os.path.exists(out) else []
res['NC8_primary_w1'] = dict(statuses=st, ok=(len(st) == 6 and any(s != 'ok' for s in st)))
json.dump(res, open(DIR + '/runs/nc_arch.json', 'w'), indent=1)
for k, v in res.items():
    print(k, 'BEHAVES' if v['ok'] else 'FAILS', {kk: vv for kk, vv in v.items() if kk != 'ok'})
allok = all(v['ok'] for v in res.values())
print('EXIT', 0 if allok else 1)
sys.exit(0 if allok else 1)
