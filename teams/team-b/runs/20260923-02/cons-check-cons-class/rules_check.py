"""cons-check-cons-class: rules-v2 retention checks and an own retroactive scan.

Run from this directory: python rules_check.py   -> logs/rules_check.json
Uses only own_check.compare_U (own Descartes/Moebius comparator). Reads the
producer's logs as data; imports nothing from the producer.
Float sides are compared EXACTLY: Fraction(double) vs algebraic U.
"""
import json
import math
from fractions import Fraction as Fr
from pathlib import Path

import own_check as oc

HERE = Path(__file__).resolve().parent
OBJ = (HERE / '..' / '..' / '20260923-01' / 'cons-class').resolve()
A, B = oc.U_bracket(bits=200)          # A <= U <= B, B - A tiny
E6, E3, E9 = Fr(1, 10**6), Fr(1, 10**3), Fr(1, 10**9)


def side_fr(v):
    """Exact rational of the double the runner held (strings are 17-digit toPrecision of a double)."""
    if isinstance(v, str):
        return Fr(float(v))
    return Fr(v)


def cmpU(x):
    return oc.compare_U(x)


def ge_U_plus(x, d):   # x >= U + d exactly? (decided via bracket; undecided -> None)
    if x - d >= B:
        return True
    if x - d < A:
        return False
    return None


def rule_kind(L, wall, pair):
    """Kind demanded by CONSTRUCTION_RULES_v2 s.1 as implemented (with the producer's U+1e-3 residual clause)."""
    Lf = side_fr(L)
    c = cmpU(Lf)
    if c == 'less':
        return 'FROZEN'
    if c in ('equal', 'greater') and ge_U_plus(Lf, E6) is False:
        return 'NEAR_U'
    inwin = lambda v: v is not None and v < 0 and v > -1e-9
    if (inwin(wall) or inwin(pair)) and ge_U_plus(Lf, E3) is False:
        return 'NEAR_U'
    return None


def rule_kind_literal(L, wall, pair):
    """Literal rules text: residual window retained regardless of L."""
    k = rule_kind(L, wall, pair)
    if k:
        return k
    inwin = lambda v: v is not None and v < 0 and v > -1e-9
    return 'NEAR_U(literal-only)' if (inwin(wall) or inwin(pair)) else None


out = {}

