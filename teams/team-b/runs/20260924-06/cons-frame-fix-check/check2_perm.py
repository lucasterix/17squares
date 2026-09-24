"""Item 2 (cons-frame-fix-check): own permutation (relabelling) control of the capacity cache.

Non-author control.  System under test: the producer's lib/capcache_v1.py (new key) against an emulation of the
census_v1.py CAPCACHE (old key, census_v1.py line 161, re-typed here).  The classification being cached,
frame_geom_v1.capacity_classify_float, is imported read-only (bytecode writing disabled); it is float
CLASSIFICATION only and this control proves nothing about packings.

Inputs (committed at d40d7d57, bytes checked against HEAD):
  teams/team-b/runs/20260923-01/cons-lpx/exact/V2a-S971_ref_4p67857483.exact.json
  teams/team-b/runs/20260923-01/cons-lpx/exact/S971P_ref_4p67857483.exact.json
Float conversion exactly as census_v1.parse_cfg ({x,y,cos,sin}: float(Fraction), theta = atan2(sin, cos)).

Tests
  G   ground truth: fresh (uncached) capacity_classify_float of every labelling; physical core/relocated squares.
  O1  old key, census order (S971P then V2a): V2a receives S971P's indices -> wrong physical core (defect).
  O2  old key, pure relabelling: V2a (identity) cached first, then random relabellings of V2a and of S971P.
  N1  new key (CapCache), same sequences: every labelling gets the physically identical core; one miss per
      configuration, all relabellings hit the same key; V2a and S971P get different keys.
  M   adversarial mismatched permutations must raise PermutationMismatch:
      M1 correct canonical permutation with two tilted squares swapped;
      M2 V2a's squares mapped onto S971P's cache entry by the nearest-square permutation (1e-8 close);
      M3 a non-permutation (repeated index);
      M4 correct permutation but a side L perturbed by one ulp.
Replay: python teams/team-b/runs/20260924-06/cons-frame-fix-check/check2_perm.py   (writes check2_perm.json)
"""
import json
import math
import os
import random
import subprocess
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
PROD = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260924-05', 'cons-frame')
sys.path.insert(0, os.path.join(PROD, 'lib'))
import frame_geom_v1 as G  # noqa: E402
import capcache_v1 as CC  # noqa: E402

EXD = 'teams/team-b/runs/20260923-01/cons-lpx/exact/'
CFGS = {'V2a-S971': EXD + 'V2a-S971_ref_4p67857483.exact.json',
        'S971P': EXD + 'S971P_ref_4p67857483.exact.json'}
SEEDS = [20260924, 20260925, 20260926, 20260927, 20260928]
IDX_FIELDS = ('interior_axis', 'relocatable_tilted', 'core_after_relocation')


def load(rel):
    committed = subprocess.run(['git', '-C', ROOT, 'show', 'HEAD:' + rel], check=True, capture_output=True).stdout
    with open(os.path.join(ROOT, rel), 'rb') as f:
        wt = f.read()
    if committed != wt:
        raise RuntimeError('working tree differs from HEAD: ' + rel)
    d = json.loads(wt)
    L = float(F(d['L']))
    sq = []
    for s in d['squares']:
        c, si = float(F(s['cos'])), float(F(s['sin']))
        sq.append((float(F(s['x'])), float(F(s['y'])), math.atan2(si, c)))
    return L, sq


def old_key(L, sq):
    # census_v1.py line 161, verbatim logic
    return (round(L, 7),) + tuple(sorted((round(a, 3), round(b, 3), round(math.remainder(t, math.pi / 2), 3)) for (a, b, t) in sq))


class OldCache:
    def __init__(self):
        self.d = {}

    def lookup(self, L, sq):
        k = old_key(L, sq)
        st = 'hit' if k in self.d else 'miss'
        if st == 'miss':
            self.d[k] = G.capacity_classify_float(L, sq)
        return self.d[k], st


def phys(sq, idx):
    if idx is None:
        return None
    return sorted(tuple(sq[i]) for i in idx)


def phys_block(sq, blk):
    return {k: phys(sq, blk.get(k)) for k in IDX_FIELDS}


def label_free(blk):
    return {k: v for k, v in blk.items() if k not in IDX_FIELDS}


def relabel(sq, p):
    """new labelling: new square j is old square p[j]"""
    return [sq[i] for i in p]


