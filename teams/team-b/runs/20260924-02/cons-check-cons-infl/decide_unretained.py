"""Own exact decision (own_recon minimal dilation) of the band / residual-flagged log records that were NOT
passed through a rules-v2 retention path (baseline arm raw outputs), plus the v1 smoke NEAR_U records.
Writes decide_unretained.json."""
import json, glob
from pathlib import Path
import own_exact_check as C
import own_recon as R
HERE = Path(__file__).resolve().parent
OBJ = HERE.parent / 'cons-infl'
scan = json.loads((HERE / 'scan_retro.json').read_text(encoding='utf-8'))
Ua, Ub = C.U_bracket(200)
targets = set()
for x in scan['unmatched']:
    targets.add((x['file'], x['line']))
for x in scan['flag_res_repaired']:
    if x['file'].startswith('campaigns/BM1/base_'):
        targets.add((x['file'], x['line']))
for f in glob.glob(str(OBJ / 'smoke' / '*' / 'NEAR_U' / '*.jsonl')):
    rel = str(Path(f).relative_to(OBJ)).replace(chr(92), '/')
    for i, l in enumerate(Path(f).read_text(encoding='utf-8').splitlines(), 1):
        targets.add((rel, i))
out = {}
for (rel, ln) in sorted(targets):
    r = json.loads((OBJ / rel).read_text(encoding='utf-8').splitlines()[ln - 1])
    if 'raw_container1' in r:
        L0, sq, m = R.from_raw_container(r['raw_container1']); kind = 'raw_container1'
    else:
        L0, sq, m = R.from_L_config(r['config']); kind = 'config'
    d = R.decide(L0, sq)
    Ls = d.pop('Lstar')
    d.update({'kind': kind, 'L_recorded': r.get('L_repaired', r.get('L_raw')), 'Lstar_minus_U_lowerbound': float(Ls - Ub)})
    out[rel + ':' + str(ln)] = d
Path(HERE / 'decide_unretained.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
import collections
print(len(out), collections.Counter((v['geometry_after'], v['cmpU']) for v in out.values()))
mn = min(out.items(), key=lambda kv: kv[1]['Lstar_float'])
print('min', mn[0], mn[1])
print('smoke count', sum(1 for k in out if k.startswith('smoke')), 'max k-1', max(v['k_minus_1'] for v in out.values()))
