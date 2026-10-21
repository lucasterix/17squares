"""Structural LaTeX check of ADJACENT_CHORD_THEOREM.tex @ 4973931 (no TeX engine available).

Checks: environment nesting, brace balance (ignoring \\{ \\}), \\[ \\] pairing,
inline $ parity, every \\ref/\\eqref target defined, table/array cell counts.
This is NOT compilation.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/mp-audit-analytic/tex_structure_check.py
Expected last line: TEX_STRUCTURE PASS
"""
from pathlib import Path
import json, re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
src = (ROOT / 'research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex').read_text()
body = re.sub(r'(?<!\\)%.*', '', src)
res = {}
stack, env_ok = [], True
for m in re.finditer(r'\\(begin|end)\{([^}]*)\}', body):
    if m.group(1) == 'begin':
        stack.append(m.group(2))
    elif not stack or stack.pop() != m.group(2):
        env_ok = False
res['environments_nested'] = env_ok and not stack
nb = re.sub(r'\\[{}]', '', body)
depth, brace_ok = 0, True
for ch in nb:
    depth += (ch == '{') - (ch == '}')
    brace_ok &= depth >= 0
res['braces_balanced'] = brace_ok and depth == 0
res['display_math_paired'] = body.count('\\[') == body.count('\\]')
res['inline_dollar_even'] = body.replace('\\$', '').count('$') % 2 == 0
labels = set(re.findall(r'\\label\{([^}]*)\}', body))
refs = set(re.findall(r'\\(?:eq)?ref\{([^}]*)\}', body))
res['undefined_refs'] = sorted(refs - labels)
res['unreferenced_labels'] = sorted(labels - refs)
# tabular {c c c c}: 4 cells per row; array {c|rrrrrr}: 7 cells per row
tab = re.search(r'\\begin\{tabular\}\{c c c c\}(.*?)\\end\{tabular\}', body, re.S).group(1)
tab_rows = [r for r in re.split(r'\\\\', tab) if '&' in r]
res['tabular_rows_4_cells'] = all(r.count('&') == 3 for r in tab_rows) and len(tab_rows) == 5
arr = re.search(r'\\begin\{array\}\{c\|rrrrrr\}(.*?)\\end\{array\}', body, re.S).group(1)
arr_rows = [r for r in re.split(r'\\\\', arr) if '&' in r]
res['array_rows_7_cells'] = all(r.count('&') == 6 for r in arr_rows) and len(arr_rows) == 5
res['no_tex_engine'] = 'compilation not performed'
passed = (res['environments_nested'] and res['braces_balanced'] and res['display_math_paired']
          and res['inline_dollar_even'] and not res['undefined_refs']
          and res['tabular_rows_4_cells'] and res['array_rows_7_cells'])
res['status'] = 'PASS' if passed else 'FAIL'
(HERE / 'tex_structure_check.json').write_text(json.dumps(res, indent=1) + '\n')
print(res)
print('TEX_STRUCTURE', res['status'])
