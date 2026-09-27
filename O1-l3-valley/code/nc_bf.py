"""Negative controls for the BISECTOR L3 certificates (attempt 3). Usage: nc_bf.py <checker> <cert.jsonl> <other_engine_cert.jsonl>
Full (non-partial) mode with --fail-fast. Each control must be REJECTED (exit != 0):
NC1 target raised to 4.6790 (> min of H_L3 on the domain, ~4.67850: false statement); NC2 a basis row renamed to the old two-row
form 'SL1+'; NC3 a root deleted; NC4 a root duplicated; NC5 window field 1/5; NC6 a line of the ORIGINAL-engine certificate
(no 'variant' field) replacing a root; NC7 status field 'maxnodes'; NC8 a root moved outside the domain (t0 = 51);
NC9 (informational) orthant index of a root swapped with another root's: acceptance only if that basis certifies the other box.
Modified files in runs/nc_bf/ are deleted afterwards (hashes kept)."""
import sys, os, json, subprocess, hashlib
DIR = os.environ.get('G4B_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # O1: was an absolute path
CHK, CERT, OTHER = sys.argv[1], sys.argv[2], sys.argv[3]
NCD = DIR + '/runs/nc_bf'
os.makedirs(NCD, exist_ok=True)
lines = [l for l in open(CERT) if l.strip()]
res = {}


def run(fn, extra=()):
    p = subprocess.run([CHK, '--fail-fast'] + list(extra) + [fn], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode, (out[-1][:200] if out else '')


def write(name, ls):
    fn = NCD + '/%s.jsonl' % name
    open(fn, 'w').write(''.join(ls))
    return fn


def done(name, fn, rc, msg, info=False):
    h = hashlib.sha256(open(fn, 'rb').read()).hexdigest() if fn != CERT else 'original'
    res[name] = dict(rc=rc, msg=msg, ok=(rc != 0) or info, informational=info, sha256=h)
    if fn != CERT:
        os.remove(fn)
    print(name, 'BEHAVES (rejected)' if rc != 0 else ('accepted (informational)' if info else 'FAILS (accepted!)'), rc, msg, flush=True)


rc, msg = run(CERT, ['--target', '4.6790']); done('NC1_target_4.6790', CERT, rc, msg)
idx = [k for k, l in enumerate(lines) if len(json.loads(l)['tree']) >= 3]
k0 = idx[0] if idx else 0
d = json.loads(lines[k0])
tc = next(t for t, e in enumerate(d['tree']) if e[1])
rows = d['tree'][tc][1][0][1]
ks = [t for t, nm in enumerate(rows) if nm.startswith('SL')]
if ks:
    rows[ks[0]] = rows[ks[0]] + '+'
else:
    rows[0] = 'SL1+'
ls = list(lines); ls[k0] = json.dumps(d) + '\n'
fn = write('nc2', ls); rc, msg = run(fn); done('NC2_old_row_name', fn, rc, msg)
ls = list(lines); del ls[len(ls) // 2]
fn = write('nc3', ls); rc, msg = run(fn); done('NC3_root_deleted', fn, rc, msg)
ls = list(lines) + [lines[3]]
fn = write('nc4', ls); rc, msg = run(fn); done('NC4_root_duplicated', fn, rc, msg)
d = json.loads(lines[0]); d['w'] = '1/5'
ls = list(lines); ls[0] = json.dumps(d) + '\n'
fn = write('nc5', ls); rc, msg = run(fn); done('NC5_window_field', fn, rc, msg)
other = open(OTHER).readline()
ls = list(lines); ls[1] = other if other.endswith('\n') else other + '\n'
fn = write('nc6', ls); rc, msg = run(fn); done('NC6_original_engine_line', fn, rc, msg)
d = json.loads(lines[-1]); d['status'] = 'maxnodes'
ls = list(lines); ls[-1] = json.dumps(d) + '\n'
fn = write('nc7', ls); rc, msg = run(fn); done('NC7_status_field', fn, rc, msg)
d = json.loads(lines[2]); d['t0'] = '51'
ls = list(lines); ls[2] = json.dumps(d) + '\n'
fn = write('nc8', ls); rc, msg = run(fn); done('NC8_root_outside_domain', fn, rc, msg)
da, db = json.loads(lines[k0]), None
for k, l in enumerate(lines):
    e = json.loads(l)
    if (e['t0'], e['g0']) == (da['t0'], da['g0']) and e['orth'] == 31 - da['orth']:
        db = (k, e); break
if db:
    k1, e = db
    da2, e2 = dict(da), dict(e)
    da2['orth'], e2['orth'] = e['orth'], da['orth']
    ls = list(lines); ls[k0] = json.dumps(da2) + '\n'; ls[k1] = json.dumps(e2) + '\n'
    fn = write('nc9', ls); rc, msg = run(fn); done('NC9_orthants_swapped', fn, rc, msg, info=True)
json.dump(res, open(DIR + '/runs/nc_bf.json', 'w'), indent=1)
ok = all(v['ok'] for v in res.values())
print('EXIT', 0 if ok else 1)
sys.exit(0 if ok else 1)
