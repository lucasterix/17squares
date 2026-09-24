"""cons-frame zero-CPU census, version census_v2 (own code; stdlib).  CLASSIFICATION ONLY (floats with stated
tolerances); it proves nothing and excludes nothing.  NOT run as a new census (queue B-20260923-004 rev 8: the
completed census_v1 is not repeated); census_v2 is the repaired driver for any REUSE.

v2 = v1 with the CAPCACHE repair (non-author check 20260924-05 N1):
  * v1 keyed CAPCACHE on the sorted squares rounded to 1e-3 but cached ORDER-DEPENDENT indices
    (interior_axis, relocatable_tilted, core_after_relocation); a relabelled (or a physically different but 1e-3-close)
    configuration received indices naming the wrong physical squares.  v2 uses lib/capcache_v1.py: canonical
    labelling, computation on the canonical labelling, exact-float key, exact permutation verification on every
    use, indices mapped back to the row's own labels.
  * the row-level classify_float is also computed on the canonical labelling and mapped back
    (capcache_v1.classify_canonical), so index-order tie-breaks are decided physically.
  * each row records its labelling: canonical permutation, cache status (miss / hit / ambiguous), key digest, and
    'relabelled_duplicate_of' (first earlier kept row with the same label-free rounded key; v1's 'seen' key was
    order-dependent, so relabelled copies stay separate rows exactly as in v1 and are now flagged).
  * options --sources (comma list of run-relative directories) and --max-files N for smoke tests of the driver.
Unchanged: scan order, parsing, the 4.6 < L < 4.70 cut, v1's dedup key, the feasibility filter, tolerances, levels,
the premise rule of census/PREREG_census.json.

usage: python census/census_v2.py OUT.json [--sources a,b] [--max-files N]
"""
import json, os, sys, math, hashlib, glob
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'lib'))
import frame_geom_v1 as G  # noqa: E402
import capcache_v1 as CC  # noqa: E402

RUNS = os.path.normpath(os.path.join(HERE, '..', '..'))
SOURCES = ['20260923-01/cons-free', '20260923-01/cons-assembly', '20260923-01/cons-sym', '20260923-01/cons-class',
           '20260923-01/cons-e1local', '20260923-01/cons-lpx', '20260923-02/cons-pt', '20260924-02/cons-infl',
           '20260924-04/cons-obst']
LEVELS = [('U', 4.675530093604551), ('L2', 4.6776483), ('L3', 4.6785748), ('L4', 4.6789264), ('L5', 4.6801253)]
LEVEL_TOL = 6e-8
VERSION = 'census_v2'
CUT = 4.70


def num(v):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        if '/' in v:
            return float(F(v))
        return float(v)
    raise ValueError


def parse_cfg(o):
    if not isinstance(o, dict):
        return None
    sq = o.get('squares')
    if not isinstance(sq, list) or len(sq) != 17:
        return None
    Lv = o.get('L', o.get('L_str'))
    if Lv is None:
        return None
    try:
        L = num(Lv)
        out = []
        exact = False
        for s in sq:
            if isinstance(s, dict):
                if 'theta' in s:
                    out.append((num(s['x']), num(s['y']), num(s['theta'])))
                elif 'cos' in s and 'sin' in s:
                    c, si = num(s['cos']), num(s['sin'])
                    out.append((num(s['x']), num(s['y']), math.atan2(si, c)))
                    exact = True
                else:
                    return None
            elif isinstance(s, (list, tuple)) and len(s) >= 3:
                out.append((num(s[0]), num(s[1]), num(s[2])))
            else:
                return None
    except (ValueError, TypeError, ZeroDivisionError):
        return None
    return L, out, exact


def walk(o, path, found):
    c = parse_cfg(o)
    if c is not None:
        found.append((path, c))
        return
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, path + '/' + str(k), found)
    elif isinstance(o, list):
        for k, v in enumerate(o):
            walk(v, path + '[%d]' % k, found)


