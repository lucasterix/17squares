"""Exact decision for the retained retroactive cases (CONSTRUCTION_RULES_v2 section 1), SEPARATE from the
numeric originals.  Reads FROZEN/retro_apparent.jsonl and NEAR_U/retro_near.jsonl (written once by
retain_scan_v2.py --no-exact; never modified here) and writes reconstructions to FROZEN/exact/ and
NEAR_U/exact/ plus the index FROZEN/RETRO_EXACT.json.  Per line with a state:
  record/point line (exact grid angles): exact rational LP re-solve of the recorded basis;
  refined line (SLP float angles): angles rationalised with max_den 1e6 and 1e9, float LP basis at the
  rational angles, exact re-solve;
then own exact actual-square check, Sturm comparison with the algebraic U, master verifier, and master
verifier --require-improvement.  Lines without a state (start/summary/console/.out/exact-record copies)
point to the logged line holding the state.  Python stdlib; never python -O.
python retain_exact_v2.py"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import retain_scan_v2 as RS


def main():
    ret = []
    for p in (HERE / 'FROZEN' / 'retro_apparent.jsonl', HERE / 'NEAR_U' / 'retro_near.jsonl'):
        ret += [json.loads(l) for l in open(p, encoding='utf-8')]
    ret.sort(key=lambda r: r['id'])
    out = HERE / 'FROZEN' / 'RETRO_EXACT.json'
    if out.exists():
        raise SystemExit('refusing to overwrite %s' % out)
    ex = RS.exact_reconstructions(ret, None)
    s = {'n_lines': len(ret), 'n_reconstructions': sum(1 for e in ex if e.get('candidate_path')),
         'compare_U_counts': {k: sum(1 for e in ex if e.get('compare_U') == k) for k in ('less', 'equal', 'greater')},
         'own_check_all_admissible': all((e.get('own_check') or {}).get('admissible') for e in ex if e.get('candidate_path')),
         'master_geometry_all_pass': all((e.get('master_verifier') or {}).get('geometry') == 'PASS' for e in ex if e.get('candidate_path')),
         'require_improvement_exits': sorted(set((e.get('require_improvement') or {}).get('exit') for e in ex if e.get('candidate_path'))),
         'min_exact_L_float': min((e['L_float'] for e in ex if e.get('L_float') is not None), default=None),
         'entries': ex}
    json.dump(s, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
    print(json.dumps({k: v for k, v in s.items() if k != 'entries'}))


if __name__ == '__main__':
    main()
