"""retro D4 repair, version rates_recompute_v2: timing units and the secondary CPU weight, recomputed from raw records.

Zero-search recomputation (reads JSON lines only; no runner call, no new search, no new calibration).
usage (from retro/): python rates_recompute_v2.py   -> writes rates_recompute_v2.json (deterministic; no timing of its own)

Raw inputs (all frozen at commit 2c9ec41a, or earlier for cons-obst; sha256 of each input is written to the output):
  runs/n28/{uniform,grid,insert}/starts.jsonl            fields: evals, ms (wall clock, Date.now), cpu_ms (process.cpuUsage)
  runs/n29/{uniform,grid,insert}/starts.jsonl            same fields
  smoke/n28/{uniform,grid,insert}/starts.jsonl           same fields (smoke; not counted in any rate)
  controls/control_a_runs/*/starts.jsonl                 same fields, n = 17 replays through retro_search_v1.js
  ../../20260924-04/cons-obst/campaigns/CMP1/{uniform,grid,insert}/starts.jsonl
                                                         fields: evals, ms (wall clock, Date.now) -- NO cpu field
  exact/n28/INDEX.json                                   distinct HIT starts (exact decisions)
Definitions:
  summed wall-hour  = sum over starts of the per-start field 'ms' / 3.6e6 (per-start wall clock inside the node process,
                      excluding node start-up; measured while 3 processes ran in parallel in both campaigns)
  CPU-hour          = sum over starts of 'cpu_ms' / 3.6e6 (user + system CPU of the node process)
  n = 17 U-level hit = record with L_slp within 1e-9 of float(U) (as in retro-check recount_v1.py and cons-obst stats_v1.json)
"""
import glob
import hashlib
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CMP1 = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-04', 'cons-obst', 'campaigns', 'CMP1'))
U_FLOAT = 4.67553009360455
FAMS = ('uniform', 'grid', 'insert')


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def rel(p):
    return os.path.relpath(p, HERE).replace(os.sep, '/')


def load(paths):
    rows = []
    for p in paths:
        with open(p, encoding='utf-8') as f:
            rows += [json.loads(line) for line in f if line.strip()]
    return rows


def sums(rows):
    out = {'records': len(rows), 'evals': sum(r['evals'] for r in rows), 'wall_ms': sum(r['ms'] for r in rows)}
    if all('cpu_ms' in r for r in rows):
        out['cpu_ms'] = sum(r['cpu_ms'] for r in rows)
    else:
        out['cpu_ms'] = None
        out['cpu_ms_note'] = 'no cpu_ms field in these raw records'
    return out


