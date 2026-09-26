#!/usr/bin/env python3
"""Assemble local_e1_v2.tex from src/part*.tex, inlining every \\input{gen/...} so that the result is one
self-contained .tex file."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
parts = [open(os.path.join(ROOT, 'src', f'part{i}.tex')).read() for i in range(1, 6)]
txt = '\n'.join(parts)
def inline(m):
    p = os.path.join(ROOT, m.group(1) + ('' if m.group(1).endswith('.tex') else '.tex'))
    return open(p).read().rstrip('\n')
txt2 = re.sub(r'\\input\{(gen/[^}]+)\}', inline, txt)
import json
hc = json.load(open(os.path.join(ROOT, 'hashcheck.json')))
c = hc['counts']
mb = round(sum(r.get('bytes', 0) for r in hc['rows']) / 1e6)
for k, v in {'HC_CITED': c['cited'], 'HC_REHASHED': c['rehashed'], 'HC_MATCH': c['match'], 'HC_MISMATCH': c['mismatch'],
             'HC_MISSING': c['missing'], 'HC_NOTIN': c['not_in_manifest'], 'HC_MB': mb}.items():
    txt2 = txt2.replace('@@' + k + '@@', str(v))
assert '@@' not in txt2
assert '\\input{' not in txt2
open(os.path.join(ROOT, 'local_e1_v2.tex'), 'w').write(txt2)
print('written', len(txt2.splitlines()), 'lines')
