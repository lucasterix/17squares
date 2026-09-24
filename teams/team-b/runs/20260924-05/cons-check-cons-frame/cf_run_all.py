"""cf_run_all.py -- run the own exact checker and the master verifier copy on every exact candidate.

usage: python cf_run_all.py PART NPARTS       (writes results/results_PART.jsonl; resumable)
       python cf_run_all.py --list             (print the candidate list and counts)
Candidates (object = teams/team-b/runs/20260924-05/cons-frame, read-only):
  exact/**/*_exact.json, controls/*_core_greedy_frame.json, FROZEN/**/*.json, NEAR_U/**/*.json
  (top-level FROZEN/ and NEAR_U/ are scanned; numeric NEAR_U originals under calibration/ret and
  census1/ret are float records, see cf_retention.py).
The master verifier (inputs/verify_rational_packing.py, ba22bc4) is run in geometry mode on every
file and additionally with --require-improvement whenever either checker says L < U.
"""
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
sys.path.insert(0, HERE)
import cf_exact  # own checker


def candidates():
    pats = ['exact/**/*_exact.json', 'controls/*_core_greedy_frame.json', 'FROZEN/**/*.json', 'NEAR_U/**/*.json']
    out = []
    for p in pats:
        out += glob.glob(os.path.join(OBJ, p), recursive=True)
    rel = sorted(set(os.path.relpath(f, OBJ).replace('\\', '/') for f in out))
    return rel


def verifier(path, require):
    args = [sys.executable, os.path.join(HERE, 'inputs', 'verify_rational_packing.py'), path]
    if require:
        args.append('--require-improvement')
    pr = subprocess.run(args, capture_output=True, text=True)
    try:
        o = json.loads(pr.stdout)
    except Exception:
        return {'exit': pr.returncode, 'geometry': 'UNPARSEABLE', 'stdout': pr.stdout[:300], 'stderr': pr.stderr[:300]}
    res = {'exit': pr.returncode, 'geometry': o.get('geometry'), 'cmp': o.get('comparison_to_reference_U'),
           'L': o.get('L'), 'input_sha256': o.get('input_sha256')}
    if o.get('geometry') == 'FAIL':
        res['reason'] = o.get('reason')
        res['detail'] = {k: o.get(k) for k in ('square', 'pair', 'best_separating_gap') if k in o}
    if o.get('geometry') == 'PASS':
        res['min_wall'] = o.get('minimum_wall_margin')
        gaps = [w['gap'] for w in o.get('pair_witnesses', [])]
        from fractions import Fraction as Fr
        res['min_pair_gap'] = str(min(Fr(g) for g in gaps)) if gaps else None
    if o.get('geometry') == 'INPUT_REJECTED':
        res['error'] = o.get('error')
    return res


def main():
    if sys.argv[1] == '--list':
        c = candidates()
        from collections import Counter
        print(len(c), Counter(x.split('/')[0] + '/' + (x.split('/')[1] if x.startswith('exact') else '') for x in c))
        return
    part, nparts = int(sys.argv[1]), int(sys.argv[2])
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    outp = os.path.join(HERE, 'results', 'results_%d.jsonl' % part)
    done = set()
    if os.path.exists(outp):
        for line in open(outp, encoding='utf-8'):
            line = line.strip()
            if line:
                done.add(json.loads(line)['file'])
    todo = [c for k, c in enumerate(candidates()) if k % nparts == part and c not in done]
    with open(outp, 'a', encoding='utf-8', newline='\n') as f:
        for rel in todo:
            full = os.path.join(OBJ, rel)
            own = cf_exact.check_file(full)
            own['file'] = rel
            ver = verifier(full, False)
            rec = {'file': rel, 'own': own, 'master': ver}
            less = own.get('cmp_U') == 'less' or ver.get('cmp') == 'less'
            if less:
                rec['master_require_improvement'] = verifier(full, True)
            agree = (own.get('status') == 'checked') == (ver.get('geometry') in ('PASS', 'FAIL'))
            if own.get('status') == 'checked' and ver.get('geometry') in ('PASS', 'FAIL'):
                agree = (own['feasible'] == (ver['geometry'] == 'PASS'))
                if ver['geometry'] == 'PASS':
                    agree = agree and own['cmp_U'] == ver['cmp'] and own['L'] == ver['L'] \
                        and own['min_wall'] == ver['min_wall'] and own['min_pair_gap'] == ver['min_pair_gap']
            rec['agree'] = agree
            f.write(json.dumps(rec) + '\n')
            f.flush()


if __name__ == '__main__':
    main()
