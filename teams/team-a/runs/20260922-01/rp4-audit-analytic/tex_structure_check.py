#!/opt/homebrew/bin/python3
"""Structural LaTeX sanity check of CHORD_CORE_THEOREM.tex (no TeX engine is
installed on this machine, so this is NOT a compilation): balanced
\\begin/\\end environments, brace balance, math-mode $ balance per paragraph,
labels defined once, every \\ref/\\eqref target defined, array row/column
counts against the column spec, and \\\\ at row ends.
Replay: /opt/homebrew/bin/python3 tex_structure_check.py
"""
import re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, '..', '..', '..', '..', '..', 'research', 'master',
                   'reflected-probes-20260922', 'CHORD_CORE_THEOREM.tex')
src = open(TEX).read()
problems = []
# strip comments
lines = [re.sub(r'(?<!\\)%.*', '', l) for l in src.splitlines()]
text = '\n'.join(lines)
# environments
stack = []
for m in re.finditer(r'\\(begin|end)\{([a-zA-Z*]+)\}', text):
    kind, env = m.group(1), m.group(2)
    if kind == 'begin': stack.append((env, m.start()))
    else:
        if not stack or stack[-1][0] != env:
            problems.append(f'unbalanced \\end{{{env}}} at char {m.start()} (stack {[s[0] for s in stack]})')
        else: stack.pop()
if stack: problems.append(f'unclosed environments: {[s[0] for s in stack]}')
# braces
depth = 0
for i, ch in enumerate(text):
    if ch == '{' and (i == 0 or text[i-1] != '\\'): depth += 1
    elif ch == '}' and (i == 0 or text[i-1] != '\\'): depth -= 1
    if depth < 0: problems.append(f'negative brace depth at char {i}'); break
if depth != 0: problems.append(f'brace depth at end = {depth}')
# labels and refs
labels = re.findall(r'\\label\{([^}]*)\}', text)
dups = {l for l in labels if labels.count(l) > 1}
if dups: problems.append(f'duplicate labels: {dups}')
refs = re.findall(r'\\(?:eq)?ref\{([^}]*)\}', text)
missing = sorted({r for r in refs if r not in labels})
if missing: problems.append(f'undefined refs: {missing}')
unused = sorted(set(labels) - set(refs))
# $ balance per paragraph (inline math), ignoring \[ \] display blocks
body = text.split('\\begin{document}')[1]
body_nodisp = re.sub(r'\\\[.*?\\\]', ' DISPLAY ', body, flags=re.S)
body_nodisp = re.sub(r'\\begin\{(align\*?|equation|gather)\}.*?\\end\{\1\}', ' DISPLAY ', body_nodisp, flags=re.S)
for pi, para in enumerate(re.split(r'\n\s*\n', body_nodisp)):
    n = len(re.findall(r'(?<!\\)\$', para))
    if n % 2: problems.append(f'odd number of $ in paragraph {pi}: {para[:60]!r}')
# arrays: column count vs spec
narr = 0
for m in re.finditer(r'\\begin\{array\}\{([^}]*)\}(.*?)\\end\{array\}', text, flags=re.S):
    narr += 1
    spec = re.sub(r'[|@{}\s]', '', m.group(1)); ncol = len(spec)
    rows = [r.strip() for r in re.split(r'\\\\', m.group(2)) if r.strip() and r.strip() != '\\hline']
    for r in rows:
        r2 = r.replace('\\hline', '').strip()
        if not r2: continue
        cells = r2.split('&')
        if len(cells) != ncol:
            problems.append(f'array {narr}: row has {len(cells)} cells, spec {ncol}: {r2[:50]!r}')
# amsmath align environments: & count sanity (each line has one & at most for alignment pairs)
for m in re.finditer(r'\\begin\{align\}(.*?)\\end\{align\}', text, flags=re.S):
    for row in m.group(1).split('\\\\'):
        if row.count('&') % 2 == 1 and row.count('&') > 1:
            problems.append(f'align row with odd & count > 1: {row.strip()[:50]!r}')
envs = sorted(set(re.findall(r'\\begin\{([a-zA-Z*]+)\}', text)))
print('file:', os.path.relpath(TEX, os.getcwd()))
print('environments used:', envs)
print('labels:', labels)
print('refs used:', sorted(set(refs)))
print('labels never referenced:', unused)
print('arrays found:', narr)
print('NOTE: no TeX engine is installed; this is a structural check only, not a compilation.')
if problems:
    print('PROBLEMS:'); [print(' -', p) for p in problems]; sys.exit(1)
print('STRUCTURE OK (balanced environments/braces/$, all refs defined, array shapes consistent)')
