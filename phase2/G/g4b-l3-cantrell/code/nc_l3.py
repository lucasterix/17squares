"""Negative controls for the L3 rigorous run: each must be REJECTED by checker/check_l3.
NC1 target 4.6786 (above L_L3 = 4.678575); NC2 bad basis row; NC3 root deleted; NC4 root duplicated; NC5 domain field;
NC6 split index changed; NC7 primary at w = 1 degree on 4 orthants must not certify all.  Exit 0 iff all behave."""
import sys, os, json, subprocess
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
CERT = DIR + '/cert/l3_t4950_g3600.jsonl'
CHK = DIR + '/checker/check_l3'
NCD = DIR + '/runs/nc_l3'
os.makedirs(NCD, exist_ok=True)
lines = [l for l in open(CERT) if l.strip()]
res = {}
def run(fn, extra=()):
    p = subprocess.run([CHK, '--fail-fast'] + list(extra) + [fn], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1][:160]
def write(nm, ls):
    fn = NCD + '/' + nm + '.jsonl'; open(fn, 'w').write(''.join(ls)); return fn
k0 = max(range(len(lines)), key=lambda k: len(json.loads(lines[k])['tree']))
rc, m = run(CERT, ['--target', '4.6786']); res['NC1_target'] = dict(rc=rc, msg=m, ok=rc != 0)
d = json.loads(lines[k0]); d['tree'][0][1][0][1][0] = 'W99xlo+'; ls = list(lines); ls[k0] = json.dumps(d) + '\n'
rc, m = run(write('nc2', ls)); res['NC2_bad_row'] = dict(rc=rc, msg=m, ok=rc != 0)
ls = list(lines); del ls[len(ls) // 3]; rc, m = run(write('nc3', ls)); res['NC3_deleted'] = dict(rc=rc, msg=m, ok=rc != 0)
ls = list(lines) + [lines[5]]; rc, m = run(write('nc4', ls)); res['NC4_duplicate'] = dict(rc=rc, msg=m, ok=rc != 0)
d = json.loads(lines[9]); d['g0'] = '145/4'; ls = list(lines); ls[9] = json.dumps(d) + '\n'
rc, m = run(write('nc5', ls)); res['NC5_domain_field'] = dict(rc=rc, msg=m, ok=rc != 0)
d = json.loads(lines[k0]); inner = [t for t, e in enumerate(d['tree']) if e[0] >= 0]
if inner:
    d['tree'][inner[0]][0] = (d['tree'][inner[0]][0] + 3) % 12; ls = list(lines); ls[k0] = json.dumps(d) + '\n'
    rc, m = run(write('nc6', ls)); res['NC6_split'] = dict(rc=rc, msg=m, ok=rc != 0)
out = NCD + '/nc7_w1.jsonl'
if os.path.exists(out): os.remove(out)
env = dict(os.environ, G4B_W='1', OMP_NUM_THREADS='1')
subprocess.run(['/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python', 'bb_l3prod.py', out, '99/2', '36', '1/4',
                '--orths', '0,1023,341,682', '--maxnodes', '400'], cwd=DIR + '/code/s42l3', env=env, capture_output=True, text=True)
st = [json.loads(l)['status'] for l in open(out)] if os.path.exists(out) else []
res['NC7_primary_w1'] = dict(statuses=st, ok=(len(st) == 4 and any(s != 'ok' for s in st)))
json.dump(res, open(DIR + '/runs/nc_l3.json', 'w'), indent=1)
for k, v in res.items():
    print(k, 'BEHAVES' if v['ok'] else 'FAILS', {kk: vv for kk, vv in v.items() if kk != 'ok'})
ok = all(v['ok'] for v in res.values()); print('EXIT', 0 if ok else 1); sys.exit(0 if ok else 1)
