"""cons-frame scope scan of the census_v1 CAPCACHE defect, version capcache_scope_scan_v1 (own code; stdlib; never
run with -O).  DRY SCAN: it re-reads the census_v1 inputs in census_v1's exact scan order (census_v2.iter_kept, same
filters) but computes NO capacity classification; the completed census is not rerun and census/census_v1.json is only
read.  CLASSIFICATION-LEVEL DIAGNOSTIC (floats); proves nothing about packings.

census_v1 computed capacity_classify_float for the FIRST kept row of each CAPCACHE key (the 'owner', in scan order) and
copied that block to every later row with the same key (sorted squares rounded to 1e-3, L rounded to 1e-7).  For every
non-owner row this scan
  * matches the row's squares to the owner's squares by nearest centre (unique: centres of a float-feasible
    configuration are ~1 apart; the matching is checked to be a bijection),
  * records whether the matching is the identity (same labelling) and the maximal coordinate deviation
    (0 = exact relabelling/duplicate; > 0 = a physically different configuration merged by the coarse key),
  * for each cached index field (core_after_relocation, relocatable_tilted, interior_axis) compares the literal indices
    (what census_v1 and exact_levels_v1/v2 used) with the physically corresponding indices (the owner's squares
    transported through the matching).  A difference means the census row names the wrong physical squares.
The label-free fields (vectors, f_min, f_max, representative) of non-owner rows with deviation > 0 were computed for a
neighbouring configuration; whether a fresh computation would change them is NOT decided here (that would be a
census rerun, which queue revision 17 does not request).
usage: python tools/capcache_scope_scan_v1.py OUT.json
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'lib'))
sys.path.insert(0, os.path.join(HERE, 'census'))
import census_v2 as C2  # noqa: E402

FIELDS = ('core_after_relocation', 'relocatable_tilted', 'interior_axis')


def v1_key(L, sq):  # census_v1.py line 161
    return (round(L, 7),) + tuple(sorted((round(a, 3), round(b, 3), round(math.remainder(t, math.pi / 2), 3)) for (a, b, t) in sq))


def fold(t):
    return math.remainder(t, math.pi / 2)


def main():
    out_path = sys.argv[1]
    census = json.load(open(os.path.join(HERE, 'census', 'census_v1.json'), encoding='utf-8'))
    crow = {(r['file'], r['path']): r for r in census['rows']}
    stats = {'files': 0, 'configs': 0, 'below_cut': 0, 'dropped_infeasible': 0, 'kept': 0, 'parse_errors': 0}
    owners = {}
    seq = []
    for (relf, jp, L, sq, exact, w, pr) in C2.iter_kept(C2.SOURCES, stats):
        seq.append((relf, jp))
        if L >= 4.6801254:
            continue
        k = v1_key(L, sq)
        if k not in owners:
            owners[k] = {'row': (relf, jp), 'L': L, 'sq': sq, 'members': []}
        else:
            owners[k]['members'].append(((relf, jp), L, sq))
    same_rows = (stats['kept'] == len(census['rows']) and set(seq) == set(crow) and stats == census['stats'])
    groups = [g for g in owners.values() if g['members']]
    n_shared = sum(1 + len(g['members']) for g in groups)
    out = {'tool': 'tools/capcache_scope_scan_v1.py', 'census_v1_stats': census['stats'], 'rescan_stats': stats,
           'rescan_reproduces_census_rows': same_rows, 'cache_keys': len(owners), 'shared_groups': len(groups),
           'rows_in_shared_groups': n_shared, 'non_owner_rows': n_shared - len(groups)}
    by_level = {}
    affected = []
    block_mismatch = 0
    maxdev_all = 0.0
    nonbij = 0
    for g in groups:
        orow = crow[g['row']]
        oblk = orow['capacity']
        osq = g['sq']
        for (rk, L, sq) in g['members']:
            r = crow[rk]
            lv = r['level'] or 'other'
            d = by_level.setdefault(lv, {'non_owner_rows': 0, 'relabelled': 0, 'physically_different': 0, 'exact_same_labelling_duplicate': 0,
                                         'index_affected': 0, 'core_affected': 0, 'max_deviation': 0.0})
            d['non_owner_rows'] += 1
            if r['capacity'] != oblk:
                block_mismatch += 1
            match = [min(range(17), key=lambda j: (sq[i][0] - osq[j][0]) ** 2 + (sq[i][1] - osq[j][1]) ** 2) for i in range(17)]
            if sorted(match) != list(range(17)):
                nonbij += 1
                continue
            dev = max(max(abs(sq[i][0] - osq[match[i]][0]), abs(sq[i][1] - osq[match[i]][1]),
                          abs(math.remainder(fold(sq[i][2]) - fold(osq[match[i]][2]), math.pi / 2))) for i in range(17))
            dev = max(dev, abs(L - g['L']))
            maxdev_all = max(maxdev_all, dev)
            d['max_deviation'] = max(d['max_deviation'], dev)
            relab = match != list(range(17))
            if relab:
                d['relabelled'] += 1
            if dev > 0:
                d['physically_different'] += 1
            if not relab and dev == 0:
                d['exact_same_labelling_duplicate'] += 1
            inv = {j: i for i, j in enumerate(match)}  # owner label -> row label
            bad = {}
            for f in FIELDS:
                lit = oblk.get(f)
                if lit is None:
                    continue
                phys = [inv[j] for j in lit]
                if sorted(phys) != sorted(lit) or (f == 'relocatable_tilted' and phys != lit):
                    bad[f] = {'literal': lit, 'physical': sorted(phys) if f != 'relocatable_tilted' else phys}
            if bad:
                d['index_affected'] += 1
                if 'core_after_relocation' in bad:
                    d['core_affected'] += 1
                affected.append({'file': rk[0], 'path': rk[1], 'level': r['level'], 'L': L, 'owner': '%s %s' % g['row'],
                                 'max_deviation': dev, 'fields': bad})
    out.update({'owner_block_copied_to_every_member': block_mismatch == 0, 'non_bijective_matchings': nonbij,
                'max_deviation_all': maxdev_all, 'by_level': by_level, 'n_index_affected': len(affected),
                'index_affected_rows': affected})
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps({k: v for k, v in out.items() if k != 'index_affected_rows'}, indent=1))


if __name__ == '__main__':
    main()
