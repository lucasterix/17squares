"""Dump the linearised active-constraint rows of E1 (fixed rows + disjunctive options) for rigidity.js.

Replay: python dump_rows.py  -> analysis/e1_rows.json   (floats; analysis only)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import e1_contacts, e1_firstorder

L, sq = e1_contacts.load_e1()
fixed_rows, fixed_names, disj, pairs, walls = e1_firstorder.build(L, sq)
out = {'fixed_rows': fixed_rows, 'fixed_names': fixed_names,
       'disjunctive': [{'pair': p, 'options': [{'names': m[3], 'rows': m[1], 'row_names': m[2]} for m in merged]} for p, merged, _ in disj]}
with open(os.path.join(HERE, 'analysis', 'e1_rows.json'), 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(out, fh)
print(len(fixed_rows), [len(d['options']) for d in out['disjunctive']])
