"""tex_consistency_check.py -- (a) structural LaTeX check of CHORD_CORE_THEOREM.tex
(no TeX engine is installed: balanced environments, defined vs referenced labels,
brace balance per line-block); (b) EXACT comparison of every constant displayed
in the four tables of the .tex with the rationals in the two certificate JSONs
("Every terminating decimal in the table denotes the exact rational number
written").  Output: tex_consistency_check.json.
"""
from fractions import Fraction as F
from pathlib import Path
import json, re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SRC = ROOT / 'research' / 'master' / 'reflected-probes-20260922'
tex = (SRC / 'CHORD_CORE_THEOREM.tex').read_text()

out = {}
# (a) structure
begins = re.findall(r'\\begin\{([a-zA-Z*]+)\}', tex); ends = re.findall(r'\\end\{([a-zA-Z*]+)\}', tex)
from collections import Counter
out['environments_balanced'] = Counter(begins) == Counter(ends)
out['environment_counts'] = dict(Counter(begins))
labels = set(re.findall(r'\\label\{([^}]+)\}', tex)); refs = set(re.findall(r'\\(?:eq)?ref\{([^}]+)\}', tex))
out['labels'] = sorted(labels); out['undefined_refs'] = sorted(refs - labels); out['unreferenced_labels'] = sorted(labels - refs)
out['brace_balance'] = tex.count('{') - tex.count('}')
out['dollar_count_even'] = tex.count('$') % 2 == 0
out['begin_document_once'] = tex.count(r'\begin{document}') == 1 and tex.count(r'\end{document}') == 1

# (b) tables
def cell(x):
    x = x.strip().replace('\\text{ rad}', '').replace('\\text{rad}', '')
    return x
rows = {}
for line in tex.splitlines():
    m = re.match(r'\s*([CF]\d+)\s*&(.*?)(?:\\\\)?\s*$', line)
    if m:
        rows.setdefault(m.group(1), []).append([cell(c) for c in m.group(2).split('&')])
C = {r['name']: r for r in json.loads((SRC / 'chord_core_certificate.json').read_text())['certificates']}
Fj = {r['name']: r for r in json.loads((SRC / 'four_tilted_certificate.json').read_text())['certificates']}
mism = []; n_cmp = 0
def eq(name, field, tex_val, json_val):
    global n_cmp
    n_cmp += 1
    if F(tex_val) != F(json_val): mism.append((name, field, tex_val, json_val))
for name, tabs in rows.items():
    if name.startswith('C'):
        j = C[name]; t1, t2 = tabs
        d = t1[0]
        eq(name, 'delta', d if '/' in d else d, j['delta']); eq(name, 'beta', t1[1], j['beta_degrees'])
        eq(name, 'H', t1[2], j['H']); eq(name, 'window_width', t1[3], j['window_width'])
        for f, k in zip(('A', 'B', 'S', 'E', 'Z'), t2): eq(name, f, k, j[f])
    else:
        j = Fj[name]; t1, t2 = tabs
        eq(name, 'delta', t1[0], j['delta']); eq(name, 'beta', t1[1], j['beta_degrees'])
        eq(name, 'H', t1[2], j['H']); eq(name, 'S', t1[3], j['S']); eq(name, 'window_width', t1[4], j['phase_window_width'])
        for f, k in zip(('a', 'b', 'A_core_lower', 'E', 'ZH', 'ZR'), t2): eq(name, f, k, j[f])
out['table_rows_found'] = sorted(rows, key=lambda s: (s[0], int(s[1:])))
out['table_comparisons'] = n_cmp; out['table_mismatches'] = mism
out['tex_unit_note'] = 'delta column: C1/F1 written "1/64 rad", all others degrees; JSON delta_unit agrees'
out['delta_unit_agree'] = all((C[n]['delta_unit'] == ('rad' if n == 'C1' else 'deg')) for n in C) and \
                          all((Fj[n]['delta_unit'] == ('rad' if n == 'F1' else 'deg')) for n in Fj)
out['verdict'] = 'PASS' if (out['environments_balanced'] and not out['undefined_refs'] and out['brace_balance'] == 0
                            and out['dollar_count_even'] and not mism and len(rows) == 25 and out['delta_unit_agree']) else 'FAIL'
(HERE / 'tex_consistency_check.json').write_text(json.dumps(out, indent=1) + '\n')
print('environments balanced:', out['environments_balanced'], out['environment_counts'])
print('undefined refs:', out['undefined_refs'], ' unreferenced labels:', out['unreferenced_labels'], ' brace balance:', out['brace_balance'])
print('table rows:', len(rows), ' comparisons:', n_cmp, ' mismatches:', mism)
print('VERDICT', out['verdict'])
