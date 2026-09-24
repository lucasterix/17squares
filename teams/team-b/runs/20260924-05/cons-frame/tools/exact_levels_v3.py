"""cons-frame exact frame+core realisations of catalogue levels, version exact_levels_v3 (own code; stdlib; never run
with -O).  Supersedes exact_levels_v1/v2 for any reuse; their outputs (controls/exact_levels_v1_run1.json,
controls/exact_levels_v2.json) are kept unchanged as records of the completed batch.

Why v3: v1/v2 took the core from census/census_v1.json (capacity.core_after_relocation).  Those indices come from
census_v1's CAPCACHE, whose sorted/rounded key maps a relabelled or 1e-8-close configuration onto another row's
ORDER-DEPENDENT indices (non-author check 20260924-05, N1).  For the L3 export V2a-S971 the census row therefore carried
S971P's core [9,10,11,13,14,15,16], which in V2a's labelling drops a different physical square; the exact greedy then
found T-wall capacity 1.  v3 computes the core directly from the export with lib/capcache_v1.py (canonical labelling,
exact-key cache, exact permutation verification), with no dependency on census_v1.json.

For each export: float classification (capcache_v1) -> core = core_after_relocation in the export's own labels,
f = f_max, target = representative D4-canonical vector at f_max; every raw (occupied corners, non-corner counts)
whose canonical form equals the target is tried with the EXACT greedy of Lemma FE (Fractions, frame_geom_v1); the
first success is written as a full 17-square candidate and checked by the own exact check (frame_geom_v1.exact_check),
the own comparison with U (exact_admit_v1.cmpU) and the master verifier (geometry exit 0, --require-improvement
exit 1 expected).  Also recorded: the exact per-wall greedy capacity (all corners occupied) with the v3 core and with
the literal census_v1 core indices, so the index-mapping diagnosis can be replayed.  This realises the side value of
each export exactly as frame + core; it proves nothing about other packings and excludes nothing.
usage: python tools/exact_levels_v3.py OUTDIR
"""
import hashlib
import itertools
import json
import os
import sys
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'lib'))
sys.path.insert(0, os.path.join(HERE, 'tools'))
sys.path.insert(0, os.path.join(HERE, 'census'))
import frame_geom_v1 as G  # noqa: E402
import capcache_v1 as CC  # noqa: E402
import census_v2 as C2  # noqa: E402
import exact_admit_v1 as XA  # noqa: E402
from controls_v1 import verifier, write_cand, strip4, wall_report  # noqa: E402

# (level, run-relative export, literal census_v1 core indices of that row, recorded for the diagnosis)
EXPORTS = [('L3', '20260923-01/cons-lpx/exact/V2a-S971_ref_4p67857483.exact.json', [9, 10, 11, 13, 14, 15, 16]),
           ('L3', '20260923-01/cons-lpx/exact/S971P_ref_4p67857483.exact.json', [9, 10, 11, 13, 14, 15, 16]),
           ('L4', '20260923-01/cons-sym/exact/S005_rational.json', [0, 2, 4, 6, 7, 9, 14]),
           ('L5', '20260923-01/cons-sym/exact/S006_rational.json', [1, 3, 4, 6, 7, 8, 9, 13])]
START = {'B': ('L', 'B'), 'R': ('B', 'R'), 'T': ('R', 'T'), 'L': ('T', 'L')}
END = {'B': ('B', 'R'), 'R': ('R', 'T'), 'T': ('T', 'L'), 'L': ('L', 'B')}


def canon(m, occ):
    cnt = {w: m[w] + occ[START[w]] + occ[END[w]] for w in G.WALLS}
    cs = {w: occ[START[w]] for w in G.WALLS}
    return G.canonical_vector(cnt, cs)