def main():
    data = {n: load(p) for n, p in CFGS.items()}
    out = {'inputs': CFGS, 'seeds': SEEDS, 'tests': {}}
    ok = True
    # labellings: identity + 5 seeded shuffles per configuration
    labs = {}
    for n, (L, sq) in data.items():
        ls = [('identity', list(range(17)))]
        for s in SEEDS:
            p = list(range(17))
            random.Random(s).shuffle(p)
            ls.append(('shuffle_%d' % s, p))
        labs[n] = ls
    # ---------------- G: ground truth (uncached) per labelling
    gt = {}
    for n, (L, sq) in data.items():
        rows = []
        for name, p in labs[n]:
            s2 = relabel(sq, p)
            b = G.capacity_classify_float(L, s2)
            rows.append({'lab': name, 'phys': phys_block(s2, b), 'label_free': label_free(b)})
        uniq = {json.dumps(r['phys'], sort_keys=True) for r in rows}
        uniq_lf = {json.dumps(r['label_free'], sort_keys=True) for r in rows}
        gt[n] = {'phys': rows[0]['phys'], 'label_free': rows[0]['label_free'],
                 'uncached_labelling_dependent_phys': len(uniq) > 1, 'uncached_labelling_dependent_label_free': len(uniq_lf) > 1,
                 'identity_indices': {k: G.capacity_classify_float(L, sq).get(k) for k in IDX_FIELDS}}
    out['tests']['G_ground_truth'] = {n: {'identity_indices': gt[n]['identity_indices'],
                                          'uncached_labelling_dependent_phys': gt[n]['uncached_labelling_dependent_phys'],
                                          'uncached_labelling_dependent_label_free': gt[n]['uncached_labelling_dependent_label_free'],
                                          'f_min': gt[n]['label_free']['f_min'], 'f_max': gt[n]['label_free']['f_max'],
                                          'vectors': gt[n]['label_free']['vectors']} for n in data}
    # physical distance between the two configurations under the nearest-square matching
    Lv, sv = data['V2a-S971']
    Lp, sp = data['S971P']
    match = []
    for i, a in enumerate(sv):
        j = min(range(17), key=lambda j: max(abs(a[0] - sp[j][0]), abs(a[1] - sp[j][1]),
                                             abs(math.remainder(a[2] - sp[j][2], math.pi / 2))))
        match.append(j)
    if sorted(match) != list(range(17)):
        raise RuntimeError('nearest matching is not a bijection')
    dist = max(max(abs(sv[i][0] - sp[j][0]), abs(sv[i][1] - sp[j][1]), abs(math.remainder(sv[i][2] - sp[j][2], math.pi / 2)))
               for i, j in enumerate(match))
    out['tests']['pair'] = {'L_V2a': Lv, 'L_S971P': Lp, 'L_equal': Lv == Lp,
                            'nearest_match_V2a_to_S971P': match, 'relabelled': match != list(range(17)),
                            'sup_dist': dist, 'old_keys_equal': old_key(Lv, sv) == old_key(Lp, sp)}
    # ---------------- O1 / N1a: census order S971P then V2a
    oc = OldCache()
    b1, s1 = oc.lookup(Lp, sp)
    b2, s2 = oc.lookup(Lv, sv)
    o1_wrong = phys_block(sv, b2) != gt['V2a-S971']['phys']
    out['tests']['O1_old_census_order'] = {'statuses': [s1, s2], 'V2a_core_indices_received': b2.get('core_after_relocation'),
                                           'V2a_relocatable_received': b2.get('relocatable_tilted'),
                                           'V2a_core_indices_fresh': gt['V2a-S971']['identity_indices']['core_after_relocation'],
                                           'V2a_relocatable_fresh': gt['V2a-S971']['identity_indices']['relocatable_tilted'],
                                           'wrong_physical_squares': o1_wrong}
    nc = CC.CapCache()
    n1, i1 = nc.lookup(Lp, sp)
    n2, i2 = nc.lookup(Lv, sv)
    n1a_ok = (phys_block(sv, n2) == gt['V2a-S971']['phys'] and phys_block(sp, n1) == gt['S971P']['phys']
              and i1['key'] != i2['key'] and i1['cache'] == 'miss' and i2['cache'] == 'miss')
    out['tests']['N1a_new_census_order'] = {'statuses': [i1['cache'], i2['cache']], 'keys_distinct': i1['key'] != i2['key'],
                                            'V2a_core_indices': n2.get('core_after_relocation'),
                                            'V2a_relocatable': n2.get('relocatable_tilted'),
                                            'S971P_core_indices': n1.get('core_after_relocation'),
                                            'correct': n1a_ok}
    if not o1_wrong:
        ok = False
    if not n1a_ok:
        ok = False
    # ---------------- O2 / N1b: relabellings of each configuration (identity cached first)
    o2 = {}
    n1b = {}
    oc = OldCache()
    nc = CC.CapCache()
    for n in ('V2a-S971', 'S971P'):
        L, sq = data[n]
        orow, nrow = [], []
        keys = set()
        for name, p in labs[n]:
            s2 = relabel(sq, p)
            ob, ost = oc.lookup(L, s2)
            nb, ninfo = nc.lookup(L, s2)
            orow.append({'lab': name, 'status': ost, 'core_received': ob.get('core_after_relocation'),
                         'wrong_physical_squares': phys_block(s2, ob) != gt[n]['phys']})
            good = phys_block(s2, nb) == gt[n]['phys'] and label_free(nb) == gt[n]['label_free']
            nrow.append({'lab': name, 'status': ninfo['cache'], 'core_mapped': nb.get('core_after_relocation'),
                         'physically_correct': good})
            keys.add(ninfo['key'])
        o2[n] = {'rows': orow, 'n_wrong': sum(r['wrong_physical_squares'] for r in orow)}
        n1b[n] = {'rows': nrow, 'n_correct': sum(r['physically_correct'] for r in nrow), 'n': len(nrow),
                  'statuses': [r['status'] for r in nrow], 'distinct_keys': len(keys)}
        if not (n1b[n]['n_correct'] == n1b[n]['n'] and n1b[n]['distinct_keys'] == 1
                and n1b[n]['statuses'] == ['miss'] + ['hit'] * (len(nrow) - 1)):
            ok = False
    out['tests']['O2_old_relabellings'] = o2
    out['tests']['N1b_new_relabellings'] = n1b
    if not (o2['V2a-S971']['n_wrong'] + o2['S971P']['n_wrong'] > 0):
        ok = False
    # ---------------- M: adversarial mismatched permutations
    m = {}
    nc = CC.CapCache()
    _, ip = nc.lookup(Lp, sp)
    _, iv = nc.lookup(Lv, sv)
    perm_v = iv['perm']
    # M1: swap two tilted squares in the correct permutation
    q = math.pi / 2
    tilted = [c for c, i in enumerate(perm_v) if abs(sv[i][2] - q * round(sv[i][2] / q)) > 1e-6]
    bad = list(perm_v)
    bad[tilted[0]], bad[tilted[1]] = bad[tilted[1]], bad[tilted[0]]

    def expect_raise(fn):
        try:
            fn()
        except CC.PermutationMismatch as e:
            return {'raised': True, 'msg': str(e)[:160]}
        return {'raised': False}

    m['M1_swapped_tilted'] = expect_raise(lambda: nc.lookup_with_entry(Lv, sv, iv['key'], bad))
    # M2: V2a squares mapped onto S971P's entry through the nearest-square permutation (canonical slot c of S971P
    # holds S971P square ip['perm'][c]; the V2a square nearest to it is inv_match[...])
    inv_match = [None] * 17
    for i, j in enumerate(match):
        inv_match[j] = i
    near_perm = [inv_match[ip['perm'][c]] for c in range(17)]
    m['M2_nearest_square_onto_S971P_entry'] = expect_raise(lambda: nc.lookup_with_entry(Lp, sv, ip['key'], near_perm))
    m['M2b_same_with_V2a_side'] = expect_raise(lambda: nc.lookup_with_entry(Lv, sv, ip['key'], near_perm))
    # M3: not a permutation
    dup = list(perm_v)
    dup[1] = dup[0]
    m['M3_repeated_index'] = expect_raise(lambda: nc.lookup_with_entry(Lv, sv, iv['key'], dup))
    # M4: side perturbed by one ulp
    m['M4_side_one_ulp'] = expect_raise(lambda: nc.lookup_with_entry(math.nextafter(Lv, 5.0), sv, iv['key'], perm_v))
    # sanity: the correct permutation is accepted
    try:
        nc.lookup_with_entry(Lv, sv, iv['key'], perm_v)
        m['M0_correct_perm_accepted'] = True
    except CC.PermutationMismatch:
        m['M0_correct_perm_accepted'] = False
    # old-key analogue of M2: the old cache has no verification at all
    oc = OldCache()
    oc.lookup(Lp, sp)
    _, st = oc.lookup(Lv, sv)
    m['M_old_key_analogue'] = {'old_status_for_V2a_after_S971P': st, 'verification': 'none (silent hit)'}
    out['tests']['M_mismatch'] = m
    for k in ('M1_swapped_tilted', 'M2_nearest_square_onto_S971P_entry', 'M2b_same_with_V2a_side', 'M3_repeated_index', 'M4_side_one_ulp'):
        if not m[k]['raised']:
            ok = False
    if not m['M0_correct_perm_accepted']:
        ok = False
    out['all_ok'] = ok
    with open(os.path.join(HERE, 'check2_perm.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    # summary
    print('pair', json.dumps(out['tests']['pair']))
    print('G', json.dumps({n: {k: v for k, v in r.items() if k != 'vectors'} for n, r in out['tests']['G_ground_truth'].items()}))
    print('O1', json.dumps(out['tests']['O1_old_census_order']))
    print('N1a', json.dumps(out['tests']['N1a_new_census_order']))
    print('O2', {n: r['n_wrong'] for n, r in o2.items()}, [[r['lab'], r['status'], r['wrong_physical_squares']] for n in o2 for r in o2[n]['rows']])
    print('N1b', {n: (r['n_correct'], r['n'], r['distinct_keys'], r['statuses']) for n, r in n1b.items()})
    print('M', json.dumps({k: (v['raised'] if isinstance(v, dict) and 'raised' in v else v) for k, v in m.items()}))
    print('all_ok', ok)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
