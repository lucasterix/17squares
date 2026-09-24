"""cons-frame step-1 exact frame+core realisations of the catalogue levels L3, L4, L5, version exact_levels_v2
(v2 = v1 + per-level list of exports tried in order, with per-wall exact greedy capacities recorded for every failure;
v1 failed on L3 with V2a-S971, whose exact T-wall capacity is 1 where the float census (tolerance 1e-8) found 2)
(own code; stdlib; never run with -O). U and L2 are covered by controls C1/C2 and C3 (tools/controls_v1.py).

For each level: the committed rational export named below; core = the census's core after loose-square relocation
(census/census_v1.json capacity.core_after_relocation, float classification); f = census f_max; the target is the census
representative D4-canonical vector at f_max. All raw (occupied corners, non-corner counts) whose canonical form equals the
target are tried with the EXACT greedy of Lemma FE (Fractions); the first success is written as a full 17-square
candidate and checked by the own exact check, the own Sturm comparison with U and the master verifier
(geometry exit 0, --require-improvement exit 1 expected).  This realises each level exactly as frame + core; it proves
nothing about other packings.
usage: python tools/exact_levels_v1.py OUTDIR
"""
import sys, os, json, itertools, subprocess, hashlib
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, 'lib'))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import frame_geom_v1 as G  # noqa: E402
import exact_admit_v1 as XA  # noqa: E402
from controls_v1 import verifier, write_cand, strip4  # noqa: E402

LEVELS = [('L3', '20260923-01/cons-lpx/exact/V2a-S971_ref_4p67857483.exact.json'), ('L3', '20260923-01/cons-lpx/exact/S971P_ref_4p67857483.exact.json'),
          ('L4', '20260923-01/cons-sym/exact/S005_rational.json'),
          ('L5', '20260923-01/cons-sym/exact/S006_rational.json')]
from controls_v1 import wall_report  # noqa: E402
START = {'B': ('L', 'B'), 'R': ('B', 'R'), 'T': ('R', 'T'), 'L': ('T', 'L')}
END = {'B': ('B', 'R'), 'R': ('R', 'T'), 'T': ('T', 'L'), 'L': ('L', 'B')}


def canon(m, occ):
    cnt = {w: m[w] + occ[START[w]] + occ[END[w]] for w in G.WALLS}
    cs = {w: occ[START[w]] for w in G.WALLS}
    return G.canonical_vector(cnt, cs)


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    census = json.load(open(os.path.join(HERE, 'census', 'census_v1.json')))
    res = {'tool': 'tools/exact_levels_v1.py', 'tool_sha256': hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest(), 'levels': []}
    for lv, rel in LEVELS:
        row = [r for r in census['rows'] if r['file'] == 'teams/team-b/runs/' + rel or r['file'] == rel][0]
        cap = row['capacity']
        fmax = cap['f_max']
        target = cap['representative'][str(fmax)]
        path = os.path.join(REPO, 'teams', 'team-b', 'runs', rel)
        d = json.load(open(path))
        L = F(d['L'])
        sq = [(F(s['x']), F(s['y']), F(s['cos']), F(s['sin'])) for s in d['squares']]
        core = [sq[i] for i in cap['core_after_relocation']]
        rec = {'level': lv, 'source': 'teams/team-b/runs/' + rel, 'source_sha256_worktree': hashlib.sha256(open(path, 'rb').read()).hexdigest(),
               'L': str(L), 'L_float': float(L), 'core_indices': cap['core_after_relocation'], 'core_tilt_deg': cap['tilt_deg'], 'f': fmax, 'target_vector': target}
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
                        fr, info = G.place_frame_exact(core, L, m, corners)
                        if fr is not None:
                            found = (m, occ, fr, info)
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
            caps = {}
            for mm in ({'B': 2, 'R': 2, 'T': 1, 'L': 1}, {'B': 1, 'R': 2, 'T': 2, 'L': 1}):
                wr, cc = wall_report(core, L, mm, None)
                caps[str(mm)] = {w: [wr[w]['greedy_max_count'], wr[w]['required']] for w in G.WALLS}
            rec['exact_wall_capacity_all_corners_occupied'] = caps
            res['levels'].append(rec)
            print(lv, 'no frame', flush=True)
            continue
        m, occ, fr, info = found
        rec['raw_counts'] = m
        rec['occupied_corners'] = ['%s%s' % cn for cn in G.CORNERS if occ[cn]]
        rec['owners'] = info.get('owners')
        sqs = [strip4(s) for s in core] + [strip4(s) for s in fr]
        w, g, wp = G.exact_check(L, sqs)
        rec.update({'n_squares': len(sqs), 'own_min_wall': float(w), 'own_min_pair': float(g), 'own_worst_pair': wp,
                    'own_feasible': (w >= 0 and g >= 0), 'own_cmp_U': XA.cmpU(L)})
        p = os.path.join(outdir, '%s_%s_core_greedy_frame.json' % (lv, os.path.basename(rel).split('_')[0]))
        rec['file'] = os.path.relpath(p, HERE).replace(os.sep, '/')
        rec['sha256'] = write_cand(p, L, sqs, 'cons-frame step 1: level %s realised exactly as census core + exact greedy frame %s' % (lv, target))
        rec['verifier_geometry'] = verifier(p, False)
        rec['verifier_require_improvement'] = verifier(p, True)
        rec['pass'] = bool(rec['own_feasible'] and rec['verifier_geometry']['exit'] == 0 and rec['verifier_require_improvement']['exit'] == 1)
        res['levels'].append(rec)
        print(lv, rec['pass'], target, m, rec['occupied_corners'], flush=True)
    res['all_levels_realised'] = all(any(r.get('pass') for r in res['levels'] if r['level'] == lv) for lv in ('L3', 'L4', 'L5'))
    res['all_pass'] = res['all_levels_realised']
    with open(os.path.join(outdir, 'exact_levels_v2.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print('all_pass', res['all_pass'])


if __name__ == '__main__':
    main()