# (a) constants of the runner, exactly
U_LO, U_HI = 4.67553009360455, 4.675530093604551
NEAR_HI, RES_HI = 4.675531093604551, 4.676530093604551
out['constants'] = {
    'U_LO_less_than_U': cmpU(Fr(U_LO)) == 'less',
    'U_HI_greater_than_U': cmpU(Fr(U_HI)) == 'greater',
    'U_LO_U_HI_adjacent_doubles': math.nextafter(U_LO, math.inf) == U_HI,
    'NEAR_HI_ge_U_plus_1e-6': ge_U_plus(Fr(NEAR_HI), E6),
    'NEAR_HI_minus_(U+1e-6)_approx': float(Fr(NEAR_HI) - E6 - A),
    'RES_HI_ge_U_plus_1e-3': ge_U_plus(Fr(RES_HI), E3),
    'double_nearest_U': 'U_LO' if abs(Fr(U_LO) - A) < abs(Fr(U_HI) - A) else 'U_HI',
    'U_decimal_40': str(A.numerator * 10**40 // A.denominator),
}

# (b) negative controls
nc = json.loads((OBJ / 'controls' / 'negcontrol_v2.json').read_text(encoding='utf-8'))
ncres = []
for cs in nc['cases']:
    Lf = side_fr(cs['side'])
    mine = rule_kind(cs['side'], cs['wall'], cs['pair'])
    fexists = (OBJ / 'controls' / 'negcontrol_v2' / cs['file']).exists() if cs['file'] else None
    ncres.append({'case': cs['case'], 'side_vs_U': cmpU(Lf), 'side_minus_U_approx': float(Lf - A),
                  'recorded': cs['retained_as'], 'expected': cs['expected'], 'own_rule_kind': mine,
                  'agree': mine == cs['retained_as'] == cs['expected'], 'file_exists': fexists})
out['negative_controls'] = {'runner_sha256': nc['runner_sha256'], 'verdict_recorded': nc['NEGATIVE_CONTROLS'],
                            'cases': ncres, 'all_agree': all(r['agree'] for r in ncres)}

# (c) NEAR_U files (v2 in-run and retro)
REQ_V2 = ['retention_kind', 'stage', 'L_float', 'residuals', 'config', 'raw_phi_vector', 'batch', 'seed',
          'start', 'family', 'rng_init', 'runner_sha256', 'algo_version', 'source_commit']
nres = []
for p in sorted((OBJ / 'NEAR_U').rglob('*.json')):
    d = json.loads(p.read_text(encoding='utf-8'))
    rel = p.relative_to(OBJ).as_posix()
    has_exact_data = any(isinstance(s.get('cos'), str) for s in (d.get('squares') or []) if isinstance(s, dict))
    if 'retro' in rel:
        L = d['side_float']
        stage = d['stage']
        no = d.get('numeric_original', {})
        res = no.get('res_slp') if 'slp' in stage or 'best' in stage else no.get('res_repaired')
        wall = res.get('wall') if res else None
        pair = res.get('pair') if res else None
        recorded = d['retention_kind']
        missing = [k for k in ('retention_kind', 'stage', 'side_float', 'source', 'line', 'seed', 'start',
                               'numeric_original') if k not in d]
        cmp_rec = d.get('side_vs_U_exact')
    else:
        L = d['L_float']
        wall, pair = d['residuals']['wall'], d['residuals']['pair']
        recorded = d['retention_kind']
        missing = [k for k in REQ_V2 if k not in d]
        cmp_rec = None
    Lf = side_fr(L)
    mine = rule_kind(L, wall, pair)
    nres.append({'file': rel, 'side': str(L), 'vs_U': cmpU(Lf), 'side_minus_U_approx': float(Lf - A),
                 'recorded_kind': recorded, 'own_kind': mine, 'agree': mine == recorded,
                 'recorded_vs_U': cmp_rec, 'missing_fields': missing, 'contains_exact_rational_squares': has_exact_data})
out['near_u_files'] = {'n': len(nres), 'all_agree': all(r['agree'] for r in nres),
                       'any_below_U': [r['file'] for r in nres if r['vs_U'] == 'less'],
                       'min_side_minus_U': min(r['side_minus_U_approx'] for r in nres),
                       'files_missing_fields': [r['file'] for r in nres if r['missing_fields']],
                       'rows': nres}


# (d)+(e) scan all starts.jsonl
def sides_of(rec):
    """(stage, side, wall, pair) tuples of one record (v1 and v2 layouts)."""
    t = []
    for k in ('L_mbh', 'L_bisect', 'L_repaired', 'L_slp', 'L_best'):
        if k in rec and rec[k] is not None:
            w = p = None
            if k == 'L_repaired' and 'res_repaired' in rec:
                w, p = rec['res_repaired']['wall'], rec['res_repaired']['pair']
            if k in ('L_slp', 'L_best') and 'res_slp' in rec and 'L_slp' in rec:
                w, p = rec['res_slp']['wall'], rec['res_slp']['pair']
            t.append((k, rec[k], w, p))
    for k in ('config', 'config_slp'):
        if isinstance(rec.get(k), dict) and 'L' in rec[k]:
            t.append((k + '.L', rec[k]['L'], None, None))
    m = rec.get('meta') or {}
    if 'L_prefix' in m:
        t.append(('meta.L_prefix', m['L_prefix'], None, None))
    if isinstance(rec.get('near'), dict):
        t.append(('near.L_target', rec['near']['L_target'], None, None))
    for e in rec.get('ret', []) or []:
        t.append(('ret.' + e['stage'], e['L'], e.get('wall'), e.get('pair')))
    for e in rec.get('curve', []) or []:
        t.append(('curve.' + e['phase'], e['L'], e.get('wall'), e.get('pair')))
    return t


scan = {}
v2_check = {}
for p in sorted(OBJ.rglob('starts.jsonl')):
    rel = p.relative_to(OBJ).as_posix()
    is_v2 = rel.startswith(('campaigns/M03', 'campaigns/M04', 'campaigns/M05', 'replay_v2/', 'scratch/'))
    n_rec = n_val = 0
    below, near, resw, resw_lit = [], [], [], []
    mism, missing_files = [], []
    best = None
    starts = set()
    for ln, line in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        rec = json.loads(line)
        n_rec += 1
        starts.add(rec.get('start'))
        if rec.get('L_best') is not None and (best is None or rec['L_best'] < best[0]):
            best = (rec['L_best'], rec.get('start'))
        for stage, L, w, pr in sides_of(rec):
            n_val += 1
            Lf = side_fr(L)
            c = cmpU(Lf)
            if c == 'less':
                below.append([ln, rec.get('start'), stage, str(L)])
            elif ge_U_plus(Lf, E6) is False:
                near.append([ln, rec.get('start'), stage, str(L)])
            k = rule_kind(L, w, pr)
            if k and k == 'NEAR_U' and ge_U_plus(Lf, E6) is not False:
                resw.append([ln, rec.get('start'), stage, str(L), w, pr])
            if rule_kind_literal(L, w, pr) == 'NEAR_U(literal-only)':
                resw_lit.append([ln, rec.get('start'), stage, str(L), w, pr])
        if is_v2:
            for e in (rec.get('ret') or []):
                k = rule_kind(e['L'], e.get('wall'), e.get('pair'))
                if k != e.get('kind'):
                    mism.append([ln, e['stage'], e['L'], e.get('kind'), k])
                if e.get('kind') and not (e.get('file') and ((OBJ / e['file']).exists())):
                    missing_files.append([ln, e['stage'], e.get('file')])
            for e in (rec.get('curve') or []):
                k = rule_kind(e['L'], e.get('wall'), e.get('pair'))
                if k != e.get('retention'):
                    mism.append([ln, 'curve.' + e['phase'], e['L'], e.get('retention'), k])
    row = {'records': n_rec, 'values': n_val, 'below_U': below, 'near_[U,U+1e-6]': near,
           'residual_window_(<=U+1e-3)': resw, 'residual_window_literal_only(>U+1e-3)': len(resw_lit),
           'best_L_best': None if best is None else best[0], 'best_start': None if best is None else best[1],
           'distinct_starts': len(starts)}
    if is_v2:
        row['kind_mismatches'] = mism
        row['retained_file_missing'] = missing_files
    scan[rel] = row

v1_files = [k for k in scan if k.startswith(('campaigns/C0', 'campaigns/D0', 'campaigns/M01', 'campaigns/M02', 'diag/'))]
out['retro_scan_v1'] = {
    'files': len(v1_files),
    'values': sum(scan[k]['values'] for k in v1_files),
    'below_U': sum(len(scan[k]['below_U']) for k in v1_files),
    'near_values': sum(len(scan[k]['near_[U,U+1e-6]']) for k in v1_files),
    'near_starts': sorted({(k, x[1]) for k in v1_files for x in scan[k]['near_[U,U+1e-6]']}),
    'residual_window_values': sum(len(scan[k]['residual_window_(<=U+1e-3)']) for k in v1_files),
    'residual_window_literal_only': sum(scan[k]['residual_window_literal_only(>U+1e-3)'] for k in v1_files),
}
out['retro_scan_v1']['near_start_count'] = len(out['retro_scan_v1']['near_starts'])
v2f = [k for k in scan if k not in v1_files]
out['v2_logs'] = {k: {kk: (vv if not isinstance(vv, list) or len(vv) < 12 else vv[:12] + ['...%d' % len(vv)])
                      for kk, vv in scan[k].items()} for k in v2f}
out['v2_logs_summary'] = {
    'below_U': sum(len(scan[k]['below_U']) for k in v2f),
    'kind_mismatches': sum(len(scan[k].get('kind_mismatches', [])) for k in v2f),
    'retained_file_missing': sum(len(scan[k].get('retained_file_missing', [])) for k in v2f),
    'residual_window_literal_only': sum(scan[k]['residual_window_literal_only(>U+1e-3)'] for k in v2f),
}
out['v1_scan_detail'] = {k: scan[k] for k in v1_files}

# compare with producer's retro list
pr = json.loads((OBJ / 'logs' / 'retro_scan_v2.json').read_text(encoding='utf-8'))
prod = sorted((f['stage'], f['side']) for f in pr['flagged'])
mine_near = []
for k in v1_files:
    for x in scan[k]['near_[U,U+1e-6]']:
        mine_near.append((x[2], x[3]))
out['producer_retro'] = {'files_scanned': pr['files_scanned'], 'values_checked': pr['values_checked'],
                         'apparent_improvements': pr['apparent_improvements'], 'near_threshold': pr['near_threshold'],
                         'flagged_stage_counts': {s: sum(1 for f in pr['flagged'] if f['stage'] == s)
                                                  for s in sorted({f['stage'] for f in pr['flagged']})}}
own_top = sorted(x for x in mine_near if x[0] in ('L_repaired', 'L_slp', 'L_best'))
out['producer_vs_own_near_top_level'] = {'producer': len(prod), 'own_top_level_fields': len(own_top),
                                         'same_multiset': sorted(s for _, s in prod) == sorted(str(s) for _, s in own_top)}

(HERE / 'logs').mkdir(exist_ok=True)
with open(HERE / 'logs' / 'rules_check.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: out[k] for k in ('constants', 'retro_scan_v1', 'v2_logs_summary', 'producer_retro',
                                      'producer_vs_own_near_top_level')}, indent=1)[:6000])
print('negcontrol all_agree', out['negative_controls']['all_agree'])
print('near_u files', out['near_u_files']['n'], 'agree', out['near_u_files']['all_agree'], 'below', out['near_u_files']['any_below_U'],
      'missing', out['near_u_files']['files_missing_fields'][:5], 'min', out['near_u_files']['min_side_minus_U'])
