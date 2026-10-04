"""Demotion curves (floats, discovery only): best side per demoted set in a demotion sub-batch.

Usage: python tools/demotion_table.py campaigns/CID/SUB [more SUB dirs] > out.json
For each start record of a `--family seed --demoteSets ...` run, groups by the demoted set and reports
the best L (after SLP when run), the wide counts and the cap-active squares of the best record.
"""
import json
import sys
from pathlib import Path

out = {}
for d in sys.argv[1:]:
    d = Path(d)
    summ = json.loads((d / 'summary.json').read_text()) if (d / 'summary.json').exists() else {}
    rows = {}
    for line in open(d / 'starts.jsonl'):
        r = json.loads(line)
        key = ','.join(map(str, r['meta'].get('demoted', [])))
        cur = rows.get(key)
        if r.get('ok') and (cur is None or cur['L'] is None or r['L_best'] < cur['L']):
            ci = r.get('class_info_slp') or r.get('class_info')
            rows[key] = {'L': r['L_best'], 'start': r['start'], 'wide_W': ci['wide_count_W'], 'wide_M': ci['wide_count_M'],
                         'cap_active': ci['cap_active'], 'n_designated': ci['n_designated']}
        elif cur is None:
            rows[key] = {'L': None, 'start': r['start']}
    out[d.as_posix()] = {'seedcfg': summ.get('seedcfg'), 'tau': summ.get('tau'),
                         'rows': dict(sorted(rows.items(), key=lambda kv: (kv[1]['L'] is None, kv[1]['L'] or 0)))}
print(json.dumps(out, indent=1))
