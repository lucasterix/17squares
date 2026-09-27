"""Negative controls for the second checker, VERSION 3 (check_e1v3; attempt 3: + controls W0-W8 of the wide domain).  Builds tampered certificate files in runs/negctl/ and runs
the checker on each; every control must be REJECTED (nonzero exit, and for partial files exit != 0 and != 5).
Also runs the untampered small file (must pass in --partial mode, exit 5 = present cells verified, tiling not claimed)."""
import json, os, subprocess, copy, sys, math
from fractions import Fraction as F
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s16-e1open'
CHK = D + '/checker/check_e1v3'
os.makedirs(D + '/runs/negctl3', exist_ok=True)
near = [json.loads(l) for l in open(D + '/cert/near.jsonl') if l.strip()]
near = [d for d in near if d['status'] == 'ok']
mcell = next(d for d in near if d['model'] == 'full' and any(c[1] == 'M' for e in d['tree'] for c in e[1]))
hcell = next(d for d in near if any(c[1] == 'H' for e in d['tree'] for c in e[1]))
base = [mcell, hcell]


def write(name, recs):
    p = D + '/runs/negctl3/%s.jsonl' % name
    with open(p, 'w') as f:
        for r in recs:
            f.write(json.dumps(r) + '\n')
    return p


def run(args):
    r = subprocess.run([CHK] + args, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-3:]


results = []
# P0: untampered small file, partial mode -> exit 5 (present cells verified; tiling not claimed)
p = write('p0_untampered', base)
rc, out = run(['--partial', 'near', p]); results.append(('P0 untampered (partial)', rc, rc == 5, out))
# N1: tampered M basis row (replace first basis row by another existing row name of the same model)
t = copy.deepcopy(mcell)
done = False
for e in t['tree']:
    for c in e[1]:
        if c[1] == 'M' and not done:
            b = c[2]
            alt = next(x for x in ('W1xlo', 'W1ylo', 'W2xlo', 'W6ylo', 'W14xlo', 'W10xlo', 'W15ylo', 'W12xhi') if x not in b)
            b[0] = alt; done = True
p = write('n1_basis', [t])
rc, out = run(['--partial', 'near', p]); results.append(('N1 tampered M basis', rc, rc not in (0, 5), out))
# N2: raised target
p = write('n2_target', [mcell])
rc, out = run(['--partial', '--target', '4.7755', 'near', p]); results.append(('N2 target U+0.1', rc, rc not in (0, 5), out))
# N3: H payload with one coordinate entry removed
t = copy.deepcopy(hcell)
for e in t['tree']:
    for c in e[1]:
        if c[1] == 'H':
            c[2] = c[2][:-1]
            break
p = write('n3_hpayload', [t])
rc, out = run(['--partial', 'near', p]); results.append(('N3 H payload incomplete', rc, rc not in (0, 5), out))
# N4: H cell moved outside the SEMI region (theta shifted to [48, 48.0625])
t = copy.deepcopy(hcell)
t['th'] = ['48', '193/4'] if False else ['48', '769/16']
p = write('n4_hregion', [t])
rc, out = run(['--partial', 'near', p]); results.append(('N4 H box outside SEMI region', rc, rc not in (0, 5), out))
# N5: handover tolerance 0.001 (checker option)
p = write('n5_tol', [hcell])
rc, out = run(['--partial', '--tolc', '0.001', 'near', p]); results.append(('N5 handover tolerance 0.001', rc, rc not in (0, 5), out))
# N6: tiling hole: full near file without its first cell (non-partial)
full = [json.loads(l) for l in open(D + '/cert/near.jsonl') if l.strip()]
p = write('n6_hole', full[1:])
rc, out = run(['near', p]); results.append(('N6 near file with one cell removed', rc, rc != 0, out))
# N7: H certificate relabelled as M (main test at E1's box must fail)
t = copy.deepcopy(hcell)
for e in t['tree']:
    for c in e[1]:
        if c[1] == 'H':
            ent = next(x for x in c[2] if x[0] == 'x11')
            c[1] = 'M'; c[2] = ent[2]; c[3] = ent[3]
