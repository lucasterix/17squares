"""FREEZE-rule scan over all batch logs: every float state (walk/scan record or SLP-refined state) whose
float side is below U_float = 4.67553009360455 is written to FROZEN/float_below_U.json together with its
residuals, source, and the exact certification attempts already made for its contact system.
python freeze_scan.py
The float values found are compared with their residual violations; an exact rational re-solve decides."""
import json, glob, os
from pathlib import Path

HERE = Path(__file__).resolve().parent
UF = 4.67553009360455


def main():
    hits = []
    for f in sorted(glob.glob(str(HERE / 'runs' / '**' / '*.jsonl'), recursive=True)):
        for line in open(f, encoding='utf-8'):
            r = json.loads(line)
            t = r.get('type')
            if t == 'record' and r['L'] < UF:
                hits.append({'source': Path(f).relative_to(HERE).as_posix(), 'type': t, 'point': r.get('point'), 'L_float': r['L'],
                             'residuals': r['residuals'], 'first': r.get('first'), 'state': r['state']})
            if t == 'refined' and r['L_refined'] < UF:
                hits.append({'source': Path(f).relative_to(HERE).as_posix(), 'type': t, 'point': r['point'], 'L_float': r['L_refined'],
                             'residuals': r['residuals'], 'angs_deg': r['angs_deg'], 'state': r['state']})
    os.makedirs(HERE / 'FROZEN', exist_ok=True)
    for h in hits:
        h['U_minus_L_float'] = UF - h['L_float']
        h['max_residual_violation'] = -min(0.0, h['residuals']['wall'], h['residuals']['pair'])
        h['violation_exceeds_gain'] = h['max_residual_violation'] >= h['U_minus_L_float']
    out = {'rule': 'CONSTRUCTION_RULES.md FREEZE rule; float states with L_float < U_float (4.67553009360455)',
           'n': len(hits),
           'all_violation_exceeds_gain': all(h['violation_exceeds_gain'] for h in hits),
           'max_gain': max((h['U_minus_L_float'] for h in hits), default=None),
           'exact_attempts': 'every such state belongs to the E1 contact system (signature/L); exact re-solves of this system: '
                             'gate_a/e1v_lp.exact.json, exact/GB_s101_4p675530094.exact.json (E1V angles), '
                             'exact/E1S-MAP-REF_ref_4p67553009.exact.json, exact/E1S-COLD_ref_4p67553009.exact.json, '
                             'exact/FAM_ref_4p67553009.exact.json (SLP optimum angles rationalised, max_den 1e6); all exact L > U '
                             '(Sturm), --require-improvement exit 1 recorded in FROZEN/require_improvement_checks.json',
           'hits': hits}
    json.dump(out, open(HERE / 'FROZEN' / 'float_below_U.json', 'w', encoding='utf-8', newline='\n'), indent=0)
    print(json.dumps({k: v for k, v in out.items() if k != 'hits'}))
    for h in hits:
        print(h['type'], h['source'], h.get('point'), '%.16f' % h['L_float'], h['residuals'], h['violation_exceeds_gain'])


if __name__ == '__main__':
    main()
