"""cons-frame permutation (relabelling) control for the repaired capacity cache, version perm_control_v1
(own code; stdlib; never run with -O).  CLASSIFICATION-LEVEL CONTROL (floats); proves nothing about packings.

Controls lib/capcache_v1.py and census/census_v2.classify_row (the repaired census row path) on real configurations:
the L3 pair V2a-S971 / S971P (the documented defect case), L4 S005, L5 S006, E1V (rational E1 at V) and the four U-level
rows that the non-author proxy scan flagged (cons-e1local B8 #96, #82, #97 and B4-permute #27).  Rational exports are
read exactly as census_v1 reads them (census_v2.parse_cfg).

For every configuration and each of 9 relabellings (identity, reverse, 4 seeded shuffles, a transposition of two tilted
squares, an axis/tilted transposition, a cyclic shift), with ONE cache shared by all configurations:
  P1  the capacity block mapped to the physical squares (index fields -> sorted tuples of exact float squares) and all
      label-free fields are identical for every relabelling;
  P2  cache: the first labelling is a miss and every further relabelling of the same configuration is a hit on the SAME
      entry (same key digest); different configurations never share an entry;
  P3  the cached result equals a fresh, uncached computation on the canonical labelling;
  P4  the row-level classification (classify_canonical: frame, word squares, relocation) is physically identical for
      every relabelling;
  P5  the full census_v2 row (census_v2.classify_row, its own cache) is physically identical for every relabelling;
  M1  a deliberately mismatched permutation (correct canonical permutation with two slots swapped) is detected
      (PermutationMismatch) for every configuration and relabelling;
  M2  a stale permutation (the identity labelling's permutation applied to a relabelled configuration) is detected;
  M3  cross-configuration use (V2a-S971 squares with S971P's cache entry) is detected (its side differs by 4e-15); M3b the
      same with S971P's side forced, so that only the exact square comparison can detect it;
  M4  a corrupted cache (V2a-S971's key aliased to S971P's entry, i.e. v1's coarse-key collision) is detected on lookup;
  S1  sensitivity: an emulation of census_v1's CAPCACHE (sorted key rounded to 1e-3, cached caller-order indices) run on
      the same sequence reproduces the defect: its literal cached indices name other physical squares than an uncached
      v1 computation on the same labelling, including V2a-S971 (identity labelling) inheriting S971P's core.
  S2  (reported, not gating) uncached frame_geom_v1 on the caller's labelling: cases where its index-order tie-break
      selects a different physical relocatable square / core than the canonical-labelling computation.
usage: python tools/perm_control_v1.py OUT.json
"""
import json
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'lib'))
sys.path.insert(0, os.path.join(HERE, 'census'))
import frame_geom_v1 as G  # noqa: E402
import capcache_v1 as CC  # noqa: E402
import census_v2 as C2  # noqa: E402

CONFIGS = [  # (name, run-relative file, json path inside the file as census_v1 records it; '' = whole file)
    ('L3_S971P', '20260923-01/cons-lpx/exact/S971P_ref_4p67857483.exact.json', ''),
    ('L3_V2a-S971', '20260923-01/cons-lpx/exact/V2a-S971_ref_4p67857483.exact.json', ''),
    ('L4_S005', '20260923-01/cons-sym/exact/S005_rational.json', ''),
    ('L5_S006', '20260923-01/cons-sym/exact/S006_rational.json', ''),
    ('E1V', 'cons-frame-input:inputs/control_packing_at_V.json', ''),
    ('U_B8_96', '20260923-01/cons-e1local/campaigns/B8-basinhop-mixed/results.jsonl', '#96/config'),
    ('U_B8_82', '20260923-01/cons-e1local/campaigns/B8-basinhop-mixed/results.jsonl', '#82/config'),
    ('U_B8_97', '20260923-01/cons-e1local/campaigns/B8-basinhop-mixed/results.jsonl', '#97/config'),
    ('U_B4perm_27', '20260923-01/cons-e1local/campaigns/B4-permute/results.jsonl', '#27/config'),
]


def load(rel, jp):
    if rel.startswith('cons-frame-input:'):
        p = os.path.join(HERE, rel.split(':', 1)[1])
    else:
        p = os.path.join(RUNS, rel)
    if p.endswith('.jsonl'):
        ln = int(jp[1:].split('/')[0])
        o = json.loads(open(p, encoding='utf-8').read().splitlines()[ln])
        tag = '#%d' % ln
    else:
        o = json.load(open(p, encoding='utf-8'))
        tag = ''
    found = []
    C2.walk(o, tag, found)
    for (path, (L, sq, exact)) in found:
        if path == jp:
            return L, [tuple(s) for s in sq]
    raise KeyError((rel, jp))