p = write('n7_h_as_m', [t])
rc, out = run(['--partial', 'near', p]); results.append(('N7 H relabelled as main certificate', rc, rc not in (0, 5), out))
# N8: far_pocket_final root 84 with the certificates of one leaf removed (a branch left uncertified on that path)
fp = [json.loads(l) for l in open(D + '/cert/far_pocket_final.jsonl') if l.strip()]
t = copy.deepcopy(fp)
for d in t:
    if d['root'] == 84:
        e = next(e for e in d['tree'] if e[0] < 0 and len(e[1]) > 0)
        e[1] = []
p = write('n8_far_leaf', t)
rc, out = run(['far_pocket', p]); results.append(('N8 far_pocket leaf certificates removed', rc, rc != 0, out))
# N8b: far_pocket_final without root 84 (missing root)
p = write('n8b_far_missing', [d for d in fp if d['root'] != 84])
rc, out = run(['far_pocket', p]); results.append(('N8b far_pocket root 84 missing', rc, rc != 0, out))
# N8c (informational, NOT a rejection test): split index of root 84 changed -- the checker re-derives all boxes, so
# the tampered tree is a different but possibly still valid proof; recorded only
t = copy.deepcopy(fp)
for d in t:
    if d['root'] == 84:
        e = next(e for e in d['tree'] if e[0] >= 0)
        e[0] = (e[0] + 1) % 16
p = write('n8c_far_split', t)
rc, out = run(['far_pocket', p]); print('info: N8c split index changed -> exit %d (a changed split gives other boxes; exit 0 means those boxes are also certified)' % rc)
# N9: far_chain with raised target
rc, out = run(['--target', '4.6856', 'far_chain', D + '/cert/far_chain.jsonl']); results.append(('N9 far_chain target U+0.01', rc, rc != 0, out))
# ---------------------------------------------------------------- wide domain (attempt 3)
wide = [json.loads(l) for l in open(D + '/cert/wide.jsonl') if l.strip()]
rc, out = run(['wide', D + '/cert/wide.jsonl']); results.append(('W0 wide file untampered', rc, rc == 0, out))
wf = [d for d in wide if d['model'] == 'full']
wfull = min(wf, key=lambda d: F(d['w'])) if wf else wide[0]
wch = next(d for d in wide if d['model'] == 'chain')
t = copy.deepcopy(wfull)
done = False
for e in t['tree']:
    for c in e[1]:
        if c[1] == 'M' and not done:
            b = c[2]
            alt = next(x for x in ('W1xlo', 'W1ylo', 'W2xlo', 'W6ylo', 'W14xlo', 'W10xlo', 'W15ylo', 'W12xhi') if x not in b)
            b[0] = alt; done = True
