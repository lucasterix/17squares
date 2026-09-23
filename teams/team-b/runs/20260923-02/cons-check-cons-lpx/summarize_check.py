"""Summaries of the checker's exact results (own_*.jsonl, master_*.jsonl, class_check.json) against the
producer's stated best values. Checker-written; imports only own_check.py (checker code).
Usage: python summarize_check.py  -> summary_check.json
"""
import json
import re
import sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import own_check as oc  # noqa: E402

ROOT = H.parents[4]
ref = oc.RefU(H / 'inputs' / 'reference_U.json')
lo, hi = ref.lo, ref.hi
for _ in range(260):
    m = (lo + hi) / 2
    if ref.compare(m) == 'greater':
        hi = m
    else:
        lo = m
U_LO, U_HI = lo, hi  # U in (U_LO, U_HI), width < 1e-75


def l_minus_u(L):
    a, b = L - U_HI, L - U_LO
    return float(a), float(b)


own = {}
for f in ('own_main.jsonl', 'own_smoke.jsonl'):
    for ln in open(H / f, encoding='utf-8'):
        r = json.loads(ln)
        own[r['path']] = r
cc = {r['path']: r for r in json.load(open(H / 'class_check.json', encoding='utf-8'))['results']}


def group(p, rec):
    n = p.split('/cons-lpx/')[1]
    if n.startswith('controls/smoke_v2b'):
        return 'SMOKE-V2b'
    if n.startswith('FROZEN/'):
        return 'FROZEN(retro apparent)'
    if n.startswith('NEAR_U/'):
        return 'NEAR_U(retro near)'
    if n.startswith('gate_a/'):
        return 'gate_a'
    base = n.split('/')[1]
    pre = base.split('_pt_')[0] if '_pt_' in base else base.split('_ref_')[0] if '_ref_' in base else base.split('_')[0]
    kind = 'pt' if '_pt_' in base else 'ref' if '_ref_' in base else 'other'
    st = ''
    if rec:
        pt = rec.get('point') or rec.get('stratum_name') or ''
        mm = re.match(r'^(E1S|FAM|S971P|S971|S881|SA[5-8])', pt)
        st = mm.group(1) if mm else ''
    return '%s/%s/%s' % (pre, kind, st)


groups = defaultdict(list)
refined_offsets = []
fallbacks = []
for p, r in own.items():
    rp = ROOT / p.replace('.exact.json', '.exact_record.json')
    rec = json.loads(rp.read_text(encoding='utf-8')) if rp.exists() else None
    L = Q(r['L'])
    groups[group(p, rec)].append((L, p))
    if rec and rec.get('mode') == 'refined' and rec.get('L_float_refined_optimum') is not None:
        refined_offsets.append((float(L - Q(rec['L_float_refined_optimum'])), p.split('/cons-lpx/')[1], bool(rec.get('fallback'))))
    if rec and rec.get('fallback'):
        fallbacks.append(p.split('/cons-lpx/')[1])
out = {'U_bracket': [str(U_LO)[:40] + '...', float(U_LO), float(U_HI - U_LO)], 'groups': {}}
for g, v in sorted(groups.items()):
    v.sort()
    L, p = v[0]
    out['groups'][g] = {'n': len(v), 'min_L_float': float(L), 'min_L_repr': '%.12f' % float(L),
                        'L_minus_U_interval': l_minus_u(L), 'path': p.split('/cons-lpx/')[1],
                        'all_greater': all(own[q]['compare_U'] == 'greater' for _, q in v)}
allv = sorted((Q(r['L']), p) for p, r in own.items())
out['closest_to_U'] = [{'path': p.split('/cons-lpx/')[1], 'L_float': float(L), 'L_minus_U': l_minus_u(L)} for L, p in allv[:8]]
refined_offsets.sort()
out['refined_exact_minus_float_opt'] = {'n': len(refined_offsets), 'min': refined_offsets[0], 'max': refined_offsets[-1],
                                        'outside_claimed_range_[-1e-12,6e-11]': [x for x in refined_offsets if not (-1e-12 <= x[0] <= 6e-11)]}
out['fallback_records'] = fallbacks
json.dump(out, open(H / 'summary_check.json', 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps(out, indent=1))