def perms_for(sq, name):
    n = len(sq)
    q = math.pi / 2
    tilted = [i for i, s in enumerate(sq) if abs(s[2] - q * round(s[2] / q)) > 1e-6]
    axis = [i for i in range(n) if i not in tilted]
    out = [('identity', list(range(n))), ('reverse', list(range(n))[::-1])]
    for seed in (1, 2, 3, 4):
        p = list(range(n))
        random.Random('%s-%d' % (name, seed)).shuffle(p)
        out.append(('shuffle_%d' % seed, p))
    if len(tilted) >= 2:
        p = list(range(n))
        p[tilted[0]], p[tilted[1]] = p[tilted[1]], p[tilted[0]]
        out.append(('swap_tilted_%d_%d' % (tilted[0], tilted[1]), p))
    if tilted and axis:
        p = list(range(n))
        p[axis[0]], p[tilted[0]] = p[tilted[0]], p[axis[0]]
        out.append(('swap_axis_tilted_%d_%d' % (axis[0], tilted[0]), p))
    out.append(('cycle_1', [(j + 1) % n for j in range(n)]))
    return out


def phys_block(sqp, blk):
    """capacity block -> label-free form (index fields as physical square sets)."""
    out = {}
    for k, v in blk.items():
        out[k] = CC.physical(sqp, v) if k in CC.CAP_INDEX_LIST_FIELDS else v
    return out


def phys_classify(sqp, cl):
    return {'frame': CC.physical(sqp, cl['frame']),
            'word_squares': {w: tuple(tuple(sqp[i]) for i in v) for w, v in cl['word_squares'].items()},
            'reloc_single': tuple(sorted((tuple(sqp[int(i)]), tuple(v)) for i, v in cl['reloc_single'].items())),
            'reloc_greedy': tuple((tuple(sqp[m['square']]), m['wall'], m['u']) for m in cl['reloc_greedy']),
            'reloc_cfg': tuple(sorted(tuple(s) for s in cl['reloc_cfg'])),
            'label_free': {k: cl[k] for k in CC.CL_LABEL_FREE_FIELDS}}


def v1_key(L, sq):  # census_v1.py line 161, verbatim semantics
    return (round(L, 7),) + tuple(sorted((round(a, 3), round(b, 3), round(math.remainder(t, math.pi / 2), 3)) for (a, b, t) in sq))


def swapped(p):
    p = list(p)
    p[0], p[1] = p[1], p[0]
    return p


