"""retro step 0: zero-CPU coverage table of the publicly documented n = 17 packings against Team B's construction
pools and logs, version coverage_n17_v1. No search is run; this is a text scan plus curated report citations.

For each public value (sources: SOURCES.md) the scan counts, per construction worker directory, the files whose text
contains the value to 8 decimals (regex below; digits after the 8th are free), and lists up to 3 example paths.
Curated columns (from each worker's REPORT.md, cited by path; not re-derived): formulation, and whether the arm that
reached the value used E1 geometry. The Hamalainen entry also carries the step-0 free-angle polish verdict
(step0/hamalainen_polish_result_v1.json).
Usage (from retro/): python step0/coverage_n17_v1.py -> coverage_n17.json
"""
import json, os, re, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.abspath(os.path.join(HERE, '..', '..'))
WORKERS = ['20260923-01/cons-free', '20260923-01/cons-sym', '20260923-01/cons-assembly', '20260923-01/cons-e1local',
           '20260923-01/cons-class', '20260923-01/cons-lpx', '20260923-02/cons-pt', '20260924-02/cons-infl',
           '20260924-04/cons-obst', '20260924-05/cons-frame']
VALUES = [
    ('Goebel 1979', '4 + 1/sqrt2', 4.707106781186548, r'4\.70710678'),
    ('Hamalainen 1980', '7/3 + 5 sqrt2/3', 4.690355937288492, r'4\.69035593'),
    ('Cantrell Sept 2023 (symmetric)', 'degree-16 root', 4.68012531131999, r'4\.68012531'),
    ('Burns (Sam Burns blog, 2026)', 'reported 4.677648294965133', 4.677648294965133, r'4\.677648(29|30)'),
    ('Bidwell 1998 / E1 = U', 'degree-18 root U', 4.675530093604551, r'4\.67553009'),
]
FORMULATION = {
    'cons-free': ('free-centre free-angle SAT penalty, continuation + MBH, SLP (the pinned free route)',
                  'B1-B3 E1-independent (REPORT: E1 opened only after B1/B2); B5/B6 tabu on own finds', '20260923-01/cons-free/REPORT.md'),
    'cons-sym': ('symmetric-subspace search, then symmetry release', 'uses_E1_geometry false in every batch', '20260923-01/cons-sym/REPORT.md'),
    'cons-assembly': ('cluster-assembly families', 'reaches E1 again independently from every family (REPORT line 138)', '20260923-01/cons-assembly/REPORT.md'),
    'cons-e1local': ('local search around E1', 'E1-dependent by design (LOCAL to E1 only)', '20260923-01/cons-e1local/REPORT.md'),
    'cons-class': ('designated-narrow class searches N(k)', 'not independent of E1 (seeds from E1V, S001, F1 and pools)', '20260923-01/cons-class/REPORT.md'),
    'cons-lpx': ('fixed-angle strata, exact LP per cell (angles fixed)', 'E1S strata E1-seeded; SA/FAM/V2a/S881 strata cold or seeded (REPORT table)', '20260923-01/cons-lpx/REPORT.md'),
    'cons-pt': ('parallel tempering on the penalty', 'seeds independent of E1 and all known structures', '20260923-02/cons-pt/REPORT.md'),
    'cons-infl': ('Gensane-Ryckelynck-type inflation comparator', 'random starts (REPORT)', '20260924-02/cons-infl/REPORT.md'),
    'cons-obst': ('obstacle-first placement + matched free comparator CMP1 (pinned route)', 'families a/b reuse E1 or earlier geometry; family c and CMP1 E1-independent', '20260924-04/cons-obst/REPORT.md'),
    'cons-frame': ('frame-elimination core census', 'mixed: E1/L2-vector strata use known geometry; E1-independent vectors found only known levels', '20260924-05/cons-frame/REPORT.md'),
}
EXT = ('.json', '.jsonl', '.txt', '.log', '.md', '.csv', '.tex')


