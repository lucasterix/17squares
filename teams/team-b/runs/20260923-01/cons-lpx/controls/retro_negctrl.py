"""Negative control for the retroactive retention scanner retain_scan_v2.py (classify + scan_values), run from
the cons-lpx directory: python controls/retro_negctrl.py -> controls/retro_negctrl_result.json.
Synthetic log lines (not packings) at U_float-1e-12 and U_float+5e-7 in every field shape the scanner reads."""
import json, sys, os
sys.path.insert(0, os.getcwd())
import retain_scan_v2 as RS
U = RS.UF
cases = [
    ('record L = U-1e-12', {'type': 'record', 'L': U - 1e-12, 'residuals': {'wall': 0, 'pair': -1e-12}}, 'apparent'),
    ('record L = U+5e-7', {'type': 'record', 'L': U + 5e-7, 'residuals': {'wall': 0, 'pair': 0}}, 'near'),
    ('refined L_refined = U-1e-12', {'type': 'refined', 'L_refined': U - 1e-12, 'L_grid': 4.69}, 'apparent'),
    ('start bestL = U+5e-7', {'type': 'start', 'bestL': U + 5e-7}, 'near'),
    ('summary points[0].refined[1] = U-1e-12', {'type': 'summary', 'points': [{'bestL': 4.7, 'refined': [4.69, U - 1e-12]}]}, 'apparent'),
    ('console .out refined list U+5e-7', {'point': 'x', 'bestL': 4.7, 'refined': [U + 5e-7]}, 'near'),
    ('record L = U+2e-6 (outside band)', {'type': 'record', 'L': U + 2e-6}, None),
]
out = []
for name, rec, exp in cases:
    hits = [(p, v, RS.classify(v)) for p, v in RS.scan_values(rec)]
    hits = [h for h in hits if h[2]]
    got = ('apparent' if any(h[2] == 'apparent' for h in hits) else 'near') if hits else None
    out.append({'case': name, 'expect': exp, 'got': got, 'fields': [[p, repr(v), c] for p, v, c in hits], 'ok': got == exp})
res = {'control': 'retain_scan_v2.py negative control', 'U_float': U, 'cases': out, 'all_ok': all(o['ok'] for o in out)}
json.dump(res, open('controls/retro_negctrl_result.json', 'w', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps({'all_ok': res['all_ok'], 'cases': [[o['case'], o['got'], o['ok']] for o in out]}))
