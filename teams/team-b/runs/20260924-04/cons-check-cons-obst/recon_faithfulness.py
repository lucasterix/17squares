"""Check that every exact reconstruction is a faithful, separate copy of its retained numeric original:
  * every FROZEN/ and NEAR_U/ record (and every pool input) has exactly one decision record;
  * the decision's source_sha256 equals the sha256 of the numeric original on disk (original not overwritten);
  * raw reconstruction vs numeric original: max centre deviation, max angle deviation, |L diff|;
  * dilated reconstruction = k * raw centres, same rotations, L_dil = k * L_raw (exact);
  * FROZEN residual distribution (float residuals of the numeric originals).
Usage: python recon_faithfulness.py -> results/recon_faithfulness.json
"""
import hashlib
import json
import math
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-obst'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def wrap(a):
    a = math.fmod(a, 2 * math.pi)
    if a > math.pi:
        a -= 2 * math.pi
    if a < -math.pi:
        a += 2 * math.pi
    return a


res = {'issues': [], 'max_centre_dev': 0.0, 'max_angle_dev': 0.0, 'max_L_dev': 0.0, 'n_decisions': 0,
       'dil_scaling_exact_ok': 0, 'dil_checked': 0}
sources = set()
for sub in ('frozen', 'near_u', 'pool'):
    d = os.path.join(OBJ, 'exact', sub)
    for f in sorted(os.listdir(d)):
        if not f.endswith('_decision.json'):
            continue
        res['n_decisions'] += 1
        dec = json.load(open(os.path.join(d, f), encoding='utf-8'))
        src = os.path.join(OBJ, dec['source'])
        sources.add(dec['source'].replace('\\', '/'))
        if sha(src) != dec['source_sha256']:
            res['issues'].append(('source_sha_mismatch', f))
        num = json.load(open(src, encoding='utf-8'))['config']
        raw = json.load(open(os.path.join(OBJ, dec['raw']['file']), encoding='utf-8'))
        dL = abs(float(num['L']) - float(F(raw['L'])))
        cd = ad = 0.0
        for a, b in zip(num['squares'], raw['squares']):
            cd = max(cd, abs(float(a['x']) - float(F(b['x']))), abs(float(a['y']) - float(F(b['y']))))
            ad = max(ad, abs(wrap(float(a['theta']) - math.atan2(float(F(b['sin'])), float(F(b['cos']))))))
        if len(num['squares']) != 17 or len(raw['squares']) != 17:
            res['issues'].append(('count', f))
        res['max_centre_dev'] = max(res['max_centre_dev'], cd)
        res['max_angle_dev'] = max(res['max_angle_dev'], ad)
        res['max_L_dev'] = max(res['max_L_dev'], dL)
        if cd > 1e-12 or ad > 1e-12 or dL > 1e-12:
            res['issues'].append(('raw_far_from_original', f, cd, ad, dL))
        if dec.get('dilated'):
            dil = json.load(open(os.path.join(OBJ, dec['dilated']['file']), encoding='utf-8'))
            k = F(dec['dilated']['k'])
            ok = F(dil['L']) == k * F(raw['L'])
            for a, b in zip(raw['squares'], dil['squares']):
                ok = ok and F(b['x']) == k * F(a['x']) and F(b['y']) == k * F(a['y']) and b['cos'] == a['cos'] and b['sin'] == a['sin']
            res['dil_checked'] += 1
            res['dil_scaling_exact_ok'] += ok
            if not ok:
                res['issues'].append(('dilation_not_pure_scaling', f))
# coverage of retained records
for cls in ('FROZEN', 'NEAR_U'):
    files = sorted(x for x in os.listdir(os.path.join(OBJ, cls)) if x.endswith('.json'))
    miss = [x for x in files if '%s/%s' % (cls, x) not in sources]
    res['n_%s_files' % cls] = len(files)
    res['n_%s_without_decision' % cls] = len(miss)
    res['%s_without_decision_sample' % cls] = miss[:10]
# FROZEN residuals and sides
worst = []
for x in sorted(os.listdir(os.path.join(OBJ, 'FROZEN'))):
    r = json.load(open(os.path.join(OBJ, 'FROZEN', x), encoding='utf-8'))
    worst.append((min(r['min_wall'], r['min_pair']), r['L_float'], x))
worst.sort(reverse=True)
res['FROZEN_L_float_set'] = sorted(set(w[1] for w in worst))
res['FROZEN_least_negative_residuals'] = worst[:8]
res['FROZEN_n_min_residual_above_-1e-5'] = sum(1 for w in worst if w[0] > -1e-5)
res['FROZEN_n_min_residual_above_-2e-5'] = sum(1 for w in worst if w[0] > -2e-5)
res['FROZEN_n_nonnegative'] = sum(1 for w in worst if w[0] >= 0)
nu = []
for x in sorted(os.listdir(os.path.join(OBJ, 'NEAR_U'))):
    r = json.load(open(os.path.join(OBJ, 'NEAR_U', x), encoding='utf-8'))
    nu.append((r['L_float'], min(r['min_wall'], r['min_pair']), x))
nu.sort()
res['NEAR_U_min_L_float'] = nu[:5]
res['NEAR_U_n_L_below_UF'] = sum(1 for v in nu if v[0] < 4.675530093604551)
with open(os.path.join(HERE, 'results', 'recon_faithfulness.json'), 'w', encoding='utf-8', newline='\n') as fo:
    json.dump(res, fo, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != 'issues'}, indent=1))
print('issues', len(res['issues']), res['issues'][:10])