def level_of(L):
    for name, v in LEVELS:
        if abs(L - v) <= LEVEL_TOL:
            return name
    return None


def iter_kept(sources, stats, max_files=None):
    """census_v1 scan, unchanged order and filters: yields (relf, jp, L, sq, exact, w, pr) for every kept row."""
    seen = set()
    for src in sources:
        base = os.path.join(RUNS, src)
        for root, dirs, files in os.walk(base):
            dirs.sort()
            for fn in sorted(files):
                if not (fn.endswith('.json') or fn.endswith('.jsonl')):
                    continue
                p = os.path.join(root, fn)
                if os.path.getsize(p) > 40_000_000:
                    continue
                if max_files is not None and stats['files'] >= max_files:
                    return
                stats['files'] += 1
                try:
                    txt = open(p, encoding='utf-8').read()
                except (UnicodeDecodeError, OSError):
                    stats['parse_errors'] += 1
                    continue
                objs = []
                if fn.endswith('.jsonl'):
                    for ln, line in enumerate(txt.splitlines()):
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            objs.append(('#%d' % ln, json.loads(line)))
                        except ValueError:
                            stats['parse_errors'] += 1
                else:
                    try:
                        objs.append(('', json.loads(txt)))
                    except ValueError:
                        stats['parse_errors'] += 1
                        continue
                relf = os.path.relpath(p, RUNS).replace(os.sep, '/')
                for tag, o in objs:
                    found = []
                    walk(o, tag, found)
                    for (jp, (L, sq, exact)) in found:
                        stats['configs'] += 1
                        if not (4.6 < L < CUT):
                            continue
                        stats['below_cut'] += 1
                        key = (round(L, 9),) + tuple((round(a, 6), round(b, 6), round(math.remainder(t, math.pi / 2), 6)) for (a, b, t) in sq)
                        if key in seen:
                            continue
                        seen.add(key)
                        w, pr = G.float_residuals(L, sq)
                        if min(w, pr) < -1e-7:
                            stats['dropped_infeasible'] += 1
                            continue
                        stats['kept'] += 1
                        yield relf, jp, L, sq, exact, w, pr


def label_free_key(L, sq):
    """v1 dedup resolution (1e-9 on L, 1e-6 on coordinates) but sorted, i.e. independent of the labelling."""
    return (round(L, 9),) + tuple(sorted((round(a, 6), round(b, 6), round(math.remainder(t, math.pi / 2), 6)) for (a, b, t) in sq))


def classify_row(L, sq, w, pr, cache):
    """One census row (v1 fields) with every index field in the row's own labels, computed on the canonical labelling."""
    cl, cinfo = CC.classify_canonical(L, sq)
    can = G.canonical(cl['words'], cl['corners'])
    if cl['reloc_greedy']:
        cr, _ = CC.classify_canonical(L, cl['reloc_cfg'])
        wr2, pr2 = G.float_residuals(L, cl['reloc_cfg'])
        canr = G.canonical(cr['words'], cr['corners'])
        rel = {'vector': canr['vector'], 'words': canr['words'], 'f': cr['f'], 'res': [wr2, pr2]}
    else:
        rel = {'vector': can['vector'], 'words': can['words'], 'f': cl['f'], 'res': [w, pr]}
    cap, info = None, {'cache': None, 'perm': cinfo['perm'], 'key': None}
    if L < 4.6801254:
        cap, info = cache.lookup(L, sq)
    row = {'L': L, 'level': level_of(L), 'res': [w, pr], 'f': cl['f'], 'k': cl['k'], 'axis_total': cl['axis_total'],
           'vector': can['vector'], 'words_canon': can['words'], 'words_raw': cl['words'],
           'core_fold_deg': cl['core_fold_deg'], 'reloc_single': cl['reloc_single'],
           'f_reloc_greedy': cl['f_reloc_greedy'], 'reloc_greedy': cl['reloc_greedy'],
           'reloc': rel, 'capacity': cap,
           'labelling': {'canonical_perm': info['perm'], 'ambiguous': cinfo['ambiguous'], 'cache': info['cache'], 'cache_key_sha256': info['key']}}
    return row