p = write('w1_basis', [t])
rc, out = run(['wide', p]); results.append(('W1 wide tampered M basis', rc, rc not in (0, 5), out))
# W2: a cell whose primary run FAILED (node cap) at a larger window, declared with that larger window (a plain doubling
# is not a valid control: some trees are strong enough for the doubled box -- observed 06:59 for a 1/8 cell)
c54 = [d for d in wide if d['cell'] == 54]
t = copy.deepcopy(c54[0] if c54 else wfull)
t['w'] = '3/4' if c54 else str(8*F(t['w']))
p = write('w2_window', [t])
rc, out = run(['wide', p]); results.append(('W2 wide cell %d declared at a window the primary failed on (%s)' % (t['cell'], t['w']), rc, rc not in (0, 5), out))
p = write('w3_target', [wfull])
rc, out = run(['--target', '4.7755', 'wide', p]); results.append(('W3 wide target U+0.1', rc, rc not in (0, 5), out))
t = copy.deepcopy(wfull); t['th'] = ['48', '49']
p = write('w4_region', [t])
rc, out = run(['wide', p]); results.append(('W4 wide full cell moved to [48,49]', rc, rc not in (0, 5), out))
t = copy.deepcopy(wfull); t['status'] = 'cap'
p = write('w5_status', [t])
rc, out = run(['wide', p]); results.append(('W5 wide status cap', rc, rc not in (0, 5), out))
p = write('w6_dup', [wfull, wfull])
rc, out = run(['wide', p]); results.append(('W6 wide duplicate cell', rc, rc not in (0, 5), out))
t = copy.deepcopy(wch); t['th'] = ['50', '101/2']
p = write('w7_chain_region', [t])
rc, out = run(['wide', p]); results.append(('W7 wide chain cell moved to [50,50.5]', rc, rc not in (0, 5), out))
t = copy.deepcopy(wch); t['w'] = '4'
p = write('w8_wmax', [t])
rc, out = run(['wide', p]); results.append(('W8 wide window 4 > 3', rc, rc not in (0, 5), out))
# ---------------------------------------------------------------- far_low and near_up (attempt 3)
if os.path.exists(D + '/cert/far_low.jsonl'):
    fl = [json.loads(l) for l in open(D + '/cert/far_low.jsonl') if l.strip()]
    p = write('l1_missing', fl[1:])
    rc, out = run(['--fail-fast', 'far_low', p]); results.append(('L1 far_low root 0 missing', rc, rc not in (0, 5), out))
    # (the first roots, theta ~ 10 deg, have margins > 0.5: their certificates DO prove L >= U + 0.1; so the control uses
    #  the last five roots, next to E1's block angle, whose margins are about 0.02-0.04)
    p = write('l2_target', fl[-5:])
    rc, out = run(['--partial', '--fail-fast', '--target', '4.7755', 'far_low', p]); results.append(('L2 far_low target U+0.1 (partial, last 5 roots)', rc, rc not in (0, 5), out))
    t = copy.deepcopy(fl[:5])
    t[0]['w'] = '1/5'
    p = write('l3_window', t)
    rc, out = run(['--partial', 'far_low', p]); results.append(('L3 far_low window 1/5 declared', rc, rc not in (0, 5), out))
if os.path.exists(D + '/cert/near_up.jsonl'):
    nu = [json.loads(l) for l in open(D + '/cert/near_up.jsonl') if l.strip()]
    rc, out = run(['near_up', D + '/cert/near_up.jsonl']); results.append(('U0 near_up untampered', rc, rc == 0, out))
    p = write('u1_hole', nu[1:])
    rc, out = run(['near_up', p]); results.append(('U1 near_up one cell removed (coverage hole)', rc, rc not in (0, 5), out))
    p = write('u2_target', nu[:3])
    rc, out = run(['--target', '4.7755', 'near_up', p]); results.append(('U2 near_up target U+0.1', rc, rc not in (0, 5), out))
    small = [d for d in nu if F(d['w']) < F(1, 10)]
    if small:
        t = copy.deepcopy(small[0]); t['w'] = str(2*F(t['w']))
        p = write('u3_window', [t])
        rc, out = run(['near_up', p]); results.append(('U3 near_up window doubled (%s)' % t['w'], rc, rc not in (0, 5), out))
    t = copy.deepcopy(nu[0]); t['p7'] = ['42', t['p7'][1]]
    p = write('u4_region', [t])
    rc, out = run(['near_up', p]); results.append(('U4 near_up cell moved below 42.75', rc, rc not in (0, 5), out))
ok = all(r[2] for r in results)
for name, rc, good, out in results:
    pos = name.startswith(('P0', 'W0', 'U0'))   # positive controls (must verify), all others must be rejected
    print('%-40s exit %d %s' % (name, rc, ('OK(verified)' if pos else 'OK(rejected)') if good else 'UNEXPECTED'))
    if not good:
        print('   ', out)
print('NEGCTL_ALL_AS_EXPECTED' if ok else 'NEGCTL_PROBLEM')
json.dump([[n, rc, g] for n, rc, g, _ in results], open(D + '/runs/negctl3/results.json', 'w'))
sys.exit(0 if ok else 1)