def main():
    t0 = time.process_time()
    table = []
    pats = [(v, re.compile(v[3])) for v in VALUES]
    hits = {v[0]: {} for v in VALUES}
    nfiles = 0
    for w in WORKERS:
        base = os.path.join(RUNS, w)
        for root, _, files in os.walk(base):
            for fn in files:
                if not fn.endswith(EXT):
                    continue
                p = os.path.join(root, fn)
                try:
                    txt = open(p, encoding='utf-8', errors='replace').read()
                except OSError:
                    continue
                nfiles += 1
                for v, rx in pats:
                    if rx.search(txt):
                        h = hits[v[0]].setdefault(w, {'files': 0, 'examples': []})
                        h['files'] += 1
                        if len(h['examples']) < 3:
                            h['examples'].append(os.path.relpath(p, RUNS).replace(os.sep, '/'))
    ham = json.load(open(os.path.join(HERE, 'step0', 'hamalainen_polish_result_v1.json')))
    for name, form, val, rx in VALUES:
        rows = []
        for w in WORKERS:
            if w in hits[name]:
                key = w.split('/')[1]
                f, e1, rep = FORMULATION[key]
                rows.append({'worker': w, 'files_with_value': hits[name][w]['files'], 'examples': hits[name][w]['examples'],
                             'formulation': f, 'E1_dependence_as_reported': e1, 'report': rep})
        entry = {'packing': name, 'closed_form': form, 'value_float': val, 'regex': rx, 'n_workers_with_value': len(rows), 'workers': rows}
        table.append(entry)
    notes = {
        'Goebel 1979': 'Found from random starts by the pinned route: cons-free B1 275/316 starts end in the 4 + 1/sqrt2 basin; the dominant attractor.',
        'Hamalainen 1980': ('Appears only in cons-lpx fixed-angle strata (SA, E1S-COLD, E1S-MAP-REF, FAM, V2a-S881 exact records at 45 deg); not in any free pool. '
                            'The single cons-frame file is its census of the cons-lpx exact file E1S-MAP-REF_ref_4p69035594 (a re-read, not a find). '
                            'Free-angle polish of SA_ref_4p69035594 (step0/hamalainen_polish_result_v1.json): L %.12f -> %.12f (SLP, %d accepted steps), '
                            'descends_to_U = %s; E1 matcher %d/17 -> %d/17. The record is NOT a free local optimum (it descends), and it descends to the known '
                            'free local optimum 4.678926432 (cons-free F4 level), not to U. Per prereg this is recorded only: E1 is based on Hamalainen\'s packing, '
                            'so a non-descent to U is not a known-answer miss and triggers nothing.') % (ham['L_in_float'], ham['L_out'], ham['slp_iterations_accepted'],
                                                                                                   ham['descends_to_U'], ham['e1_matcher']['matched_squares_in'], ham['e1_matcher']['matched_squares_out']),
        'Cantrell Sept 2023 (symmetric)': 'Found by cons-free (B5 tabu at 4.69; F5), cons-sym (symmetry release; S006 exact 468012531132019/10^14), cons-pt (201 members).',
        'Burns (Sam Burns blog, 2026)': 'Found from random starts by the pinned route (cons-free B1 6 starts; F1/F2) and by most formulations; the second attractor below 4.70.',
        'Bidwell 1998 / E1 = U': 'Found from random starts by the pinned route: cons-free B1 24/316 starts at the U level (E1 structure, d(E1) = 0.034); CMP1 56 U-level in 822 starts (7.6 per 1e8 evaluations).',
    }
    for e in table:
        e['note'] = notes[e['packing']]
    res = {'step': '0 (zero-CPU coverage table of public n = 17 packings)', 'tool': 'step0/coverage_n17_v1.py',
           'label': 'verification/infrastructure, zero exclusion content', 'files_scanned': nfiles, 'workers_scanned': WORKERS,
           'table': table, 'hamalainen_free_polish': {k: ham[k] for k in ('input', 'input_sha256', 'L_in_float', 'L_out', 'L_out_minus_U_float', 'descends_to_U',
                                                                          'descended_at_all', 'slp_iterations_accepted', 'n_tilted_over_5deg_out', 'e1_matcher')},
           'scan_cpu_seconds': time.process_time() - t0,
           'caveat': 'Counts are text occurrences of the value in files (logs, pools, exact records, reports); they are not hit rates. E1-dependence is as each worker reported it.'}
    with open(os.path.join(HERE, 'coverage_n17.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    for e in table:
        print(e['packing'], '|', ', '.join(f"{r['worker'].split('/')[1]}:{r['files_with_value']}" for r in e['workers']))


if __name__ == '__main__':
    main()
