"""cons-class: bit-identity check of runner v2 against v1 batch records, and v2 replays of every
retroactively retained near-U start (so that stage configurations v1 did not log -- mbh, bisection --
are retained by the v2 retention path in NEAR_U/ under batch names V2REPLAY_*).

Usage (from the cons-class directory):  python tools/v2_replay_check.py
Runs at most 3 node processes at a time. Writes logs/v2_replay_check.json. Discovery floats only.
Compared fields (exact equality of the JSON values): ok, L_mbh, L_repaired, res_repaired, L_slp, res_slp,
config, config_slp, stats.minimizations, class_info(_slp).
"""
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RUNNER = 'runner/class_search_v2.js'
FIELDS = ('ok', 'L_mbh', 'L_repaired', 'res_repaired', 'L_slp', 'res_slp', 'config', 'config_slp', 'class_info', 'class_info_slp')

JOBS = [
    ('C04_n11W_s83_k5', 'campaigns/C04-calib-replay/n11W_fp_uniform_s83_start5/starts.jsonl',
     '--n 11 --tau W --family freeprefix:uniform --Lswitch 4.80 --seed 83 --first 5 --starts 1'),
    ('C04_n10W_s3001_k28', 'campaigns/C04-calib-replay/n10W_fp_uniform_s3001_start28/starts.jsonl',
     '--n 10 --tau W --family freeprefix:uniform --Lswitch 4.80 --seed 3001 --first 28 --starts 1'),
    ('D02_S001j1_s4201_k0', 'campaigns/D02-S001-F1-demotion/S001_j1/starts.jsonl',
     '--family seed --tau W --mode local --moveset local --noswap --delta0 0.01 --maxMin 600 --seedcfg seeds/S001_float.json --seed 4201 --perSet 4 --demoteSets 0;1;3;4;11;12 --first 0 --starts 1'),
    ('M02_E1Vdemrand_s5203_k0', 'campaigns/M02-n12/W_E1V_demrand/starts.jsonl',
     '--n 12 --tau W --family seed --seedcfg seeds/E1V_float.json --demoteRandom --mode local --moveset v1 --seed 5203 --first 0 --starts 1'),
    ('M02_Mfp_s5202_k0', 'campaigns/M02-n12/M_fp_uniform_Lsmix/starts.jsonl',
     '--n 12 --tau M --family freeprefix:uniform --Lswitch 4.70,4.74,4.80,4.85 --seed 5202 --first 0 --starts 1'),
    ('M01_mix_s5103_k0-4', 'campaigns/M01-n12W/mix_controls/starts.jsonl',
     '--n 12 --tau W --family mix:uniform,ringfree,framecore,rowsband,gapcross --seed 5103 --first 0 --starts 5'),
]
for d, seed, fam, ks in (('n0_a', 91, 'uniform', (6, 18, 20, 42)), ('n0_b', 92, 'uniform', (25, 29, 33)),
                         ('n0_c', 93, 'insert', (13, 26, 29, 30, 32, 35, 47))):
    for k in ks:
        JOBS.append(('diag_%s_k%d' % (d, k), 'diag/%s/starts.jsonl' % d,
                     '--n 0 --tau W --family %s --seed %d --first %d --starts 1' % (fam, seed, k)))


def run(job):
    name, orig, args = job
    out = 'replay_v2/' + name
    cmd = ['node', RUNNER, 'search'] + args.split(' ') + ['--out', out, '--batch', 'V2REPLAY_' + name, '--retainRoot', '.',
                                                          '--commit', 'uncommitted worktree (v2 replay check)', '--quiet']
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    new = [json.loads(line) for line in open(HERE / out / 'starts.jsonl', encoding='utf-8')]
    old = {r['start']: r for r in (json.loads(line) for line in open(HERE / orig, encoding='utf-8'))}
    res = []
    for r in new:
        o = old[r['start']]
        diff = [f for f in FIELDS if (f in o or f in r) and o.get(f) != r.get(f)]
        if o['stats'].get('minimizations') != r['stats'].get('minimizations'):
            diff.append('stats.minimizations')
        res.append({'start': r['start'], 'identical': not diff, 'differing_fields': diff, 'L_best_v1': o.get('L_best'), 'L_best_v2': r.get('L_best'),
                    'v2_L_bisect': r.get('L_bisect'), 'v2_retained': r.get('retained')})
    return {'job': name, 'original': orig, 'args': args, 'exit': p.returncode, 'starts': res}


def main():
    sha = hashlib.sha256((HERE / RUNNER).read_bytes()).hexdigest()
    with ThreadPoolExecutor(max_workers=3) as ex:
        results = list(ex.map(run, JOBS))
    allid = all(s['identical'] for r in results for s in r['starts'])
    rep = {'tool': 'tools/v2_replay_check.py', 'runner': RUNNER, 'runner_sha256': sha, 'all_identical': allid,
           'compared_fields': list(FIELDS) + ['stats.minimizations'], 'jobs': results,
           'note': 'v1 records come from runner snapshots dca1ce37 (C01/C02), 17d5a4ea (C03), d7ec9c32 (C04, D01), 7d486f57 (D02, M01), '
                   '2e92c858 (M02) and the unsnapshotted diag runner; identity of all compared fields shows v2 reproduces the '
                   'v1 trajectories of these families (retention adds logging only).'}
    (HERE / 'logs' / 'v2_replay_check.json').write_text(json.dumps(rep, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'all_identical': allid, 'runner_sha256': sha,
                      'jobs': [(r['job'], [s['identical'] for s in r['starts']], [s['v2_retained'] for s in r['starts']]) for r in results]}, indent=0))


if __name__ == '__main__':
    main()