def caps_all_corners(core, L):
    intr = {w: [] for w in G.WALLS}
    for sq in core:
        for w in G.WALLS:
            I = G.intrusion_exact(sq, w, L)
            if I is not None:
                intr[w].append(I)
    out = {}
    for w in G.WALLS:
        n = 0
        while G.greedy_place(intr[w], F(1), L - 1, n + 1) is not None and n < 8:
            n += 1
        out[w] = n
    return out


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    cache = CC.CapCache()
    res = {'tool': 'tools/exact_levels_v3.py', 'tool_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(),
           'capcache_sha256': hashlib.sha256(open(os.path.join(HERE, 'lib', 'capcache_v1.py'), 'rb').read()).hexdigest(),
           'frame_geom_sha256': hashlib.sha256(open(os.path.join(HERE, 'lib', 'frame_geom_v1.py'), 'rb').read()).hexdigest(),
           'levels': []}
    for lv, rel, v1core in EXPORTS:
        path = os.path.join(REPO, 'teams', 'team-b', 'runs', rel)
        d = json.load(open(path, encoding='utf-8'))
        L = F(d['L'])
        sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
        found_f = []
        C2.walk(d, '', found_f)
        Lf, sqf, _ = found_f[0][1]  # the float reading census_v1 used
        cap, info = cache.lookup(Lf, sqf)
        fmax = cap['f_max']
        target = cap['representative'][str(fmax)]
        core_idx = cap['core_after_relocation']
        core = [sq[i] for i in core_idx]
        rec = {'level': lv, 'source': 'teams/team-b/runs/' + rel, 'source_sha256_worktree': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
               'L': str(L), 'L_float': float(L), 'float_classification': {'cache': info['cache'], 'canonical_perm': info['perm'],
               'core_after_relocation': core_idx, 'relocatable_tilted': cap['relocatable_tilted'], 'f_min': cap['f_min'], 'f_max': fmax,
               'vectors': cap['vectors'], 'tilt_deg': cap['tilt_deg']},
               'target_vector': target, 'census_v1_literal_core': v1core,
               'census_v1_core_equals_v3_core': sorted(v1core) == sorted(core_idx),
               'exact_caps_all_corners_v3_core': caps_all_corners(core, L),
               'exact_caps_all_corners_census_v1_literal_core': caps_all_corners([sq[i] for i in v1core], L)}
        found = None
        tried = 0
        for occb in itertools.product([False, True], repeat=4):
            occ = dict(zip(G.CORNERS, occb))
            need = fmax - sum(occb)
            if need < 0:
                continue
            for mB in range(need + 1):
                for mR in range(need - mB + 1):
                    for mT in range(need - mB - mR + 1):
                        m = {'B': mB, 'R': mR, 'T': mT, 'L': need - mB - mR - mT}
                        if canon(m, occ) != target:
                            continue
                        tried += 1
                        corners = {cn: ('sq' if occ[cn] else None) for cn in G.CORNERS}
                        fr, finfo = G.place_frame_exact(core, L, m, corners)
                        if fr is not None:
                            found = (m, occ, fr, finfo)
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                break
        rec['raw_vectors_tried'] = tried
        if not found:
            rec['frame_placed'] = False
            rec['pass'] = False
            res['levels'].append(rec)
            print(lv, rel.split('/')[-1], 'no frame', flush=True)
            continue
        m, occ, fr, finfo = found
        rec['frame_placed'] = True
        rec['raw_counts'] = m
        rec['occupied_corners'] = ['%s%s' % cn for cn in G.CORNERS if occ[cn]]
        rec['owners'] = finfo.get('owners')
        sqs = [strip4(s) for s in core] + [strip4(s) for s in fr]
        w, g, wp = G.exact_check(L, sqs)
        rec.update({'n_squares': len(sqs), 'own_min_wall': float(w), 'own_min_pair': float(g), 'own_worst_pair': wp,
                    'own_feasible': (w >= 0 and g >= 0), 'own_cmp_U': XA.cmpU(L)})
        p = os.path.join(outdir, '%s_%s_core_greedy_frame_v3.json' % (lv, os.path.basename(rel).split('_')[0]))
        rec['file'] = os.path.relpath(p, HERE).replace(os.sep, '/')
        rec['sha256'] = write_cand(p, L, sqs, 'cons-frame exact_levels_v3: level %s realised exactly as capcache_v1 core + exact greedy frame %s' % (lv, target))
        rec['verifier_geometry'] = verifier(p, False)
        rec['verifier_require_improvement'] = verifier(p, True)
        rec['pass'] = bool(rec['own_feasible'] and rec['own_cmp_U'] == 'greater' and rec['verifier_geometry']['exit'] == 0
                           and rec['verifier_require_improvement']['exit'] == 1)
        res['levels'].append(rec)
        print(lv, rel.split('/')[-1], rec['pass'], target, m, rec['occupied_corners'], flush=True)
    res['all_exports_realised'] = all(r.get('pass') for r in res['levels'])
    res['cache_stats'] = cache.stats
    with open(os.path.join(outdir, 'exact_levels_v3.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print('all_exports_realised', res['all_exports_realised'])


if __name__ == '__main__':
    main()
