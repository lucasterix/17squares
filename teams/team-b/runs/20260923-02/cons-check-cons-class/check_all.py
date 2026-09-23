"""Run own_check + master verifier copy on every exact candidate of cons-class.

Run from this directory:  python check_all.py
Writes logs/exact_check_all.json.  Sequential (one child process at a time).
"""
import json
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import own_check as oc

HERE = Path(__file__).resolve().parent
OBJ = (HERE / '..' / '..' / '20260923-01' / 'cons-class').resolve()
VER = HERE / 'inputs' / 'verify_rational_packing.py'
SKIP_SUFFIX = ('.meta.json', '.summary.json', '.verify.json', '.verify_improve.json', '.cfg.json')


def candidates():
    out = []
    for sub in ('exact', 'exact/retained', 'FROZEN', 'NEAR_U', 'NEAR_U/retro'):
        d = OBJ / sub
        if not d.is_dir():
            continue
        for p in sorted(d.glob('*.json')):
            if p.name.endswith(SKIP_SUFFIX) or p.name == 'INDEX.json':
                continue
            try:
                data = json.loads(p.read_text(encoding='utf-8'))
            except Exception:
                continue
            if isinstance(data, dict) and isinstance(data.get('squares'), list) and 'L' in data \
                    and data['squares'] and isinstance(data['squares'][0], dict) and 'cos' in data['squares'][0]:
                out.append(p)
    return out


def master(p, improve):
    cmd = [sys.executable, str(VER), str(p)] + (['--require-improvement'] if improve else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        js = json.loads(r.stdout)
    except Exception:
        js = {'raw': r.stdout[:500], 'err': r.stderr[:500]}
    return r.returncode, js


def main():
    rows = []
    disagreements = []
    below_U = []
    for p in candidates():
        rel = p.relative_to(OBJ).as_posix()
        data = json.loads(p.read_text(encoding='utf-8'))
        mine = oc.check_packing(data)
        widths = mine.pop('_widths')
        rc0, m0 = master(p, False)
        rc1, m1 = master(p, True)
        row = {'file': rel, 'sha256': oc.sha256(p), 'own': mine,
               'master': {'exit': rc0, 'exit_require_improvement': rc1,
                          'geometry': m0.get('geometry'), 'L': m0.get('L'),
                          'comparison': m0.get('comparison_to_reference_U'),
                          'minimum_wall_margin': m0.get('minimum_wall_margin'),
                          'input_sha256': m0.get('input_sha256')}}
        # agreement between checkers
        agree = (m0.get('geometry') == ('PASS' if mine['feasible'] else 'FAIL')
                 and (not mine['feasible'] or (m0.get('L') == mine['L']
                      and m0.get('comparison_to_reference_U') == mine['vs_U']
                      and m0.get('minimum_wall_margin') == mine['min_wall_margin']))
                 and m0.get('input_sha256') == row['sha256'])
        if mine['feasible']:
            mg = min(Fr(w['gap']) for w in m0.get('pair_witnesses', [])) if m0.get('pair_witnesses') else None
            row['master']['min_pair_gap'] = None if mg is None else str(mg)
            agree = agree and (mg is not None and str(mg) == mine['min_pair_gap'])
        row['checkers_agree'] = agree
        if not agree:
            disagreements.append(rel)
        # producer claims
        meta_p = p.with_name(p.name[:-5] + '.meta.json')
        summ_p = p.with_name(p.name[:-5] + '.summary.json')
        claims = {}
        if meta_p.exists():
            meta = json.loads(meta_p.read_text(encoding='utf-8'))
            tau = oc.rat(meta['tau'])
            des = meta.get('designated_narrow', [])
            mine_cls = oc.class_check({'_widths': widths}, des, tau)
            row['class_check_own'] = mine_cls
            claims['meta_class_all_le_tau'] = meta.get('class_check_exact', {}).get('all_designated_width_le_tau')
            wc = meta.get('wide_counts_exact', {})
            claims['meta_gt_W'] = wc.get('width_gt_W_2289_2000')
            claims['meta_gt_M'] = wc.get('width_gt_M_5479_5000')
            aft = meta.get('after', {})
            claims['meta_L'] = aft.get('L')
            claims['meta_min_wall_margin_exact'] = aft.get('min_wall_margin_exact')
            claims['meta_min_pair_gap_exact'] = aft.get('min_pair_gap_exact')
            claims['meta_L_le_V'] = meta.get('L_le_V_exact')
            row['claims_match'] = {
                'class': claims['meta_class_all_le_tau'] == mine_cls['all_designated_le_tau'],
                'gt_W': claims['meta_gt_W'] == mine['count_width_gt_W'],
                'gt_M': claims['meta_gt_M'] == mine['count_width_gt_M'],
                'L': claims['meta_L'] == mine['L'],
                'wall': claims['meta_min_wall_margin_exact'] == mine['min_wall_margin'],
                'pair_gap': claims['meta_min_pair_gap_exact'] == mine['min_pair_gap'],
                'L_le_V': claims['meta_L_le_V'] == mine['L_le_V'],
            }
        if summ_p.exists():
            sm = json.loads(summ_p.read_text(encoding='utf-8'))
            row.setdefault('claims_match', {})
            row['claims_match']['summary_L'] = sm.get('L') == mine['L']
            row['claims_match']['summary_cmp'] = sm.get('comparison_to_reference_U') == mine['vs_U']
            row['claims_match']['summary_sha256'] = sm.get('input_sha256') == row['sha256']
            row['claims_match']['summary_exit'] = (sm.get('verifier_exit') == rc0
                                                   and sm.get('verifier_require_improvement_exit') == rc1)
        row['claims_raw'] = claims
        if mine['feasible'] and mine['vs_U'] == 'less':
            below_U.append(rel)
        rows.append(row)
        print(rel, mine['feasible'], mine['L_float'], mine['vs_U'], rc0, rc1, agree,
              all(row.get('claims_match', {}).values()), flush=True)
    out = {'object_dir': 'teams/team-b/runs/20260923-01/cons-class',
           'n_candidates': len(rows), 'below_U': below_U,
           'checker_disagreements': disagreements, 'rows': rows}
    (HERE / 'logs').mkdir(exist_ok=True)
    with open(HERE / 'logs' / 'exact_check_all.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
    print('N', len(rows), 'below_U', below_U, 'disagreements', disagreements)


if __name__ == '__main__':
    main()