def main():
    out_path = sys.argv[1]
    cache = CC.CapCache()
    rowcache = CC.CapCache()
    v1cache = {}
    res = {'tool': 'tools/perm_control_v1.py', 'capcache': CC.VERSION, 'configs': [], 'checks': {}}
    ok = {k: True for k in ('P1', 'P2', 'P3', 'P4', 'P5', 'M1', 'M2')}
    v1_defects = []
    v1_labeldep = []
    keys_by_config = {}
    loaded = {}
    for name, rel, jp in CONFIGS:
        L, sq = load(rel, jp)
        loaded[name] = (L, sq)
        crec = {'name': name, 'source': rel + (jp and (' ' + jp)), 'L': L, 'relabellings': []}
        ref = None
        for pname, p in perms_for(sq, name):
            sqp = [sq[p[j]] for j in range(len(sq))]  # new label j holds old square p[j]
            blk, info = cache.lookup(L, sqp)
            pb = phys_block(sqp, blk)
            fresh = CC.map_capacity(G.capacity_classify_float(L, [sqp[i] for i in info['perm']]), info['perm'])
            p3 = (phys_block(sqp, fresh) == pb)
            cl, _ = CC.classify_canonical(L, sqp)
            pc = phys_classify(sqp, cl)
            # P5: the census_v2 row path itself (own cache), physical form of the row
            w_, pr_ = G.float_residuals(L, sqp)
            crow = C2.classify_row(L, sqp, w_, pr_, rowcache)
            prow = {'capacity': phys_block(sqp, crow['capacity']) if crow['capacity'] else None,
                    'reloc_single': tuple(sorted((tuple(sqp[int(i)]), tuple(v)) for i, v in crow['reloc_single'].items())),
                    'reloc_greedy': tuple((tuple(sqp[m['square']]), m['wall'], m['u']) for m in crow['reloc_greedy']),
                    'label_free': {k: crow[k] for k in ('L', 'level', 'res', 'f', 'k', 'axis_total', 'vector', 'words_canon', 'words_raw', 'core_fold_deg', 'f_reloc_greedy', 'reloc')}}
            # mismatch controls
            m1 = False
            try:
                cache.lookup_with_entry(L, sqp, info['key'], swapped(info['perm']))
            except CC.PermutationMismatch:
                m1 = True
            m2 = None
            if ref is not None:
                m2 = False
                try:
                    cache.lookup_with_entry(L, sqp, info['key'], ref['perm'])
                except CC.PermutationMismatch:
                    m2 = True
            # census_v1 emulation (sensitivity)
            k1 = v1_key(L, sqp)
            v1hit = k1 in v1cache
            if not v1hit:
                v1cache[k1] = (name, pname, G.capacity_classify_float(L, sqp))
            owner = v1cache[k1]
            v1c = phys_block(sqp, {f: owner[2].get(f) for f in CC.CAP_INDEX_LIST_FIELDS if f in owner[2]})
            v1u_blk = G.capacity_classify_float(L, sqp)  # v1 semantics without the cache (caller's labelling)
            v1u = phys_block(sqp, {f: v1u_blk.get(f) for f in CC.CAP_INDEX_LIST_FIELDS if f in v1u_blk})
            v1_cache_defect = v1c != v1u
            v1_label_dependent = any(v1u.get(f) != pb.get(f) for f in v1u)
            v1_labelfree_differs = any(owner[2].get(f) != v1u_blk.get(f) for f in CC.CAP_LABEL_FREE_FIELDS)
            row = {'relabelling': pname, 'perm': p, 'cache': info['cache'], 'key': info['key'][:16],
                   'core_after_relocation': blk.get('core_after_relocation'), 'relocatable_tilted': blk.get('relocatable_tilted'),
                   'interior_axis': blk.get('interior_axis'), 'P3_fresh_equal': p3, 'M1_detected': m1, 'M2_detected': m2,
                   'v1_emulation': {'hit': v1hit, 'owner': owner[0] + '/' + owner[1],
                                    'core_after_relocation_literal': owner[2].get('core_after_relocation'),
                                    'uncached_core_after_relocation': v1u_blk.get('core_after_relocation'),
                                    'cache_defect': v1_cache_defect, 'uncached_selection_differs_from_canonical': v1_label_dependent,
                                    'label_free_fields_differ': v1_labelfree_differs}}
            if ref is None:
                ref = {'pb': pb, 'pc': pc, 'prow': prow, 'key': info['key'], 'perm': info['perm']}
                if info['cache'] != 'miss':
                    ok['P2'] = False
                keys_by_config[name] = info['key']
            else:
                if pb != ref['pb']:
                    ok['P1'] = False
                    row['P1_fail'] = True
                if pc != ref['pc']:
                    ok['P4'] = False
                    row['P4_fail'] = True
                if prow != ref['prow']:
                    ok['P5'] = False
                    row['P5_fail'] = True
                if info['cache'] != 'hit' or info['key'] != ref['key']:
                    ok['P2'] = False
                if not m2:
                    ok['M2'] = False
            if not p3:
                ok['P3'] = False
            if not m1:
                ok['M1'] = False
            if v1_cache_defect:
                v1_defects.append({'config': name, 'relabelling': pname, 'owner': owner[0] + '/' + owner[1],
                                   'literal_core': owner[2].get('core_after_relocation'), 'correct_core': v1u_blk.get('core_after_relocation')})
            if v1_label_dependent:
                v1_labeldep.append({'config': name, 'relabelling': pname})
            crec['relabellings'].append(row)
        crec['physical_core_after_relocation'] = ref['pb'].get('core_after_relocation')
        crec['physical_relocatable_tilted'] = ref['pb'].get('relocatable_tilted')
        crec['label_free'] = {k: ref['pb'][k] for k in ('f_min', 'f_max', 'G_T', 'vectors', 'representative', 'tilt_deg')}
        res['configs'].append(crec)
    # P2 (continued): distinct configurations never share an entry
    distinct_keys = len(set(keys_by_config.values())) == len(keys_by_config)
    ok['P2'] = ok['P2'] and distinct_keys
    # M3: V2a squares with S971P's entry
    La, A = loaded['L3_V2a-S971']
    Lb, B = loaded['L3_S971P']
    pa, _ = CC.canonical_perm(A)
    m3 = False
    try:
        cache.lookup_with_entry(La, A, keys_by_config['L3_S971P'], pa)
    except CC.PermutationMismatch as e:
        m3 = True
        m3_msg = str(e)[:160]
    # M3b: same side value forced (S971P's L with V2a's squares), so the detection must come from the square comparison
    m3b = False
    try:
        cache.lookup_with_entry(Lb, A, keys_by_config['L3_S971P'], pa)
    except CC.PermutationMismatch as e:
        m3b = 'square' in str(e)
        m3b_msg = str(e)[:160]
    # M4: corrupted cache (v1-style coarse-key alias)
    bad = CC.CapCache()
    bad.lookup(Lb, B)
    pa_, _ = CC.canonical_perm(A)
    alias = CC.key_digest(La, [tuple(A[i]) for i in pa_])
    bad.entries[alias] = bad.entries[keys_by_config['L3_S971P']]
    m4 = False
    try:
        bad.lookup(La, A)
    except CC.PermutationMismatch as e:
        m4 = True
        m4_msg = str(e)[:160]
    # physical correspondence of the separately computed L3 cores (nearest-centre matching V2a -> S971P)
    match = [min(range(17), key=lambda j: (A[i][0] - B[j][0]) ** 2 + (A[i][1] - B[j][1]) ** 2) for i in range(17)]
    maxdev = max(max(abs(A[i][0] - B[match[i]][0]), abs(A[i][1] - B[match[i]][1])) for i in range(17))
    ca = cache.lookup(La, A)[0]
    cb = cache.lookup(Lb, B)[0]
    core_a_mapped = sorted(match[i] for i in ca['core_after_relocation'])
    l3 = {'V2a_core_after_relocation': ca['core_after_relocation'], 'V2a_relocatable': ca['relocatable_tilted'],
          'S971P_core_after_relocation': cb['core_after_relocation'], 'S971P_relocatable': cb['relocatable_tilted'],
          'V2a_to_S971P_matching': match, 'max_centre_deviation': maxdev,
          'V2a_core_mapped_to_S971P_labels': core_a_mapped,
          'same_physical_core_up_to_matching': core_a_mapped == sorted(cb['core_after_relocation']),
          'v1_census_row_for_V2a_core': [9, 10, 11, 13, 14, 15, 16],
          'v1_core_is_physical_V2a_core': sorted(ca['core_after_relocation']) == [9, 10, 11, 13, 14, 15, 16]}
    v2a_inherited = any(d['config'] == 'L3_V2a-S971' and d['relabelling'] == 'identity' for d in v1_defects)
    res['checks'] = {
        'P1_physical_capacity_invariant': ok['P1'], 'P2_cache_hits_identical': ok['P2'], 'P2_distinct_configs_distinct_keys': distinct_keys,
        'P3_cached_equals_fresh': ok['P3'], 'P4_row_classification_invariant': ok['P4'], 'P5_census_v2_row_invariant': ok['P5'],
        'M1_mismatched_permutation_detected': ok['M1'], 'M2_stale_permutation_detected': ok['M2'],
        'M3_cross_config_detected': m3, 'M3_message': m3_msg if m3 else None,
        'M3b_same_L_square_mismatch_detected': m3b, 'M3b_message': m3b_msg if m3b else None,
        'M4_corrupted_cache_detected': m4, 'M4_message': m4_msg if m4 else None,
        'S1_v1_emulation_defects': len(v1_defects), 'S1_v1_V2a_identity_inherits_wrong_core': v2a_inherited,
        'S1_v1_defect_list': v1_defects[:40],
        'S2_uncached_v1_selection_label_dependent': len(v1_labeldep), 'S2_list': v1_labeldep[:40]}
    res['L3_pair'] = l3
    res['cache_stats'] = cache.stats
    res['n_lookups'] = sum(len(c['relabellings']) for c in res['configs'])
    res['pass'] = all([ok['P1'], ok['P2'], ok['P3'], ok['P4'], ok['P5'], ok['M1'], ok['M2'], m3, m3b, m4, len(v1_defects) > 0, v2a_inherited])
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print(json.dumps({k: v for k, v in res['checks'].items() if k not in ('S1_v1_defect_list', 'S2_list')}))
    print('L3', json.dumps({k: l3[k] for k in ('V2a_core_after_relocation', 'V2a_relocatable', 'S971P_core_after_relocation', 'S971P_relocatable', 'same_physical_core_up_to_matching', 'max_centre_deviation')}))
    print('pass', res['pass'])


if __name__ == '__main__':
    main()