def main():
    args = sys.argv[1:]
    out_path = args[0]
    sources = SOURCES
    max_files = None
    if '--sources' in args:
        sources = args[args.index('--sources') + 1].split(',')
    if '--max-files' in args:
        max_files = int(args[args.index('--max-files') + 1])
    stats = {'files': 0, 'configs': 0, 'below_cut': 0, 'dropped_infeasible': 0, 'kept': 0, 'parse_errors': 0}
    rows = []
    cache = CC.CapCache()
    lf_seen = {}
    for (relf, jp, L, sq, exact, w, pr) in iter_kept(sources, stats, max_files):
        r = classify_row(L, sq, w, pr, cache)
        lk = label_free_key(L, sq)
        r = dict({'file': relf, 'path': jp, 'exact_format': exact}, **r)
        r['labelling']['relabelled_duplicate_of'] = lf_seen.get(lk)
        lf_seen.setdefault(lk, relf + jp)
        rows.append(r)
    rows.sort(key=lambda r: r['L'])
    # summaries
    by_level = {}
    for r in rows:
        lv = r['level'] or ('other<%.7f' % r['L'] if r['L'] < 4.6801254 else None)
        if lv is None:
            continue
        d = by_level.setdefault(lv, {'n': 0, 'vectors': {}, 'vectors_reloc': {}, 'f_range': [99, -1], 'f_reloc_range': [99, -1], 'words': {}, 'words_reloc': {}})
        d['n'] += 1
        d['vectors'][r['vector']] = d['vectors'].get(r['vector'], 0) + 1
        d['vectors_reloc'][r['reloc']['vector']] = d['vectors_reloc'].get(r['reloc']['vector'], 0) + 1
        wk2 = ' '.join('%s:%s' % (w, r['reloc']['words'][w]) for w in G.WALLS)
        d['words_reloc'][wk2] = d['words_reloc'].get(wk2, 0) + 1
        d['f_range'] = [min(d['f_range'][0], r['f']), max(d['f_range'][1], r['f'])]
        d['f_reloc_range'] = [min(d['f_reloc_range'][0], r['f_reloc_greedy']), max(d['f_reloc_range'][1], r['f_reloc_greedy'])]
        wk = ' '.join('%s:%s' % (w, r['words_canon'][w]) for w in G.WALLS)
        d['words'][wk] = d['words'].get(wk, 0) + 1
    for r in rows:
        cap = r.get('capacity')
        lv = r['level']
        if cap is None or lv is None:
            continue
        d = by_level[lv]
        d.setdefault('feasible_vectors', {})
        d.setdefault('representative', {})
        d.setdefault('frame_complete', [0, 0])
        d.setdefault('f_minmax', [99, -1])
        d['frame_complete'][0 if cap['frame_complete'] else 1] += 1
        d['f_minmax'] = [min(d['f_minmax'][0], cap['f_min']), max(d['f_minmax'][1], cap['f_max'])]
        for fk, vs in cap['vectors'].items():
            for v in vs:
                d['feasible_vectors'][fk + ':' + v] = d['feasible_vectors'].get(fk + ':' + v, 0) + 1
        for fk, v in cap['representative'].items():
            if v:
                d['representative'][fk + ':' + v] = d['representative'].get(fk + ':' + v, 0) + 1
    # premise test (pre-registered rule, see census/PREREG_census.json): minimum number of vectors hitting every level
    import itertools
    lvl_sets = {name: set(by_level[name].get('feasible_vectors', {})) for name, _ in LEVELS if name in by_level}
    universe = sorted(set().union(*lvl_sets.values())) if lvl_sets else []
    hit = None
    for size in range(1, 6):
        for combo in itertools.combinations(universe, size):
            if all(lvl_sets[n] & set(combo) for n in lvl_sets):
                hit = list(combo)
                break
        if hit:
            break
    # f_max reading: per structure only the vectors at its maximal frame count f_max (after iterated relocation)
    fmax_sets = {}
    for r in rows:
        cap = r.get('capacity')
        if cap is None or r['level'] is None:
            continue
        fk = str(cap['f_max'])
        fmax_sets.setdefault(r['level'], {})
        for v in cap['vectors'].get(fk, []):
            fmax_sets[r['level']][fk + ':' + v] = fmax_sets[r['level']].get(fk + ':' + v, 0) + 1
    for name in fmax_sets:
        by_level[name]['fmax_vectors'] = fmax_sets[name]
    universe2 = sorted(set().union(*[set(v) for v in fmax_sets.values()])) if fmax_sets else []
    hit2 = None
    for size in range(1, 6):
        for combo in itertools.combinations(universe2, size):
            if all(set(fmax_sets[n]) & set(combo) for n in fmax_sets):
                hit2 = list(combo)
                break
        if hit2:
            break
    rep_sets = {name: set(by_level[name].get('representative', {})) for name, _ in LEVELS if name in by_level}
    rep_union = sorted(set().union(*rep_sets.values())) if rep_sets else []
    premise = {'rule': 'premise holds iff some set of <= 3 D4-canonical count vectors (with f) meets the feasible-vector set of each of the five levels',
               'min_hitting_set': hit, 'min_hitting_set_size': len(hit) if hit else None,
               'holds': bool(hit) and len(hit) <= 3,
               'representative_union': rep_union, 'representative_union_size': len(rep_union),
               'fmax_reading': {'rule': 'same test restricted to the vectors of each structure at its maximal frame count f_max (loose squares relocated)',
                                'min_hitting_set': hit2, 'size': len(hit2) if hit2 else None, 'holds': bool(hit2) and len(hit2) <= 3}}
    if max_files is not None or sources != SOURCES:
        premise['WARNING'] = 'partial scan (--sources/--max-files): smoke test of the driver, not a census; the premise fields are meaningless'
        premise['holds'] = None
        premise['fmax_reading']['holds'] = None
    vec_all = {}
    for r in rows:
        if r['L'] < 4.70:
            vec_all[r['vector']] = vec_all.get(r['vector'], 0) + 1
    res = {'tool': 'census/census_v2.py', 'tool_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(),
           'lib': 'lib/frame_geom_v1.py', 'lib_sha256': hashlib.sha256(open(os.path.join(HERE, 'lib', 'frame_geom_v1.py'), 'rb').read()).hexdigest(),
           'capcache': 'lib/capcache_v1.py', 'capcache_sha256': hashlib.sha256(open(os.path.join(HERE, 'lib', 'capcache_v1.py'), 'rb').read()).hexdigest(),
           'cache_stats': cache.stats, 'partial_scan': max_files is not None or sources != SOURCES,
           'tolerances': {'axis_rad': 1e-6, 'flush': 1e-6, 'intrusion': 1e-9, 'feasible_residual': -1e-7, 'level': LEVEL_TOL},
           'sources': sources, 'stats': stats, 'premise': premise, 'by_level': by_level, 'vectors_below_4p70': vec_all, 'rows': rows}
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(stats))
    for lv in sorted(by_level, key=lambda k: (k[0] != 'U', k)):
        pass
    for name, _ in LEVELS:
        if name in by_level:
            d = by_level[name]
            print(name, d['n'], 'f', d['f_range'], 'f_reloc', d['f_reloc_range'], json.dumps(d['vectors']))
            print('   reloc:', json.dumps(d['vectors_reloc']))
            print('   frame_complete', d.get('frame_complete'), 'f', d.get('f_minmax'), 'rep', json.dumps(d.get('representative')))
            print('   n_feasible_vectors', len(d.get('feasible_vectors', {})), 'fmax vectors', json.dumps(d.get('fmax_vectors')))
    print(json.dumps(premise))


if __name__ == '__main__':
    main()
