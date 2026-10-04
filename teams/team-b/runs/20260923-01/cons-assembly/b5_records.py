"""Campaign records for batch B5 (written after the usage-limit interruption; the run data are unchanged).

usage: python b5_records.py
Calls make_campaign.py for the three B5 processes, then records the facts that make_campaign cannot
know: the DECLARED tilt cap of the cap30 runs, the worker stop of cap30-blocks s502, and a separate
record for the pool-refinement run refine-distinct-s504 (assembly.js --refine) with its SLP polish.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'
NEXT = ('B6: DIRECT sub-U fixed-side overlap-energy search at Lt = 4.674 < U (log-Metropolis Te=0.3, 300 moves), '
        'seeded by gridholes and diagband (first energy-mode use of both families) and by the uniform control; '
        'any success is a FREEZE event; failures record the lowest overlap energies reached at Lt')
CAP = ('DECLARED search restriction (B5 only): |fold(theta_i)| <= 30 deg for every square, enforced by an extra '
       'quadratic penalty in assembly.js (--tiltCapDeg 30). It is a search choice, not a geometric claim: it '
       'excludes by construction E1-type tilts (about 37-40 deg) and 45-deg diamonds. Results are validated as '
       'unrestricted actual packings; a failure excludes nothing.')


def run(args):
    p = subprocess.run([sys.executable, str(HERE / 'make_campaign.py')] + args, capture_output=True, text=True, cwd=HERE)
    print(p.stdout.strip(), p.stderr.strip())


def patch(cid, fn):
    cp = HERE / 'campaigns' / f'{cid}.json'
    c = json.loads(cp.read_text(encoding='utf-8'))
    fn(c)
    cp.write_text(json.dumps(c, indent=1) + '\n', encoding='utf-8', newline='\n')


def main():
    run(['runs/B5/cap30-uniform-s501', 'TB-CA-B5-cap30-uniform-s501',
         'B-CONS compress-mode basin hopping (continuation in L, adjacency-changing moves) under a DECLARED 30-deg tilt cap; uniform-random seeds (control family)', NEXT])
    run(['runs/B5/cap30-blocks-s502', 'TB-CA-B5-cap30-blocks-s502',
         'B-CONS compress-mode basin hopping under a DECLARED 30-deg tilt cap; seeds = rigid rotated blocks family', NEXT, 'shape'])
    run(['runs/B5/energy-twoclusters-s503', 'TB-CA-B5-energy-twoclusters-s503',
         'B-CONS fixed-side overlap-energy basin hopping at Lt=4.69 (linear Metropolis Te=1e-4, 400 moves, patience 200) seeded by two tilted clusters + wall rows; '
         'on success compress + SLP, then SLP-started ladder stages at L-0.0003 (x4)', NEXT])

    def cap(c):
        nrows = sum(1 for l in (HERE / c['candidate_paths'][0].replace(REL, '')).parent.joinpath('results.jsonl').read_text(encoding='utf-8').splitlines() if l.strip())
        c['imposed_restrictions'] = [CAP]
        c['restriction_note'] = ('The family only generates the starting layout; all 51 variables move freely except for the declared tilt-cap penalty. '
                                 'No contact graph, angle list, symmetry or pending exclusion (CM9, RP4, FRAME) is imposed.')
        h = c['L_best_histogram_rounded_1e-4']
        c['attractor_note'] = (f"{h.get('4.7321', 0)} of {nrows} starts (results.jsonl) end within 1e-4 of 3+sqrt(3) = 4.7320508075688772; "
                               'all 12 retained (top) configurations agree with 3+sqrt(3) to ~1e-10 and have 1-3 squares exactly at the cap '
                               '|tilt| = 30 deg (pi/6), i.e. the cap is binding; the other starts end higher (4.7475, 4.755, ..., 5.0); '
                               'no start reached a side below 4.7071. The tilt-capped search produced nothing near U in this budget. It excludes nothing.')
    patch('TB-CA-B5-cap30-uniform-s501', cap)

    def stopped(c):
        cap(c)
        stop = (HERE / 'runs/B5/cap30-blocks-s502.STOPPED.txt').read_text(encoding='utf-8').strip()
        c['status'] = 'STOPPED_BY_WORKER'
        c['termination_reason'] = 'worker stop: ' + stop
        c['actual_budget']['wall_s_note'] = 'summary.json was last written at 65 starts (108.8 s); results.jsonl holds 67 starts; process killed at 12:10:26 UTC'
    patch('TB-CA-B5-cap30-blocks-s502', stopped)

    # refine run record
    rd = HERE / 'runs/B5/refine-distinct-s504'
    rr = json.loads((rd / 'refine_results.json').read_text(encoding='utf-8'))
    src = json.loads((HERE / 'runs/B5/refine_input.json').read_text(encoding='utf-8'))
    slp = json.loads((HERE / 'pool/refine_B5_slp.json').read_text(encoding='utf-8'))
    snap = HERE / 'runs/B5/runner_snapshot.js'
    rows = []
    for c0, r in zip(src['candidates'], rr['results']):
        s = next(x for x in slp['records'] if x['id'] == r['id'])
        v = catools.validate(s['config'])
        rows.append({'id': r['id'], 'source': c0['source'], 'L_input': c0['L'], 'L_refine_penalty': r['L_best'], 'moves': r['moves'],
                     'L_after_slp': s['L_slp'], 'min_wall_residual_float': v['min_wall_residual_float'],
                     'min_pair_residual_float': v['min_pair_residual_float']})
    best = min(slp['records'], key=lambda x: x['L_slp'])
    vb = catools.validate(best['config'])
    rec = {
        'schema_version': 1, 'status': 'COMPLETED', 'campaign_id': 'TB-CA-B5-refine-distinct-s504',
        'family': ('B-CONS pool refinement: long compress-mode basin hopping (assembly.js --refine, up to 6000 moves, patience 2000, T0 0.003, '
                   'adjacency-changing moves) started from the 7 distinct non-U local optima found in B1-B4 (4 of them regenerated by bit-identical replay of '
                   'B3 energy-wallcluster s303 starts), each result then SLP-polished (slp.js)'),
        'producer_commit': 'base checkout 4ea6138 (codex/team-b); runner not yet committed at run time -> identified by snapshot path + SHA-256',
        'runner_path': REL + 'assembly.js', 'runner_snapshot': REL + 'runs/B5/runner_snapshot.js',
        'runner_snapshot_sha256': hashlib.sha256(snap.read_bytes()).hexdigest(),
        'seed': {'base_seed': rr['seed'], 'start_seed_rule': 'mixSeed(504, c) for input candidate c'},
        'start_family': 'pool of own discoveries (runs/B5/refine_input.json); selection used only polished side values and the post-hoc E1 distance labels '
                        '(the E1-value cluster CA-00 and the near-E1 CA-01 were excluded); no E1 coordinates enter the input',
        'mode': 'refine', 'uses_E1_geometry': False,
        'free_variables': ['all 17 centre coordinates', 'all 17 signed orientations', 'container side'],
        'imposed_restrictions': [],
        'actual_budget': {'wall_s': rr['wall_s'], 'options': rr['options'], 'inputs': len(src['candidates']), 'processes': 1,
                          'moves_per_input': [r['moves'] for r in rr['results']]},
        'termination_reason': 'all 7 inputs processed; each input stopped at patience 2000 (no improvement) or at maxMoves 6000, see moves_per_input; total wall 577 s < 600 s limit',
        'candidate_paths': [REL + 'runs/B5/refine-distinct-s504/refine_results.json', REL + 'pool/refine_B5_slp.json'],
        'per_input': rows,
        'best_numerical_side': best['L_slp'],
        'minimum_wall_residual': vb['min_wall_residual_float'], 'minimum_pair_residual': vb['min_pair_residual_float'],
        'residual_convention': 'as in the other TB-CA records (nonnegative = feasible; catools.validate, vertex-based float; discovery only)',
        'finding': ('4 of 7 distinct non-U optima (CA-03, CA-04, R-s303-268, R-s303-1220) were carried by adjacency-changing moves into the U basin '
                    '(SLP value 4.67553009360456); CA-02 and R-s303-1168 stay at 4.6776482949651 (the second-best basin); R-s303-689 ended at '
                    '4.6755302729 after SLP, 1.8e-7 above U: final-pool CA-01, the U/E1 core (trimmed distance 1.6e-5 to CA-00 with 4 squares unmatched) with the near-axis square jammed at 2.69 deg; a repeated SLP pass does not lower it (float SLP fixed point, not investigated further). No value below U.'),
        'exact_check': {'status': 'set by finalize_records.py (exact/final/FP-CA-*.exact.json)', 'input_commit': None, 'output_path': None},
        'independent_audit': {'status': 'not_run', 'commit': None}, 'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none', 'outcome': 'no_improvement_found', 'next_experiment': NEXT,
    }
    (HERE / 'campaigns/TB-CA-B5-refine-distinct-s504.json').write_text(json.dumps(rec, indent=1) + '\n', encoding='utf-8', newline='\n')
    for r in rows:
        print(r['id'], r['L_input'], r['L_refine_penalty'], r['L_after_slp'])


if __name__ == '__main__':
    main()
