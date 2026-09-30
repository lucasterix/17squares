"""Negative controls for SEMI-Burns (pocket form). usage: nc.py MANIFEST.json OUTDIR
Writes tampered copies into OUTDIR and runs the checkers; prints one JSON line per control with expected/actual exit."""
import sys, os, json, copy, hashlib, subprocess
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
CC = os.path.join(HERE, '..', 'check2', 'check_chain.py')
COV = os.path.join(HERE, 'check_cover.py')
man = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
tgt = man['spec']['target']
res = []


def run(tag, cmd, expect):
    r = subprocess.run(cmd, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [''])[-1][:300]
    rec = dict(nc=tag, expect=expect, exit=r.returncode, ok=(r.returncode == 0) == (expect == 0), out=last)
    res.append(rec); print(json.dumps(rec), flush=True)


def first_leaf(tree):
    if 'cert' in tree:
        return tree
    return first_leaf(tree['kids'][0])


leaf = first_leaf(man['roots'][0]['tree'])
C = json.load(open(leaf['cert']))
# PC: untampered certificate
run('PC_chain_valid', [PY, CC, leaf['cert'], tgt], 0)
# T1: claim a higher target (L* = 4.68 > L_Burns): the certificate must not prove it
c1 = copy.deepcopy(C)


def set_target(c, t):
    if isinstance(c, dict):
        if 'target' in c:
            c['target'] = t
        if 'Lmax' in c:
            c['Lmax'] = t
        for v in c.values():
            set_target(v, t)
    elif isinstance(c, list):
        for v in c:
            set_target(v, t)


set_target(c1, '117/25')
p = os.path.join(out, 'T1_target.json'); json.dump(c1, open(p, 'w')); run('T1_target_raised_4.68', [PY, CC, p, '117/25'], 1)
# T2: tamper a tightening bound (make it 1/100 tighter than proven)
c2 = copy.deepcopy(C)
tl = c2['steps'][0]['tight'][0]
tl['bound'] = str(F(tl['bound']) + F(1, 100))   # sense +-1: the claim is a lower bound on sense*v -> +1/100 is STRONGER
p = os.path.join(out, 'T2_tight.json'); json.dump(c2, open(p, 'w')); run('T2_tight_bound_tampered', [PY, CC, p, tgt], 1)
# T3: enlarge B0 (box no longer equal to step 0 box)
c3 = copy.deepcopy(C)
c3['B0']['rx'][0] = str(F(c3['B0']['rx'][0]) * 2)
p = os.path.join(out, 'T3_box.json'); json.dump(c3, open(p, 'w')); run('T3_B0_enlarged', [PY, CC, p, tgt], 1)
# T5: shrink the 'next' box of step 0 (x-range of square 0 cut to 10%): must miss the proven range
c5 = copy.deepcopy(C)
c5['steps'][0]['next']['rx'][0] = str(F(c5['steps'][0]['next']['rx'][0]) / 10)
p = os.path.join(out, 'T5_next.json'); json.dump(c5, open(p, 'w')); run('T5_next_box_shrunk', [PY, CC, p, tgt], 1)
# T6: a multiplier of the first tightening scaled by 1/2 (bound no longer derivable)
c6 = copy.deepcopy(C)
mm = c6['steps'][0]['tight'][0]['mult']
if isinstance(mm, dict):
    k0 = sorted(mm)[0]; mm[k0] = str(F(mm[k0]) / 2)
elif isinstance(mm, list) and mm:
    e0 = mm[0]
    if isinstance(e0, list): e0[-1] = str(F(e0[-1]) / 2)
p = os.path.join(out, 'T6_mult.json'); json.dump(c6, open(p, 'w')); run('T6_multiplier_halved', [PY, CC, p, tgt], 1)
# T4: drop the final node certificate
c4 = copy.deepcopy(C); c4.pop('final', None)
p = os.path.join(out, 'T4_nofinal.json'); json.dump(c4, open(p, 'w')); run('T4_final_removed', [PY, CC, p, tgt], 1)


def wman(tag, m):
    p = os.path.join(out, tag + '.json'); json.dump(m, open(p, 'w')); return p


# cover checker controls (logic only: --no-chain)
run('PC_cover_valid', [PY, COV, sys.argv[1], '--no-chain'], 0)
m = copy.deepcopy(man); m['roots'] = m['roots'][1:]
run('C1_root_removed', [PY, COV, wman('C1', m), '--no-chain'], 1)
m = copy.deepcopy(man); m['spec']['ra'] = str(F(m['spec']['ra']) * F(11, 10))
run('C2_ra_plus10pct', [PY, COV, wman('C2', m), '--no-chain'], 1)
m = copy.deepcopy(man); m['spec']['beta_range'][0] = str(F(m['spec']['beta_range'][0]) - F(1, 100))
run('C3_beta_range_extended', [PY, COV, wman('C3', m), '--no-chain'], 1)
m = copy.deepcopy(man)
la = first_leaf(m['roots'][0]['tree']); lb = first_leaf(m['roots'][-1]['tree'])
la['cert'], lb['cert'] = lb['cert'], la['cert']; la['sha256'], lb['sha256'] = lb['sha256'], la['sha256']
run('C4_certs_swapped', [PY, COV, wman('C4', m), '--no-chain'], 1)
m = copy.deepcopy(man); m['ref_sha256'] = '0' * 64
run('C5_ref_sha_wrong', [PY, COV, wman('C5', m), '--no-chain'], 1)
m = copy.deepcopy(man); m['spec']['rp'] = str(F(m['spec']['rp']) * F(11, 10))
run('C6_rp_plus10pct', [PY, COV, wman('C6', m), '--no-chain'], 1)
m = copy.deepcopy(man); m['spec']['target'] = '117/25'
run('C7_target_claim_4.68', [PY, COV, wman('C7', m), '--no-chain'], 1)
json.dump(res, open(os.path.join(out, 'nc_results.json'), 'w'), indent=1)
print(json.dumps(dict(n=len(res), as_expected=sum(r['ok'] for r in res))))
