"""(a) post-hoc symmetry test of pool entries below 4.70 (own code, float);
(b) per-cell best L from B1/B1b summaries vs the producer's reply table.
python sym_and_cells.py -> out/sym_and_cells.json"""
import json, glob, os
from pathlib import Path
import e1_match as em
HERE = Path(__file__).resolve().parent
PROD = HERE.parent / 'cons-sym'
res = {}
pool = json.loads((PROD / 'pool/pool.json').read_text(encoding='utf-8'))['entries']
selfd = []
for e in pool:
    L = float(e['config']['L'])
    if L >= 4.70:
        continue
    A = [(float(r['x']), float(r['y']), float(r['theta'])) for r in e['config']['squares']]
    best = None
    for tag, m in em.sym_maps(L):
        if tag == (False, False, False):
            continue
        r = em.match([a for a in A], A, L) if False else None
        Am = [m(*a) for a in A]
        used, rows, ok = set(), [], True
        for (x, y, t) in Am:
            j = min(range(17), key=lambda k: (x - A[k][0]) ** 2 + (y - A[k][1]) ** 2)
            if j in used:
                ok = False
                break
            used.add(j)
            rows.append(((x - A[j][0]) ** 2 + (y - A[j][1]) ** 2) ** 0.5 + em.fold(t - A[j][2]))
        s = max(rows) if ok else float('inf')
        best = s if best is None else min(best, s)
    selfd.append((best, e['id']))
selfd.sort()
res['posthoc_symmetry'] = {'entries_below_4.70': len(selfd), 'min_self_distance_over_7_nontrivial_symmetries': selfd[0],
                           'n_with_self_distance_below_1e-6': sum(1 for d, _ in selfd if d < 1e-6)}
cells = {}
for f in glob.glob(str(PROD / 'runs/B1*-sym/p*/summary.json')):
    s = json.loads(Path(f).read_text(encoding='utf-8'))
    for c, v in s['per_cell'].items():
        if v['best_L'] is not None and (c not in cells or v['best_L'] < cells[c]):
            cells[c] = v['best_L']
reply = {'C2_c8': 4.70711, 'C4_c4': 4.70711, 'D1m_k1': 4.70711, 'D1m_k3': 4.68039, 'D1d_k1': 4.82843, 'D1d_k3': 4.70711,
         'D1d_k5': 4.70711, 'D2m_00': 4.70711, 'D2m_11': 4.91421, 'D2d_00': 5.0, 'D2d_11': 4.91421, 'D2d_20': 4.94975,
         'D2d_22': 4.70711, 'D4_002': 5.65685, 'D4_021': 4.70711, 'D4_111': 4.91421}
res['cells'] = {c: {'summary_best': cells.get(c), 'reply': reply[c], 'match_5dp': cells.get(c) is not None and abs(cells[c] - reply[c]) < 5e-6}
                for c in reply}
res['n_cells_in_summaries'] = len(cells)
with open(HERE / 'out/sym_and_cells.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(res, f, indent=1)
print(json.dumps(res['posthoc_symmetry']), res['n_cells_in_summaries'], [c for c, v in res['cells'].items() if not v['match_5dp']])
