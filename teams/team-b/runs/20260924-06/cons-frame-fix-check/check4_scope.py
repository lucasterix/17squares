"""Item 4 (cons-frame-fix-check): own dry recount of the census_v1 CAPCACHE defect scope (producer claim: 3,646 keys,
238 shared keys over 1,649 rows, 1,411 inherited rows, 90 relabelled, 80 rows whose literal core indices name the wrong
physical squares: 79 at U, 1 at L3).

Row set: census_v2.iter_kept (producer's re-export of the census_v1 scan) is used ONLY to enumerate the kept rows with
their squares; the enumeration is cross-checked row by row against the git-excluded census/census_v1.json (sha256
6f2894be..., checked in check1) on (file, path, L) after census_v1's stable sort by L.  Everything else is own code:
old key (census_v1 line 161, re-typed), owner = first kept row of each key in scan order, the capacity block of every
row compared with the owner's (must be identical), nearest-centre matching (must be a bijection), literal versus
physically transported index sets.  No capacity is computed.  Classification-level diagnostic; proves nothing.
Replay: python check4_scope.py   (writes check4_scope.json; a few CPU-min)
"""
import json
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-05', 'cons-frame'))
sys.path.insert(0, os.path.join(PROD, 'lib'))
sys.path.insert(0, os.path.join(PROD, 'census'))
import census_v2 as C2  # noqa: E402

FIELDS = ('core_after_relocation', 'relocatable_tilted', 'interior_axis')


def old_key(L, sq):
    return (round(L, 7),) + tuple(sorted((round(a, 3), round(b, 3), round(math.remainder(t, math.pi / 2), 3)) for (a, b, t) in sq))


def main():
    stats = {'files': 0, 'configs': 0, 'below_cut': 0, 'dropped_infeasible': 0, 'kept': 0, 'parse_errors': 0}
    rows = []
    for (relf, jp, L, sq, exact, w, pr) in C2.iter_kept(C2.SOURCES, stats):
        rows.append((relf, jp, L, sq))
    v1 = json.load(open(os.path.join(PROD, 'census', 'census_v1.json'), encoding='utf-8'))
    # census_v1 sorted rows by L (stable); reproduce and compare
    order = sorted(range(len(rows)), key=lambda i: rows[i][2])
    if len(order) != len(v1['rows']):
        raise RuntimeError('row count differs %d %d' % (len(order), len(v1['rows'])))
    cap_of = {}
    for pos, i in enumerate(order):
        r1 = v1['rows'][pos]
        if (r1['file'], r1['path'], r1['L']) != (rows[i][0], rows[i][1], rows[i][2]):
            raise RuntimeError('row mismatch at %d' % pos)
        cap_of[i] = (r1['capacity'], r1['level'])
    if stats != v1['stats']:
        raise RuntimeError('stats differ')
    owner = {}
    members = {}
    for i, (relf, jp, L, sq) in enumerate(rows):
        if L < 4.6801254:
            k = old_key(L, sq)
            owner.setdefault(k, i)
            members.setdefault(k, []).append(i)
    shared = {k: m for k, m in members.items() if len(m) > 1}
    res = {'kept': len(rows), 'cache_keys': len(members), 'shared_keys': len(shared),
           'rows_in_shared': sum(len(m) for m in shared.values()), 'non_owner_rows': sum(len(m) - 1 for m in shared.values())}
    by_level = {}
    block_identical = True
    nonbij = 0
    maxdev = 0.0
    examples = []
    for k, m in shared.items():
        o = m[0]
        Lo, so = rows[o][2], rows[o][3]
        capo = cap_of[o][0]
        for i in m[1:]:
            Li, si = rows[i][2], rows[i][3]
            capi, lvl = cap_of[i]
            if capi != capo:
                block_identical = False
            # nearest-centre matching owner index c -> row index
            mt = []
            dev = 0.0
            for c in range(17):
                j = min(range(17), key=lambda j: (so[c][0] - si[j][0]) ** 2 + (so[c][1] - si[j][1]) ** 2)
                mt.append(j)
                dev = max(dev, abs(so[c][0] - si[j][0]), abs(so[c][1] - si[j][1]),
                          abs(math.remainder(so[c][2] - si[j][2], math.pi / 2)))
            if sorted(mt) != list(range(17)):
                nonbij += 1
                continue
            maxdev = max(maxdev, dev)
            lv = lvl or 'other'
            d = by_level.setdefault(lv, {'non_owner': 0, 'relabelled': 0, 'exact_duplicate': 0, 'wrong_core': 0,
                                         'wrong_any_index_field': 0, 'wrong_relocatable': 0, 'max_dev': 0.0})
            d['non_owner'] += 1
            d['max_dev'] = max(d['max_dev'], dev)
            if mt != list(range(17)):
                d['relabelled'] += 1
            if dev == 0.0:
                d['exact_duplicate'] += 1
            wrong = {}
            for fld in FIELDS:
                lit = capo.get(fld)
                if lit is None:
                    continue
                phys = sorted(mt[c] for c in lit)
                wrong[fld] = sorted(lit) != phys
            if wrong.get('core_after_relocation'):
                d['wrong_core'] += 1
            if wrong.get('relocatable_tilted'):
                d['wrong_relocatable'] += 1
            if any(wrong.values()):
                d['wrong_any_index_field'] += 1
                if len(examples) < 6:
                    examples.append({'row': rows[i][0] + rows[i][1], 'owner': rows[o][0] + rows[o][1], 'level': lv,
                                     'literal_core': capo.get('core_after_relocation'),
                                     'physical_core': sorted(mt[c] for c in capo.get('core_after_relocation') or [])})
    res.update({'owner_block_identical_for_all_members': block_identical, 'non_bijective': nonbij, 'max_dev': maxdev,
                'by_level': by_level,
                'total_relabelled': sum(d['relabelled'] for d in by_level.values()),
                'total_wrong_core': sum(d['wrong_core'] for d in by_level.values()),
                'total_wrong_any_index_field': sum(d['wrong_any_index_field'] for d in by_level.values()),
                'total_wrong_relocatable': sum(d['wrong_relocatable'] for d in by_level.values()),
                'examples': examples})
    with open(os.path.join(HERE, 'check4_scope.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    print(json.dumps({k: v for k, v in res.items() if k != 'examples'}, sort_keys=True))


if __name__ == '__main__':
    main()
