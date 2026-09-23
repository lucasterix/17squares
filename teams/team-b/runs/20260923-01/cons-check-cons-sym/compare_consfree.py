"""Own recount of the cons-sym vs cons-free L-class claims (float, discovery level).
python compare_consfree.py -> out/compare_consfree.json"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
cf = json.loads((HERE / '../cons-free/pool/pool_all.json').read_text(encoding='utf-8'))
sp = json.loads((HERE / '../cons-sym/pool/pool.json').read_text(encoding='utf-8'))['entries']
def classes(vals, gap):
    out = []
    for x in sorted(vals):
        if not out or x - out[-1] > gap:
            out.append(x)
    return out
CF = classes([float(c['L_repaired_numeric']) for c in cf['clusters']], 1e-8)
CFfam = {f['id']: float(f['best_L']) for f in cf['structure_families']}
S = classes([float(e['L']) for e in sp if float(e['L']) < 4.70], 1e-7)
tol = 1e-8
res = {
 'cons_free_clusters': len(cf['clusters']),
 'cons_free_L_classes_below_4.70': [round(x, 12) for x in CF if x < 4.70],
 'cons_free_family_L': {k: round(v, 12) for k, v in CFfam.items()},
 'cons_sym_L_classes_below_4.70': len(S),
 'cons_sym_lowest_8': [round(x, 12) for x in S[:8]],
 'cons_free_classes_found_in_cons_sym': sum(1 for x in CF if x < 4.70 and any(abs(x - y) < tol for y in S)),
 'cons_sym_classes_not_in_cons_free': sum(1 for y in S if not any(abs(x - y) < tol for x in CF)),
 'cons_sym_classes_in_(4.6817,4.70)_not_in_cons_free': sum(1 for y in S if 4.6817 < y and not any(abs(x - y) < tol for x in CF)),
 'S007_L_4.681689518562_in_cons_free': any(abs(x - 4.681689518562) < tol for x in CF),
 'which_of_lowest_6_in_cons_free': [any(abs(x - y) < tol for x in CF) for y in S[:6]],
}
with open(HERE / 'out/compare_consfree.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(res, f, indent=1)
print(json.dumps(res, indent=1))
