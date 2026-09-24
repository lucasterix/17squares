"""Status table for the targets T(k, tau) from the exact class packings in exact/*.summary.json.

T(k, tau): "every admissible packing of 17 unit squares in [0,L]^2 with L <= V has at least k squares of
width > tau". A packing in N(n, tau) (n designated squares of width <= tau, checked exactly) with
L <= V (exact) has at most 17 - n squares of width > tau and is therefore an EXACT OBSTRUCTION to
T(18 - n, tau) (and to every T(k', tau) with k' >= 18 - n). A packing's exact wide count w also puts it in
N(17 - w, tau). Everything else is 'not falsified within budget' (no implication).

Usage: python tools/status_table.py > status_table.json
"""
import json
from fractions import Fraction as F
from pathlib import Path

W = F(2289, 2000)
M = F(5479, 5000)
V = F(11689, 2500)
names = {W: 'W=2289/2000', M: 'M=5479/5000'}

rows = []
for p in sorted(Path('exact').glob('*.summary.json')):
    s = json.loads(p.read_text())
    if s.get('geometry') != 'PASS' or not s['class_check_exact']['all_designated_width_le_tau']:
        continue
    L = F(s['L'])
    rows.append({'file': p.as_posix(), 'L': L, 'tau': F(s['tau']), 'n_designated': s['n_designated'],
                 'wide_W': s['wide_counts_exact']['width_gt_W_2289_2000'], 'wide_M': s['wide_counts_exact']['width_gt_M_5479_5000'],
                 'cmpU': s['comparison_to_reference_U'], 'le_V': L <= V})

best = {}
for tau, key in ((W, 'wide_W'), (M, 'wide_M')):
    for n in range(10, 18):
        cands = [r for r in rows if 17 - r[key] >= n]   # exact wide count <= 17 - n  => member of N(n, tau)
        if cands:
            b = min(cands, key=lambda r: r['L'])
            best[(names[tau], n)] = b

out = {'definition': __doc__.strip().splitlines()[0], 'V': str(V), 'classes': [], 'targets': []}
for (tn, n), b in sorted(best.items()):
    out['classes'].append({'tau': tn, 'n': n, 'best_exact_L': str(b['L']), 'best_exact_L_float': float(b['L']),
                           'compare_U': b['cmpU'], 'L_le_V': b['le_V'], 'file': b['file'],
                           'membership': 'exact wide count %d <= %d' % (b['wide_W'] if tn.startswith('W') else b['wide_M'], 17 - n)})
for tn in (names[W], names[M]):
    for k in range(1, 9):
        n = 18 - k
        b = best.get((tn, n))
        status = 'EXACT OBSTRUCTION' if (b and b['le_V']) else 'not falsified within budget (no implication)'
        out['targets'].append({'tau': tn, 'k': k, 'class': 'N(%d)' % n, 'status': status,
                               'witness': b['file'] if (b and b['le_V']) else None,
                               'best_known_class_L_in_this_worker': float(b['L']) if b else None})
print(json.dumps(out, indent=1))