def main():
    inputs = {}

    def paths_for(base, pattern_list):
        ps = []
        for pat in pattern_list:
            ps += sorted(glob.glob(os.path.join(base, pat)))
        for p in ps:
            inputs[rel(p)] = sha(p)
        return ps

    p28 = paths_for(HERE, [os.path.join('runs', 'n28', f, 'starts.jsonl') for f in FAMS])
    p29 = paths_for(HERE, [os.path.join('runs', 'n29', f, 'starts.jsonl') for f in FAMS])
    psm = paths_for(HERE, [os.path.join('smoke', 'n28', f, 'starts.jsonl') for f in FAMS])
    pca = paths_for(HERE, [os.path.join('controls', 'control_a_runs', '*', 'starts.jsonl')])
    p17 = paths_for(CMP1, [os.path.join(f, 'starts.jsonl') for f in FAMS])
    idx = os.path.join(HERE, 'exact', 'n28', 'INDEX.json')
    inputs[rel(idx)] = sha(idx)

    r28, r29, rsm, rca, r17 = load(p28), load(p29), load(psm), load(pca), load(p17)
    s28, s29, ssm, sca, s17 = sums(r28), sums(r29), sums(rsm), sums(rca), sums(r17)

    # counts
    hits17 = sum(1 for r in r17 if r.get('L_slp') is not None and abs(r['L_slp'] - U_FLOAT) <= 1e-9)
    with open(idx, encoding='utf-8') as f:
        ex = json.load(f)
    hit_starts = set()
    for d in ex['decided']:
        if d['HIT']:
            with open(os.path.join(HERE, d['file']), encoding='utf-8') as g:
                src = json.load(g)
            hit_starts.add((src['family'], src['start']))
    k28 = len(hit_starts)
    side = lambda r: r['L_slp'] if r.get('L_slp') is not None else r['L_repaired']
    goebel28 = sum(1 for r in r28 if abs(side(r) - (3 + 2 * math.sqrt(2))) <= 1e-9)

    def per_hour(k, ms):
        return k / (ms / 3.6e6)

    wall = {
        'n17_CMP1_U_level_per_summed_wall_hour': per_hour(hits17, s17['wall_ms']),
        'n28_HIT_per_summed_wall_hour': per_hour(k28, s28['wall_ms']),
        'n28_goebel_level_per_summed_wall_hour': per_hour(goebel28, s28['wall_ms']),
    }
    wall['ratio_n28_HIT_to_n17_U_level'] = wall['n28_HIT_per_summed_wall_hour'] / wall['n17_CMP1_U_level_per_summed_wall_hour']
    cpu = {
        'n28_HIT_per_cpu_hour': per_hour(k28, s28['cpu_ms']),
        'n17_CMP1_U_level_per_cpu_hour': None,
        'n17_note': 'not computable from raw records: CMP1 starts.jsonl has only the wall-clock ms field',
    }
    rho = {'n17_control_a_cpu_over_wall': sca['cpu_ms'] / sca['wall_ms'],
           'n28_campaign_cpu_over_wall': s28['cpu_ms'] / s28['wall_ms'],
           'n29_campaign_cpu_over_wall': s29['cpu_ms'] / s29['wall_ms'],
           'n28_smoke_cpu_over_wall': ssm['cpu_ms'] / ssm['wall_ms']}
    est17 = hits17 / (s17['wall_ms'] * rho['n17_control_a_cpu_over_wall'] / 3.6e6)
    cpu_est = {'n17_CMP1_U_level_per_estimated_cpu_hour': est17,
               'method': 'ESTIMATE, not a raw-record value: CMP1 summed wall ms times the n = 17 cpu/wall ratio of control a (23 replays, same kernel)',
               'ratio_n28_HIT_per_cpu_hour_to_n17_estimate': cpu['n28_HIT_per_cpu_hour'] / est17}

    # secondary CPU-per-evaluation weight (prereg: 'smoke vs control a, 2.28')
    cpe = {'n28_smoke_cpu_ms_per_eval': ssm['cpu_ms'] / ssm['evals'], 'n17_control_a_cpu_ms_per_eval': sca['cpu_ms'] / sca['evals'],
           'n28_campaign_cpu_ms_per_eval': s28['cpu_ms'] / s28['evals']}
    w_smoke = cpe['n28_smoke_cpu_ms_per_eval'] / cpe['n17_control_a_cpu_ms_per_eval']
    w_camp = cpe['n28_campaign_cpu_ms_per_eval'] / cpe['n17_control_a_cpu_ms_per_eval']
    R17 = hits17 / s17['evals'] * 1e8
    w_pair = (28 * 27 / 2) / 136

    def norm(w):
        return (k28 / (s28['evals'] * w) * 1e8) / R17

    weights = {'w_pair_378_over_136': w_pair, 'normalised_primary_pair_weight': norm(w_pair),
               'w_cpu_smoke_vs_control_a_unrounded': w_smoke, 'w_cpu_prereg_rounded': 2.28,
               'normalised_with_w_2.28': norm(2.28), 'normalised_with_w_smoke_unrounded': norm(w_smoke),
               'w_cpu_campaign_vs_control_a': w_camp, 'normalised_with_w_campaign': norm(w_camp),
               'n17_U_level_rate_per_1e8_evals': R17}

    res = {'tool': 'rates_recompute_v2.py', 'repair': 'D4 of ../retro-check/CHECK.md',
           'label': 'verification/infrastructure, zero exclusion content; recomputation from frozen raw records only',
           'inputs_sha256': dict(sorted(inputs.items())),
           'counts': {'n17_CMP1_starts': s17['records'], 'n17_CMP1_U_level_hits': hits17, 'n28_starts': s28['records'],
                      'n28_HIT_distinct_starts': k28, 'n28_goebel_level_starts_float_1e-9': goebel28, 'n29_starts': s29['records']},
           'sums': {'n17_CMP1': s17, 'n28_campaign': s28, 'n29_campaign': s29, 'n28_smoke': ssm, 'n17_control_a': sca},
           'rates_summed_wall_clock_hour': wall, 'rates_cpu_hour': cpu, 'rates_cpu_hour_n17_estimate': cpu_est,
           'cpu_over_wall_ratios': rho, 'cpu_per_evaluation': cpe, 'weights_and_normalised_rates': weights}
    with open(os.path.join(HERE, 'rates_recompute_v2.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print(json.dumps({'counts': res['counts'], 'wall': wall, 'cpu': cpu, 'cpu_est': cpu_est, 'rho': rho, 'weights': weights}, indent=1))


if __name__ == '__main__':
    main()
