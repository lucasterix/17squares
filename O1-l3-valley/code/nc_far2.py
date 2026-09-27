"""Negative controls for the FAR-FAMILY certificates checked in --partial mode (attempt 3).
Usage: nc_far2.py <checker> <cert_ok.jsonl> <tag> <hard_i> <hard_j>
In --partial mode a missing root only shrinks the theorem's domain (the domain IS the set of roots of the hash-pinned file),
so 'root deleted' is not a control here; it is replaced by NC3m 'root moved to a hard pair (hard_i, hard_j)' (a pair of the
valley that the far run did not certify).  Controls (each must be REJECTED, exit code != 0):
NC1 target raised to (FLOAT min over the certified cells of min_cell H) + 5e-4 (false for that cell, since G <= H at zero deviations);
NC2 a basis row name replaced by a non-existent row; NC3m root moved; NC4 root duplicated; NC5 window field changed;
NC6 split index of an inner node changed (acceptance would be legitimate if the checker re-splits and re-verifies: informational);
NC7 status field set to 'maxnodes'. Modified files in runs/nc_far/ are deleted afterwards (hashes kept)."""
import sys, os, json, subprocess, hashlib
DIR = os.environ.get('G4B_DIR') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # O1: was an absolute path
CHK, CERT, TAG, HI, HJ = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
NCD = DIR + '/runs/nc_far'
os.makedirs(NCD, exist_ok=True)
lines = [l for l in open(CERT) if l.strip()]
res = {}
SUBSET = TAG in ('l3', 'l3bf')   # L3: controls on a hash-pinned subset (the 30 lowest-margin roots + the first 30 roots) to save CPU;
if SUBSET:               # every control is a statement about the checker's behaviour on real certificates, so a subset suffices
    sys.path.insert(0, DIR + '/code')
    import numpy as _np
    from closed import H_L3 as _H
    _sub = _np.linspace(0, 1, 9)
    def _m(l):
        dd = json.loads(l)
        return min(_H(10 + dd['k'] + x, 10 + dd['l'] + y) for x in _sub for y in _sub)
    order = sorted(range(len(lines)), key=lambda k: _m(lines[k]))
    pick = sorted(set(order[:30]) | set(range(min(30, len(lines)))))
    lines = [lines[k] for k in pick]
    CERT = NCD + '/%s_subset.jsonl' % TAG
    open(CERT, 'w').write(''.join(lines))
    res['subset'] = dict(n=len(lines), sha256=hashlib.sha256(open(CERT, 'rb').read()).hexdigest(), ok=True)


def run_checker(fn, extra=()):
    p = subprocess.run([CHK, '--fail-fast'] + list(extra) + ['--partial', fn], capture_output=True, text=True)
    out = (p.stdout + p.stderr).strip().splitlines()
    return p.returncode, (out[-1][:200] if out else '')


def write(name, ls):
    fn = NCD + '/%s_%s.jsonl' % (TAG, name)
    open(fn, 'w').write(''.join(ls))
    return fn


def done(name, fn, rc, msg, informational=False):
    h = hashlib.sha256(open(fn, 'rb').read()).hexdigest() if fn != CERT else 'original'
    res[name] = dict(rc=rc, msg=msg, ok=(rc != 0) or informational, sha256=h, informational=informational)
    if fn != CERT:
        os.remove(fn)
    print(name, 'BEHAVES (rejected)' if rc != 0 else ('accepted (informational)' if informational else 'FAILS (accepted!)'), rc, msg, flush=True)


rc0, msg0 = run_checker(CERT)
print('original: rc', rc0, msg0[:160], flush=True)
res['original'] = dict(rc=rc0, msg=msg0, ok=(rc0 == 0))
ik = 'i' if 'i' in json.loads(lines[0]) else 'k'
jk = 'j' if ik == 'i' else 'l'
idx = [k for k, l in enumerate(lines) if len(json.loads(l)['tree']) >= 3]
k0 = idx[0] if idx else 0
# NC1 target: FLOAT minimum over the certified cells of min_cell H, plus 5e-4 -> false for that cell (G <= H there)
sys.path.insert(0, DIR + '/code')
import numpy as np
from closed import H_C2, H_L3
fH = H_C2 if json.loads(lines[0])['sub'] == 'arch' else H_L3
sub = np.linspace(0, 1, 9)
mins = []
for l in lines:
    dd = json.loads(l)
    a0, b0 = (10 + dd[ik], 10 + dd[jk])
    mins.append(min(fH(a0 + x, b0 + y) for x in sub for y in sub))
T1 = min(mins) + 5e-4
rc, msg = run_checker(CERT, ['--target', '%.9f' % T1]); done('NC1_target_%.6f' % T1, CERT, rc, msg)
d = json.loads(lines[k0])
tc = next(t for t, e in enumerate(d['tree']) if e[1])
d['tree'][tc][1][0][1][0] = 'W99xlo+'
ls = list(lines); ls[k0] = json.dumps(d) + '\n'
fn = write('nc2', ls); rc, msg = run_checker(fn); done('NC2_bad_row', fn, rc, msg)
d = json.loads(lines[k0]); d[ik], d[jk] = HI, HJ
if 't0' in d:
    d['t0'], d['g0'] = str(10 + HI), str(10 + HJ)
ls = list(lines); ls[k0] = json.dumps(d) + '\n'
fn = write('nc3m', ls); rc, msg = run_checker(fn); done('NC3m_root_moved_to_hard_pair', fn, rc, msg)
ls = list(lines) + [lines[min(3, len(lines) - 1)]]
fn = write('nc4', ls); rc, msg = run_checker(fn); done('NC4_root_duplicated', fn, rc, msg)
d = json.loads(lines[0]); d['w'] = '1/5'
ls = list(lines); ls[0] = json.dumps(d) + '\n'
fn = write('nc5', ls); rc, msg = run_checker(fn); done('NC5_window_field', fn, rc, msg)
d = json.loads(lines[k0])
inner = [t for t, e in enumerate(d['tree']) if e[0] >= 0]
if inner:
    K = 9 if d['sub'] == 'arch' else 12
    t = inner[0]; d['tree'][t][0] = (d['tree'][t][0] + 1) % K
    ls = list(lines); ls[k0] = json.dumps(d) + '\n'
    fn = write('nc6', ls); rc, msg = run_checker(fn); done('NC6_split_index', fn, rc, msg, informational=True)
d = json.loads(lines[-1]); d['status'] = 'maxnodes'
ls = list(lines); ls[-1] = json.dumps(d) + '\n'
fn = write('nc7', ls); rc, msg = run_checker(fn); done('NC7_status_field', fn, rc, msg)
json.dump(res, open(DIR + '/runs/nc_far2_%s.json' % TAG, 'w'), indent=1)
allok = all(v['ok'] for v in res.values())
print('EXIT', 0 if allok else 1)
sys.exit(0 if allok else 1)
