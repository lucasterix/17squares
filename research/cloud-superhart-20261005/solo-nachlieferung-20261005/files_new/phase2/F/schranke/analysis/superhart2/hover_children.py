"""Kinder knapp gescheiterter Knoten (Lücke des Elternknotens am Ende in [-0.01, +0.005]): wie schließen sie?  Nur lesend.
usage: hover_children.py TREE.json"""
import sys, json
from collections import Counter
t = json.load(open(sys.argv[1])); n = t['nodes']
c = Counter(); rows = []
for k, v in n.items():
    if v['status'] != 'split' or not v.get('steps'):
        continue
    g = v['steps'][-1].get('gap')
    if g is None or not (-0.01 <= g <= 0.005):
        continue
    for ch in v.get('children') or []:
        cv = n.get(ch, {})
        st = cv.get('status'); tag = cv.get('final_tag') or ''
        key = 'zu I0' if st == 'excluded' and tag == 'I0' else ('zu Runde' if st == 'excluded' else st)
        c[key] += 1
    rows.append((k, round(g, 4), v.get('why'), [n.get(ch, {}).get('status', '?')[:3] for ch in v.get('children') or []]))
print(dict(c))
for r in rows[-15:]:
    print(r)
