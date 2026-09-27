"""Negative controls for checker/check_loc.py: tampered copies of a checker input; each must be REJECTED (exit 1),
the untampered file must be accepted (exit 0).  Writes data/negctl/*.jsonl and logs/negctl_exit_codes.txt."""
import sys, json, copy, subprocess, os
from fractions import Fraction as F
base = sys.argv[1]
outdir = '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/E/le5a-e1-angular/data/negctl'
os.makedirs(outdir, exist_ok=True)
L = [json.loads(l) for l in open(base)]
hdr, tiles = L[0], L[1:]
def find(pred):
    for i, t in enumerate(tiles):
        if pred(t): return i
    raise SystemExit('no tile for control')
iloc = find(lambda t: t['claim'] and not t['empty'])
iemp = find(lambda t: t['claim'] and t['empty'])
IX1 = 2*1   # x of square 1 (SQUARES index 1)
def only(i):
    return [hdr, tiles[i]]
controls = {}
t = copy.deepcopy(tiles[iloc])
for cs in t['certs']:
    for k in list(cs):
        bk, j, s = k.split('|')
        if int(j) == IX1 and int(s) == 1 and cs[k] is not None:
            cs[k] = {nm: v//2 for nm, v in cs[k].items()}
controls['NC1_halve_lambda_x1plus'] = [hdr, t]
t = copy.deepcopy(tiles[iloc]); t['w'] = '1/2'
controls['NC2_window_label_forged'] = [hdr, t]
t = copy.deepcopy(tiles[iloc])
for k in t['lo']:
    if k not in ('th', 'p7'): t['lo'][k] = '-1/2'; t['hi'][k] = '1/2'
t['w'] = '1/2'
controls['NC3_window_enlarged_to_half_degree'] = [hdr, t]
t = copy.deepcopy(tiles[iloc])
t['lo']['th'] = str(F(t['lo']['th']) - 1); t['hi']['th'] = str(F(t['hi']['th']) - 1)
controls['NC4_tile_moved_theta_minus_1deg'] = [hdr, t]
t = copy.deepcopy(tiles[iloc])
cs = t['certs'][0]; k = next(k for k in cs if cs[k]); nm = next(iter(cs[k])); cs[k][nm] = -cs[k][nm]
controls['NC5_negative_multiplier'] = [hdr, t]
h2 = copy.deepcopy(hdr); h2['uloc'] = str(F(h2['uloc']) + F(1, 100))
controls['NC6_uloc_plus_one_hundredth'] = [h2, copy.deepcopy(tiles[iloc])]
ifail = next((i for i, t in enumerate(tiles) if not t['claim']), None)
if ifail is not None:
    t = copy.deepcopy(tiles[ifail]); t['claim'] = True
    controls['NC7_claim_failing_tile'] = [hdr, t]
t = copy.deepcopy(tiles[iloc])
t['lo']['th'] = str(F(t['lo']['th']) + F(8, 5)); t['hi']['th'] = str(F(t['hi']['th']) + F(8, 5))
controls['NC8_outside_SEMI_ball'] = [hdr, t]
t = copy.deepcopy(tiles[iemp])
IL = 32
for cs in t['certs']:
    for k in list(cs):
        bk, j, s = k.split('|')
        if int(j) == IL and cs[k] is not None:
            cs[k] = None
        elif int(j) == IX1 and int(s) == 1 and cs[k] is not None:
            cs[k] = {nm: v//2 for nm, v in cs[k].items()}
t['empty'] = True
controls['NC9_empty_flag_without_L_certificates'] = [hdr, t]
h3 = copy.deepcopy(hdr); h3['ref'][IX1] = str(F(h3['ref'][IX1]) + F(2, 100))
controls['NC10_reference_x1_shifted'] = [h3, copy.deepcopy(tiles[iloc])]
t = copy.deepcopy(tiles[iloc])
cs = t['certs'][-1]
for k in list(cs):
    if cs[k] and 'Sp71' in cs[k]:
        cs[k] = dict(cs[k]); cs[k]['Sp71x'] = cs[k].pop('Sp71')
controls['NC11_unknown_row_name'] = [hdr, t]
res = []
chk = '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/E/le5a-e1-angular/checker/check_loc.py'
p = subprocess.run(['python3', chk, base], capture_output=True, text=True)
res.append(('P0_untampered', p.returncode, 0))
for name, recs in controls.items():
    fn = os.path.join(outdir, name + '.jsonl')
    with open(fn, 'w') as fo:
        for r in recs: fo.write(json.dumps(r) + '\n')
    p = subprocess.run(['python3', chk, fn], capture_output=True, text=True)
    last = p.stdout.strip().splitlines()[-2:] if p.stdout else [p.stderr[-200:]]
    res.append((name, p.returncode, 1))
    print(name, 'exit', p.returncode, '|', ' / '.join(last), flush=True)
with open('/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/E/le5a-e1-angular/logs/negctl_exit_codes.txt', 'w') as fo:
    for name, rc, exp in res:
        fo.write('%s exit=%d expected=%d %s\n' % (name, rc, exp, 'OK' if rc == exp else 'UNEXPECTED'))
ok = sum(1 for _, rc, exp in res if rc == exp)
print('controls as expected: %d/%d' % (ok, len(res)))
