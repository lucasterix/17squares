"""Structural LaTeX check of archive/legacy_workspace/SOLUTION.tex (no TeX engine exists here).

ff1-manuscript-audit.  Checks, for the whole file and separately for lines 708-1491:
  * \\begin{X}/\\end{X} nesting (stack), unknown environments vs. declared theorem styles;
  * labels: duplicates; \\ref/\\eqref/\\pageref targets that are undefined;
  * brace balance {} per file (ignoring escaped \\{ \\} and comments);
  * display-math \\[ \\] balance and inline $ parity per paragraph (text after % removed);
  * \\ref inside lines 708-1491 whose target is defined outside that range (listed, not an error).
This is NOT a compilation: it cannot detect macro-level or font errors.
"""
import re
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.normpath(os.path.join(HERE, *(['..'] * 5), 'archive', 'legacy_workspace', 'SOLUTION.tex'))
lines = open(PATH, encoding='utf-8').read().split('\n')


def strip_comment(l):
    out, i = [], 0
    while i < len(l):
        if l[i] == '\\' and i + 1 < len(l):
            out.append(l[i:i + 2]); i += 2; continue
        if l[i] == '%':
            break
        out.append(l[i]); i += 1
    return ''.join(out)


clean = [strip_comment(l) for l in lines]
problems = []
KNOWN_ENVS = {'document', 'abstract', 'itemize', 'enumerate', 'description', 'proof', 'equation', 'equation*',
              'align', 'align*', 'aligned', 'gather', 'gather*', 'multline', 'split', 'cases', 'pmatrix',
              'bmatrix', 'matrix', 'array', 'tabular', 'longtable', 'tikzpicture', 'center', 'quote',
              'verbatim', 'figure', 'table', 'flushleft', 'small', 'minipage', 'eqnarray', 'thebibliography',
              'smallmatrix', 'alignat', 'alignat*', 'dcases', 'scope'}
newthm = set(re.findall(r'\\newtheorem\{(\w+)\}', '\n'.join(clean)))
envs = KNOWN_ENVS | newthm

stack = []
for n, l in enumerate(clean, 1):
    for m in re.finditer(r'\\(begin|end)\{([^}]*)\}', l):
        kind, name = m.groups()
        if kind == 'begin':
            if name not in envs:
                problems.append('line %d: unknown environment %s' % (n, name))
            stack.append((name, n))
        else:
            if not stack:
                problems.append('line %d: \\end{%s} with empty stack' % (n, name))
            elif stack[-1][0] != name:
                problems.append('line %d: \\end{%s} closes \\begin{%s} from line %d' % (n, name, stack[-1][0], stack[-1][1]))
                stack.pop()
            else:
                stack.pop()
for name, n in stack:
    problems.append('unclosed \\begin{%s} at line %d' % (name, n))

labels = {}
for n, l in enumerate(clean, 1):
    for m in re.finditer(r'\\label\{([^}]*)\}', l):
        labels.setdefault(m.group(1), []).append(n)
for k, v in labels.items():
    if len(v) > 1:
        problems.append('duplicate label %s at lines %s' % (k, v))

refs = []
for n, l in enumerate(clean, 1):
    for m in re.finditer(r'\\(?:ref|eqref|pageref|autoref|cref)\{([^}]*)\}', l):
        for key in m.group(1).split(','):
            refs.append((n, key.strip()))
for n, key in refs:
    if key not in labels:
        problems.append('line %d: reference to undefined label %s' % (n, key))

text = '\n'.join(clean)
t2 = text.replace('\\{', '').replace('\\}', '')
depth, minimum = 0, 0
for ch in t2:
    depth += (ch == '{') - (ch == '}')
    minimum = min(minimum, depth)
if depth != 0 or minimum < 0:
    problems.append('brace imbalance: final depth %d, minimum %d' % (depth, minimum))

# display math and inline $ parity by paragraph
para, start = [], 1
dm_open = None
for n, l in enumerate(clean + [''], 1):
    for m in re.finditer(r'(?<!\\)\\\[|(?<!\\)\\\]', l):
        if m.group(0) == '\\[':
            if dm_open:
                problems.append('line %d: \\[ while \\[ from line %d is open' % (n, dm_open))
            dm_open = n
        else:
            if not dm_open:
                problems.append('line %d: \\] without \\[' % n)
            dm_open = None
    if l.strip() == '':
        chunk = '\n'.join(para).replace('\\$', '')
        if chunk.count('$') % 2:
            problems.append('odd number of $ in paragraph starting line %d' % start)
        para, start = [], n + 1
    else:
        para.append(l)

# section 708-1491: references pointing outside
lo, hi = 708, 1491
inner = [(n, k) for n, k in refs if lo <= n <= hi]
outside = sorted({(k, labels[k][0]) for n, k in inner if k in labels and not (lo <= labels[k][0] <= hi)})
forward = sorted({(n, k, labels[k][0]) for n, k in inner if k in labels and labels[k][0] > n})
unused_in_range = sorted(k for k, v in labels.items() if lo <= v[0] <= hi and not any(r == k for _, r in refs))

print('file: %s (%d lines)' % (os.path.relpath(PATH, os.getcwd()), len(lines)))
print('labels: %d, references: %d (%d in lines %d-%d)' % (len(labels), len(refs), len(inner), lo, hi))
print('references in %d-%d to labels defined outside the range: %s' % (lo, hi, outside))
print('forward references in %d-%d (line, label, defined at): %s' % (lo, hi, forward))
print('labels defined in %d-%d but never referenced: %s' % (lo, hi, unused_in_range))
print('problems (%d):' % len(problems))
for p in problems:
    print('   ' + p)
print('STRUCTURE: %s' % ('CLEAN' if not problems else 'ISSUES'))
sys.exit(0 if not problems else 1)
