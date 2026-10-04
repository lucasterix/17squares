"""cons-frame replay regression for the retention-repaired runners, version replay_regress_v1 (own code; stdlib;
never run with -O).  Runs single starts of completed batches with fe_search_v4.js (--compat v1/v2/v3) and
comparator/cons_free_search_ret_v1.js, one process at a time, and compares every field of the recorded start record
(except timing 'ms'/'slp_ms', the runner 'version' string and the v1-v3 retention fields 'retained_repaired'/'retained_slp')
with the replay.  Pass = identical search trajectory and outputs (same evaluation counts, sides, residuals, dilation
factors and exported configurations), plus: the replay's retained record (if any) holds the raw numeric original equal to
the logged config_numeric_raw, and the pre-dilation side equals the recorded L_numeric.
The chosen starts: pilot 0 (v1; ran without retention), pilot 1 start 0 (v2; ran without retention although its numeric
side 4.6755302364 is within U + 1e-6), CAL1 S_E1 start 104 (U hit), CENSUS1 K4 start 75 (L3 hit), CENSUS1 K6 start 99
(v3), and the two CMP1 comparator replays (uniform 0, grid 1).
usage: python tools/replay_regress_v1.py OUTDIR
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IGNORE = {'ms', 'slp_ms', 'version', 'retained_repaired', 'retained_slp'}
NEW_OK = {'compat', 'retained', 'config_numeric_raw', 'core_band_deg', 'core_band_max_deg'}
CASES = [
    ('pilot0_e1_feu_s0', 'smoke/pilot0_e1_feu/starts.jsonl', 0,
     ['node', 'fe_search_v4.js', '--compat', 'v1', '--stratum', '2,1,1,2/1111', '--family', 'feu', '--seed', '990', '--first', '0', '--starts', '1', '--tag', 'RPL_P0']),
    ('pilot1_e1_feu_s0', 'smoke/pilot1_e1_feu/starts.jsonl', 0,
     ['node', 'fe_search_v4.js', '--compat', 'v2', '--stratum', '2,1,1,2/1111', '--family', 'feu', '--seed', '993', '--first', '0', '--starts', '1', '--tag', 'RPL_P1']),
    ('cal1_SE1_104', 'calibration/S_E1_p2/starts.jsonl', 104,
     ['node', 'fe_search_v4.js', '--compat', 'v2', '--stratum', '2,1,1,2/1111', '--family', 'feu', '--seed', '5101', '--first', '104', '--starts', '1', '--tag', 'RPL_CAL1']),
    ('cen1_K4_75', 'census1/K4/starts.jsonl', 75,
     ['node', 'fe_search_v4.js', '--compat', 'v2', '--stratum', '4,1,1,1/0011', '--family', 'feu', '--seed', '6104', '--first', '75', '--starts', '1', '--coreBand', '20', '--tag', 'RPL_K4']),
    ('cen1_K6_99', 'census1/K6/starts.jsonl', 99,
     ['node', 'fe_search_v4.js', '--compat', 'v3', '--stratum', '2,1,1,2/1111', '--family', 'feu', '--seed', '6106', '--first', '99', '--starts', '1', '--coreBand', '10', '--coreBandMax', '34', '--tag', 'RPL_K6']),
    ('cmp_uniform0', 'calibration/cmp_replay/uniform0/starts.jsonl', 0,
     ['node', 'comparator/cons_free_search_ret_v1.js', '--seed', '4601', '--family', 'uniform', '--first', '0', '--starts', '1', '--L0', '4.90', '--mode', 'cont', '--moveset', 'v1', '--slpBelow', '4.70', '--tag', 'RPL_CMP']),
    ('cmp_grid1', 'calibration/cmp_replay/grid1/starts.jsonl', 1,
     ['node', 'comparator/cons_free_search_ret_v1.js', '--seed', '4602', '--family', 'grid', '--first', '1', '--starts', '1', '--L0', '4.90', '--mode', 'cont', '--moveset', 'v1', '--slpBelow', '4.70', '--tag', 'RPL_CMP']),
]


def rec_of(path, start):
    for line in open(os.path.join(HERE, path), encoding='utf-8'):
        r = json.loads(line)
        if r.get('start') == start:
            return r
    raise KeyError((path, start))


def main():
    outdir = sys.argv[1]
    os.makedirs(os.path.join(HERE, outdir), exist_ok=True)
    res = {'tool': 'tools/replay_regress_v1.py', 'cases': []}
    all_ok = True
    for name, path, start, cmd in CASES:
        od = os.path.join(outdir, name)
        full = cmd + ['--out', od, '--quiet']
        t0 = time.time()
        pr = subprocess.run(full, cwd=HERE, capture_output=True, text=True)
        old = rec_of(path, start)
        new = rec_of(os.path.join(od, 'starts.jsonl'), start)
        diff = sorted(k for k in set(old) | set(new) if k not in IGNORE and k not in NEW_OK and old.get(k) != new.get(k))
        new_keys = sorted(set(new) - set(old))
        unexpected_new = [k for k in new_keys if k not in NEW_OK]
        row = {'case': name, 'recorded': path, 'start': start, 'command': ' '.join(full), 'exit': pr.returncode, 'secs': round(time.time() - t0, 1),
               'identical_except_timing_version_and_retention_fields': not diff and not unexpected_new, 'differing_fields': diff,
               'new_fields': new_keys, 'L_numeric': [old.get('L_numeric'), new.get('L_numeric')], 'L_repaired': [old.get('L_repaired'), new.get('L_repaired')],
               'L_slp': [old.get('L_slp'), new.get('L_slp')], 'evals': [old.get('evals'), new.get('evals')],
               'v1_v3_retention_in_recorded_run': {k: old.get(k) for k in ('retained_repaired', 'retained_slp') if k in old} or None,
               'v4_retained': new.get('retained')}
        ok = pr.returncode == 0 and row['identical_except_timing_version_and_retention_fields']
        if new.get('retained'):
            rp = os.path.join(HERE, od, 'retained', new['retained']['file'])
            rr = json.load(open(rp, encoding='utf-8'))
            st = {s['stage']: s for s in rr['lineage']}
            row['retained_numeric_equals_logged_raw'] = st['numeric']['config'] == new.get('config_numeric_raw')
            row['retained_numeric_L_equals_recorded_L_numeric'] = st['numeric']['L_float'] == old.get('L_numeric')
            row['retained_repaired_export_equals_recorded_config'] = st['repaired'].get('export_config') == old.get('config')
            row['retained_file'] = os.path.relpath(rp, HERE).replace(os.sep, '/')
            ok = ok and row['retained_numeric_equals_logged_raw'] and row['retained_numeric_L_equals_recorded_L_numeric'] and row['retained_repaired_export_equals_recorded_config']
        row['ok'] = ok
        all_ok = all_ok and ok
        res['cases'].append(row)
        print(name, 'ok', ok, 'diff', diff, 'retained', (new.get('retained') or {}).get('cls'), row['secs'], 's', flush=True)
    # mandatory retention: both runners refuse to run without --out/--retainBase
    ref = {}
    for rn in ('fe_search_v4.js', 'comparator/cons_free_search_ret_v1.js'):
        pr = subprocess.run(['node', rn, '--starts', '1'], cwd=HERE, capture_output=True, text=True)
        ref[rn] = {'exit': pr.returncode, 'stderr': pr.stderr.strip()[:160]}
    res['refuses_without_retention_base'] = ref
    res['all_ok'] = all_ok and all(v['exit'] == 2 for v in ref.values())
    with open(os.path.join(HERE, outdir, 'replay_regress_v1.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    print('all_ok', res['all_ok'])


if __name__ == '__main__':
    main()
