"""Final candidate pool of cons-assembly (FLOAT DISCOVERY data + exact exports of the representatives).

usage: python final_pool.py
1. converts pool/refine_B5_slp.json (refine run s504) into the polished-record format -> pool/polished_B5_refine.json
2. clusters ALL polished records pool/polished_B*.json with catools.pool (POST-HOC clustering, not imposed)
   -> pool/pool_final.json
3. exact rational export (catools.export, den 1e9) of every representative with L < 4.70, master verifier
   (geometry; --require-improvement) -> exact/final/FP-CA-XX.exact.json, .verifier.json, pool/exact_final_summary.json
The E1 distances of the representatives are computed separately by e1_distance.py (reads E1 only for that report).
"""
import json
import subprocess
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'
VER = HERE / 'inputs/verify_rational_packing.py'
U = 4.67553009360455095


def main():
    ref = json.loads((HERE / 'pool/refine_B5_slp.json').read_text(encoding='utf-8'))
    src = {c['id']: c['source'] for c in json.loads((HERE / 'runs/B5/refine_input.json').read_text(encoding='utf-8'))['candidates']}
    recs = [{'campaign_dir': 'runs/B5/refine-distinct-s504', 'family': 'refine', 'base_seed': 504, 'start_idx': r['id'], 'start_seed': None,
             'params': {'refine_input': src[r['id']]}, 'L_runner': r['L_refine'], 'L_slp': r['L_slp'], 'min_residual_float': r['min_residual_float'],
             'config': r['config']} for r in ref['records']]
    (HERE / 'pool/polished_B5_refine.json').write_text(json.dumps({'method': ref['method'] + ' (converted to polished-record format by final_pool.py)',
                                                                  'records': recs}, indent=1) + '\n', encoding='utf-8', newline='\n')
    files = sorted(str(p.relative_to(HERE).as_posix()) for p in (HERE / 'pool').glob('polished_B*.json'))
    print('inputs:', files)
    catools.pool(str(HERE / 'pool/pool_final.json'), [str(HERE / f) for f in files], keep=60)
    pool = json.loads((HERE / 'pool/pool_final.json').read_text(encoding='utf-8'))
    for r in pool['candidates']:     # make stored paths repository-relative
        r['campaign_dir'] = r['campaign_dir'].replace('\\', '/').split('cons-assembly/')[-1]
        if 'polished_file' in r:
            r['polished_file'] = r['polished_file'].split('cons-assembly/')[-1]
    pool['inputs'] = [REL + f for f in files]
    (HERE / 'pool/pool_final.json').write_text(json.dumps(pool, indent=1) + '\n', encoding='utf-8', newline='\n')
    (HERE / 'exact/final').mkdir(exist_ok=True)
    rows = []
    for r in pool['candidates']:
        if r['L'] >= 4.70:
            continue
        data, res, delta = catools.export(r['config'], 10**9)
        name = f"exact/final/FP-{r['id']}.exact.json"
        if data is None:
            rows.append({'id': r['id'], 'L_float': r['L'], 'export': 'FAILED'}); continue
        (HERE / name).write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8', newline='\n')
        p1 = subprocess.run([sys.executable, str(VER), str(HERE / name)], capture_output=True, text=True)
        p2 = subprocess.run([sys.executable, str(VER), str(HERE / name), '--require-improvement'], capture_output=True, text=True)
        (HERE / name.replace('.exact.json', '.verifier.json')).write_text(p1.stdout, encoding='utf-8', newline='\n')
        v = json.loads(p1.stdout)
        rows.append({'id': r['id'], 'family': r['family'], 'source': f"{r['campaign_dir']} start {r['start_idx']}", 'L_float': r['L'],
                     'cluster_size': 1 + len(r['cluster_members']), 'L_exact': data['L'], 'inflation_delta_relative': delta,
                     'geometry': v['geometry'], 'exit_geometry': p1.returncode, 'exit_require_improvement': p2.returncode,
                     'comparison_to_reference_U': v.get('comparison_to_reference_U'), 'candidate_path': REL + name,
                     'verifier_output': REL + name.replace('.exact.json', '.verifier.json')})
        print(rows[-1]['id'], r['L'], data['L'], v['geometry'], v.get('comparison_to_reference_U'), p1.returncode, p2.returncode)
        if r['L'] < U or v.get('comparison_to_reference_U') not in ('greater',):
            print('*** CHECK: representative at or below U -> FREEZE rule ***')
    (HERE / 'pool/exact_final_summary.json').write_text(json.dumps({'note': 'exact exports of final-pool representatives with L < 4.70 '
                                                                             '(uniform inflation; verifier = inputs/verify_rational_packing.py, ba22bc4 copy)',
                                                                     'rows': rows}, indent=1) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
