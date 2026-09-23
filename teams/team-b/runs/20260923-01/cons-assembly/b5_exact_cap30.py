"""Exact export of the best RUNNER configuration (no SLP: the SLP polish is uncapped and leaves the declared
30-deg domain) of the two B5 tilt-capped campaigns, master verifier check, and the uncapped-SLP note.
usage: python b5_exact_cap30.py
Writes exact/TB-CA-B5-cap30-*.best.exact.json, exact/TB-CA-B5-cap30-*.best.verifier.json and patches the
exact_check / uncapped_slp_note fields of campaigns/TB-CA-B5-cap30-*.json."""
import json
import math
import subprocess
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'
VER = HERE / 'inputs/verify_rational_packing.py'


def main():
    pol = json.loads((HERE / 'pool/polished_B5_cap30_uncapped_slp.json').read_text(encoding='utf-8'))['records']
    for run, cid in (('runs/B5/cap30-uniform-s501', 'TB-CA-B5-cap30-uniform-s501'), ('runs/B5/cap30-blocks-s502', 'TB-CA-B5-cap30-blocks-s502')):
        s = json.loads((HERE / run / 'summary.json').read_text(encoding='utf-8'))
        best = min(s['top'], key=lambda t: t['L_best'])
        data, res, delta = catools.export(best['config'], 10**9)
        name = f'exact/{cid}.best.exact.json'
        (HERE / name).write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8', newline='\n')
        p1 = subprocess.run([sys.executable, str(VER), str(HERE / name)], capture_output=True, text=True)
        p2 = subprocess.run([sys.executable, str(VER), str(HERE / name), '--require-improvement'], capture_output=True, text=True)
        vo = HERE / f'exact/{cid}.best.verifier.json'
        vo.write_text(p1.stdout, encoding='utf-8', newline='\n')
        v = json.loads(p1.stdout)
        cp = HERE / 'campaigns' / f'{cid}.json'
        c = json.loads(cp.read_text(encoding='utf-8'))
        c['exact_check'] = {'status': f"geometry {v['geometry']} (exit {p1.returncode}); --require-improvement exit {p2.returncode}; comparison_to_reference_U {v.get('comparison_to_reference_U')}",
                            'input_commit': 'uncommitted at check time (spawner commits); verifier = ba22bc4 copy in inputs/',
                            'exported_config': f"runner top configuration idx {best['idx']} (L_best {best['L_best']!r}; no SLP, so the declared cap is respected)",
                            'candidate_path': REL + name, 'output_path': REL + vo.relative_to(HERE).as_posix(), 'L_exact': data['L'],
                            'minimum_wall_margin_exact': v.get('minimum_wall_margin'), 'inflation_delta_relative': delta}
        mine = [r for r in pol if r['campaign_dir'].rstrip('/').endswith(run)]
        c['uncapped_slp_note'] = ('Diagnostic only: slp.js (which has NO tilt cap) applied to the 12 retained configurations of this run gives sides '
                                  + ', '.join(f"{r['L_slp']:.10f}" for r in sorted(mine, key=lambda r: r['L_slp']))
                                  + ' (pool/polished_B5_cap30_uncapped_slp.json): the 3+sqrt(3) value is an artefact of the declared cap; once the cap is '
                                  'removed these configurations fall to 4+1/sqrt(2) = 4.7071067812 or other values above 4.70, none near U.')
        cp.write_text(json.dumps(c, indent=1) + '\n', encoding='utf-8', newline='\n')
        print(cid, best['L_best'], data['L'], v['geometry'], v.get('comparison_to_reference_U'), p1.returncode, p2.returncode, delta)


if __name__ == '__main__':
    main()
