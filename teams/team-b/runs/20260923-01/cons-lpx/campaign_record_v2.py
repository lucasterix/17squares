"""Campaign record v2 (master schema campaign.example.json + CONSTRUCTION_RULES_v2 provenance fields).
Versioned successor of campaign_record.py (unchanged).  Python stdlib.
python campaign_record_v2.py CAMPAIGN_ID KIND CONFIG1.json [CONFIG2 ...] [--exact INDEX.json ...] [--next "text"]
KIND: v1walk (walk.js) | v1scan (scan.js + walkcore.js) | v2scan (scan_v2.js + walkcore_v2.js + retain_v2.js)
Writes campaigns/<CAMPAIGN_ID>.json; refuses to overwrite an existing record."""
import json, sys, os, hashlib, glob
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'teams/team-b/runs/20260923-01/cons-lpx/'
LABEL = ('LABELLED restricted experiment (cons-lpx): all angles fixed to exact rational half-angle tangents of the '
         'stratum (class counts fixed), narrow squares at EXACTLY 0; the branch LP optimises centres and L inside '
         'one separating-axis branch cell; nothing here is exhaustive and nothing implies a lower bound')
RESIDUAL = ('nonnegative means feasible (float discovery values): wall residual = min over squares of x_i-h_i, '
            'L-x_i-h_i, y_i-h_i, L-y_i-h_i with h_i=(|cos|+|sin|)/2 (support half-width; equivalent to the 4 vertex-wall '
            'conditions); pair residual = min over pairs of max over the 8 separating half-axes sg*<n, a_j-a_i> - '
            '(1+|cosD|+|sinD|)/2 (= max over the 4 edge normals of the projection gap, DERIVATION.tex Thm 1 Step 0). '
            'Exact decision: exact_lpx.py (Fractions) + own exact SAT check + master verifier; Sturm comparison with U.')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def main():
    args = sys.argv[1:]
    cid, kind = args[0], args[1]
    cfgs, exact_idx, nxt = [], [], None
    k = 2
    while k < len(args):
        if args[k] == '--exact':
            exact_idx.append(args[k + 1]); k += 2
        elif args[k] == '--next':
            nxt = args[k + 1]; k += 2
        else:
            cfgs.append(args[k]); k += 1
    out = HERE / 'campaigns' / (cid + '.json')
    if out.exists():
        raise SystemExit('refusing to overwrite ' + str(out))
    seeds, start_seeds, budgets, reasons, logs = [], [], [], {}, []
    best, wmin, pmin, n_starts, n_moves, n_lp = None, None, None, 0, 0, 0
    prov, budget_kind, retention = None, None, []
    for cp in cfgs:
        cfg = json.load(open(cp, encoding='utf-8'))
        seeds.append(cfg['seed'])
        logp = HERE / cfg['out_dir'] / (cfg['campaign_id'] + '.jsonl')
        logs.append({'path': BASE + logp.relative_to(HERE).as_posix(), 'sha256': sha(logp)})
        for line in open(logp, encoding='utf-8'):
            r = json.loads(line)
            t = r.get('type')
            if t == 'config' and r.get('provenance'):
                prov = r['provenance']
            if t == 'start':
                n_starts += 1
                reasons[r['reason']] = reasons.get(r['reason'], 0) + 1
                if 'start_seed' in r:
                    start_seeds.append([r.get('point'), r['phase'], r['start'], r['start_seed']])
            for f in ('L', 'L_refined', 'bestL'):
                v = r.get(f)
                if isinstance(v, (int, float)) and (best is None or v < best):
                    best = v
            if t in ('record', 'refined'):
                res = r['residuals']
                wmin = res['wall'] if wmin is None else min(wmin, res['wall'])
                pmin = res['pair'] if pmin is None else min(pmin, res['pair'])
            if t == 'point':
                n_moves += r.get('moves', 0)
                n_lp += r.get('lp_solves', 0) or 0
                budgets.append({'point': r['id'], 'coldStarts': r['coldStarts'], 'seededStarts': r['seededStarts'], 'moves': r['moves'],
                                'bestL': r['bestL'], 'elapsed_s': r['elapsed_s']})
            if t == 'summary':
                budgets.append({'campaign_id': r.get('campaign_id', r.get('campaign')), 'wall_s': r.get('wall_s'), 'lp': r.get('lp'),
                                'moves': r.get('moves', r.get('totalMoves'))})
                if r.get('budget_kind'):
                    budget_kind = r['budget_kind']
                if r.get('retention_counts') is not None:
                    retention.append({'campaign_id': r['campaign_id'], 'counts': r['retention_counts'],
                                      'apparent_file': BASE + 'FROZEN/%s.apparent.jsonl' % r['campaign_id'],
                                      'near_file': BASE + 'NEAR_U/%s.near.jsonl' % r['campaign_id']})
    if kind.startswith('v1'):
        runner = ['walk.js', 'lpx.js'] if kind == 'v1walk' else ['scan.js', 'walkcore.js', 'lpx.js']
        hashes = {f: sha(HERE / f) for f in runner}
        caveat = []
        if kind == 'v1walk' and cid.startswith('GB'):
            caveat.append('gate (b) started about 19:15 local and lpx.js was last modified 19:17:29 local: the lpx.js bytes used by gate (b) '
                          'are NOT preserved; the hash above is of the current file')
        if cid.startswith('E1S-MAP'):
            caveat.append('E1S-MAP ran 19:27-19:33 local on a scan.js older than the current file (mtime 19:35:23 local; bestState fix); '
                          'those scan.js bytes are NOT preserved')
        budget_kind = ('wall-clock experiment; prefix-reproducible only (time budgets per start/point; per-process RNG seeded once per '
                       'config, so a start cannot be replayed without replaying its predecessors)')
        retro = []
        for p, cls in ((HERE / 'FROZEN' / 'retro_apparent.jsonl', 'apparent'), (HERE / 'NEAR_U' / 'retro_near.jsonl', 'near')):
            for line in open(p, encoding='utf-8'):
                r = json.loads(line)
                if any(r['file'] == l['path'][len(BASE):] for l in logs):
                    retro.append([r['id'], cls, r['file'], r['line']])
        retention = {'mode': 'retroactive scan (retain_scan_v2.py) of the kept logs; v1 runners had no tolerance gate but logged a state '
                             'only at the first occurrence of its 9-decimal L key per point (record_L 4.70)',
                     'retained_lines': retro, 'exact': BASE + 'FROZEN/RETRO_EXACT.json'}
    else:
        hashes = (prov or {}).get('hashes')
        caveat = []
    rec = {
        'schema_version': 1, 'status': 'EXECUTED', 'campaign_id': cid,
        'family': 'B-CONS-LPX: exact fixed-angle branch-LP contact-system walk (parallel tempering in L over branch cells); construction only',
        'restricted_experiment_label': LABEL,
        'producer_commit': 'working tree of codex/team-b; the spawner commits (base 106a8fa at resume)',
        'runner_path': [BASE + f for f in (hashes or {}) if f != 'config'],
        'runner_sha256': hashes, 'hash_caveats': caveat,
        'algorithm_version': (prov or {}).get('walk_version', 'cons-lpx v1 (walk.js / scan.js + walkcore.js, lpx.js)'),
        'node_version': (prov or {}).get('node', 'v24.15.0 (same machine)'),
        'config_paths': [BASE + Path(c).resolve().relative_to(HERE).as_posix() for c in cfgs],
        'config_sha256': {Path(c).name: sha(c) for c in cfgs},
        'logs': logs,
        'seed': seeds, 'start_seeds': start_seeds if start_seeds else 'v1: not per start (one RNG per config)',
        'budget_kind': budget_kind,
        'start_family': 'per grid point: cold random layouts (uniform centres in [0.55, 4.15]^2) and/or seeded from the running pool of '
                        'this process\'s best distinct states (neighbour transfer); see configs',
        'uses_E1_geometry': 'stratum angles chosen on grids around E1-like angles; positions random or pool-seeded (no E1 positions)',
        'free_variables': ['all 34 centre coordinates', 'container side L', 'branch (separating half-axis) of every pair'],
        'imposed_restrictions': ['angles fixed to the stratum (exact rational half-angle tangents); narrow squares exactly 0',
                                 'class counts fixed per stratum'],
        'actual_budget': {'per_point_and_batch': budgets, 'starts_total': n_starts, 'moves_total': n_moves, 'lp_solves_total': n_lp or None},
        'termination_reason': reasons,
        'best_numerical_side': best, 'minimum_wall_residual': wmin, 'minimum_pair_residual': pmin,
        'residual_convention': RESIDUAL,
        'retention': retention,
        'exact_check': {'status': 'run' if exact_idx else 'not_run', 'output_path': [BASE + p for p in exact_idx]},
        'independent_audit': {'status': 'not_run', 'commit': None},
        'master_acceptance': 'not_requested',
        'lower_bound_implication': 'none',
        'next_experiment': nxt,
    }
    if exact_idx:
        summ = []
        for p in exact_idx:
            d = json.load(open(HERE / p, encoding='utf-8'))
            ents = d['entries'] if isinstance(d, dict) and 'entries' in d else d
            summ.append({'index': BASE + p, 'n': len(ents),
                         'compare_U': sorted(set(e.get('compare_U') for e in ents if e.get('compare_U'))),
                         'min_exact_L_float': min((e['L_float'] for e in ents if e.get('L_float') is not None), default=None),
                         'master_geometry': sorted(set(str((e.get('master_verifier') or {}).get('geometry')) for e in ents))})
        rec['exact_check']['summary'] = summ
    os.makedirs(out.parent, exist_ok=True)
    json.dump(rec, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(out)


if __name__ == '__main__':
    main()
