"""For each campaign record: take the best SLP-polished configuration of that campaign (pool/polished_B*.json),
build the exact rational candidate (catools.export), run the master verifier (geometry; and
--require-improvement), and write the result into the campaign record's exact_check field.
usage: python campaign_exact.py CAMPAIGN_ID..."""
import glob
import json
import subprocess
import sys
from pathlib import Path

import catools

HERE = Path(__file__).resolve().parent
REL = 'teams/team-b/runs/20260923-01/cons-assembly/'


def main():
    recs = []
    for f in sorted(glob.glob(str(HERE / 'pool' / 'polished_B*.json'))):
        for r in json.loads(Path(f).read_text(encoding='utf-8'))['records']:
            r['_file'] = Path(f).name
            recs.append(r)
    for cid in sys.argv[1:]:
        cp = HERE / 'campaigns' / f'{cid}.json'
        c = json.loads(cp.read_text(encoding='utf-8'))
        run = c['candidate_paths'][0].replace(REL, '').replace('/summary.json', '')
        mine = sorted([r for r in recs if r['campaign_dir'].rstrip('/').endswith(run)], key=lambda r: r['L_slp'])
        if not mine:
            print(cid, 'no polished record'); continue
        b = mine[0]
        data, res, delta = catools.export(b['config'], 10**9)
        name = f'exact/{cid}.best.exact.json'
        (HERE / name).write_text(json.dumps(data, indent=1) + '\n', encoding='utf-8', newline='\n')
        p1 = subprocess.run([sys.executable, str(HERE / 'inputs/verify_rational_packing.py'), str(HERE / name)], capture_output=True, text=True)
        p2 = subprocess.run([sys.executable, str(HERE / 'inputs/verify_rational_packing.py'), str(HERE / name), '--require-improvement'], capture_output=True, text=True)
        vo = HERE / f'exact/{cid}.best.verifier.json'
        vo.write_text(p1.stdout, encoding='utf-8', newline='\n')
        v = json.loads(p1.stdout)
        c['slp_polish'] = {'path': REL + 'pool/' + b['_file'], 'start_idx': b['start_idx'], 'L_runner': b['L_runner'], 'L_slp_float': b['L_slp'],
                           'min_residual_float_after_slp': b['min_residual_float']}
        c['exact_check'] = {'status': f"geometry {v['geometry']} (exit {p1.returncode}); --require-improvement exit {p2.returncode}; comparison_to_reference_U {v.get('comparison_to_reference_U')}",
                            'input_commit': 'uncommitted at check time (spawner commits); verifier = ba22bc4 copy in inputs/',
                            'candidate_path': REL + name, 'output_path': REL + vo.relative_to(HERE).as_posix(), 'L_exact': data['L'],
                            'minimum_wall_margin_exact': v.get('minimum_wall_margin'), 'inflation_delta_relative': delta}
        cp.write_text(json.dumps(c, indent=1) + '\n', encoding='utf-8', newline='\n')
        print(cid, b['L_slp'], data['L'], v['geometry'], v.get('comparison_to_reference_U'), p1.returncode, p2.returncode)


if __name__ == '__main__':
    main()
