"""Fallliste (HUG_PHYSISCHES_BLATT_BEWEIS.md §3e) eines gebundenen Hug-Knotens als JSON-Zeilen {tag, counts}.
usage: hug_cases.py TREE.json NODE TAGPREFIX"""
import json, sys, itertools
t = json.load(open(sys.argv[1]))['nodes'][sys.argv[2]]; pre = sys.argv[3]
hug = [c for c in t['classes'] if c['name'].startswith('hug')][0]['name']
cap = (2, 2, 2, 3) if hug == 'hugL' else (2, 3, 2, 2)
mids = [c for c in t['classes'] if c['name'].startswith('mid')]
rows = [[v for v in itertools.product(*[range(c + 1) for c in cap]) if sum(v) == m['n']] for m in mids]
for combo in itertools.product(*rows):
    if all(sum(r[k] for r in combo) <= cap[k] for k in range(4)):
        tag = pre + '_' + '_'.join(''.join(map(str, r)) for r in combo)
        print(json.dumps(dict(tag=tag, counts={m['name']: list(r) for m, r in zip(mids, combo)})))
