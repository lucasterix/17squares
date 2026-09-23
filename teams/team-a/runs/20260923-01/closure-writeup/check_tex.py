#!/opt/homebrew/bin/python3
"""check_tex.py -- structural check of FIFTEEN_CORE_CLOSURE.tex (no TeX engine available).

Own code, standard library only. It is NOT a compiler; it checks:
  T1 \\begin/\\end environments are properly nested and closed (verbatim bodies skipped);
  T2 braces balance outside verbatim, \\path{...} and comments (escaped \\{ \\} ignored);
  T3 inline math: $ delimiters balance within every paragraph; \\[ \\] and math environments balance;
  T4 every \\ref / \\eqref target has a \\label, labels are unique;
  T5 every control word is standard LaTeX / amsmath / amsthm / booktabs / url or defined in the preamble;
  T6 no unescaped _ ^ outside math, verbatim and \\path{}; no unescaped # ; & only inside tabular/align;
  T7 only ASCII characters;
  T8 \\documentclass ... \\begin{document} ... \\end{document} present once.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/closure-writeup/check_tex.py
Expected last line: CHECK TEX: ALL PASS
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'FIFTEEN_CORE_CLOSURE.tex')
src = open(PATH, encoding='utf-8').read()
ERR = []


def err(m):
    ERR.append(m)
    print('FAIL', m)


# T7
for i, line in enumerate(src.split('\n'), 1):
    for ch in line:
        if ord(ch) > 126 or (ord(ch) < 32 and ch != '\t'):
            err('T7 non-ASCII or control character on line %d: %r' % (i, ch))
            break

# strip comments (unescaped %) but keep line structure; remove verbatim bodies
lines = src.split('\n')
clean = []
in_verb = False
for i, line in enumerate(lines, 1):
    if in_verb:
        if '\\end{verbatim}' in line:
            in_verb = False
            clean.append(line[line.index('\\end{verbatim}'):])
        else:
            clean.append('')
        continue
    # remove comments
    out = []
    j = 0
    while j < len(line):
        c = line[j]
        if c == '\\' and j + 1 < len(line):
            out.append(line[j:j + 2])
            j += 2
            continue
        if c == '%':
            break
        out.append(c)
        j += 1
    l2 = ''.join(out)
    if '\\begin{verbatim}' in l2:
        in_verb = True
        l2 = l2[:l2.index('\\begin{verbatim}') + len('\\begin{verbatim}')]
    clean.append(l2)
text = '\n'.join(clean)

# T8
if text.count('\\documentclass') != 1 or text.count('\\begin{document}') != 1 or text.count('\\end{document}') != 1:
    err('T8 document skeleton')

# remove \path{...} and \url{...} contents (url package, verbatim-like)
def strip_paths(t):
    res = []
    k = 0
    while True:
        m = re.search(r'\\(path|url)\{', t[k:])
        if not m:
            res.append(t[k:])
            break
        a = k + m.start()
        b = t.index('}', k + m.end())
        inner = t[k + m.end():b]
        if '{' in inner:
            err('T2 brace inside \\path: %r' % inner)
        res.append(t[k:a] + '\\PATHARG')
        k = b + 1
    return ''.join(res)


text2 = strip_paths(text)

# T1 environments
stack = []
for m in re.finditer(r'\\(begin|end)\{([^}]*)\}', text2):
    kind, env = m.group(1), m.group(2)
    ln = text2[:m.start()].count('\n') + 1
    if kind == 'begin':
        stack.append((env, ln))
    else:
        if not stack:
            err('T1 \\end{%s} without begin (line %d)' % (env, ln))
        else:
            e0, l0 = stack.pop()
            if e0 != env:
                err('T1 \\begin{%s} (line %d) closed by \\end{%s} (line %d)' % (e0, l0, env, ln))
if stack:
    err('T1 unclosed environments: %s' % stack)

# T2 braces
depth = 0
k = 0
t = text2
while k < len(t):
    c = t[k]
    if c == '\\':
        k += 2
        continue
    if c == '{':
        depth += 1
    elif c == '}':
        depth -= 1
        if depth < 0:
            err('T2 unmatched } at line %d' % (t[:k].count('\n') + 1))
            depth = 0
    k += 1
if depth != 0:
    err('T2 unbalanced braces, final depth %d' % depth)

# T3 math delimiters per paragraph
MATHENV = {'equation', 'equation*', 'align', 'align*', 'gather', 'gather*', 'multline', 'multline*'}
body = text2[text2.index('\\begin{document}'):]
for p_i, para in enumerate(re.split(r'\n\s*\n', body)):
    q = para.replace('\\$', '')
    if q.count('$') % 2:
        ln = body[:body.index(para)].count('\n') + text2[:text2.index('\\begin{document}')].count('\n') + 1
        err('T3 odd number of $ in paragraph starting near line %d' % ln)
if body.count('\\[') != body.count('\\]'):
    err('T3 \\[ \\] mismatch')

# T4 refs/labels
labels = re.findall(r'\\label\{([^}]*)\}', text2)
dup = {x for x in labels if labels.count(x) > 1}
if dup:
    err('T4 duplicate labels %s' % dup)
for r in re.findall(r'\\(?:ref|eqref|pageref)\{([^}]*)\}', text2):
    if r not in labels:
        err('T4 undefined reference %s' % r)

# T5 control words
KNOWN = set('''documentclass usepackage newtheorem theoremstyle newcommand title author date begin end maketitle
section subsection subsubsection paragraph tableofcontents appendix label ref eqref emph textbf texttt textit
item noindent medskip smallskip bigskip small footnotesize scriptsize normalsize large Large
toprule midrule bottomrule hline path url TeX LaTeX operatorname mathcal mathbb mathrm frac tfrac dfrac sqrt
le ge ne leq geq lt gt in notin subset subseteq supseteq supset cup cap setminus bigcup bigcap sum prod int
infty pm mp cdot cdots dots ldots times div to mapsto leftrightarrow Rightarrow Leftarrow rightarrow
Leftrightarrow wedge vee neg forall exists varnothing emptyset partial nabla langle rangle lfloor rfloor
lceil rceil max min sup inf lim sin cos tan arctan log exp det dim ker deg gcd
alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi rho sigma
tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Phi Psi Omega
qquad quad textstyle displaystyle left right big Big bigg Bigg mid vert Vert
text mathbf boldsymbol hat bar tilde overline underline widehat widetilde
ell prime approx sim simeq equiv cong propto
centering center raggedright hfill vfill hspace vspace newline linebreak
PATHARG textsc textsf mathsf mathtt mbox hbox
bullet circ star ast dagger
dist relax S oplus
'''.split())
defined = set(re.findall(r'\\newcommand\{\\([A-Za-z]+)\}', text2))
defined |= {'intr', 'Fif', 'MMAX'}
for m in re.finditer(r'\\([A-Za-z]+)', text2):
    w = m.group(1)
    if w not in KNOWN and w not in defined:
        ln = text2[:m.start()].count('\n') + 1
        err('T5 unknown control word \\%s (line %d)' % (w, ln))

# T6 special characters outside math / verbatim / path
TABENV = {'tabular', 'align', 'align*', 'array', 'gather', 'gather*'}
envstack = []
in_math = False
disp = 0
k = 0
t = body
line_no = text2[:text2.index('\\begin{document}')].count('\n') + 1
while k < len(t):
    c = t[k]
    if c == '\n':
        line_no += 1
    if c == '\\':
        m = re.match(r'\\(begin|end)\{([^}]*)\}', t[k:])
        if m:
            if m.group(1) == 'begin':
                envstack.append(m.group(2))
            elif envstack:
                envstack.pop()
            k += m.end()
            continue
        if t[k:k + 2] in ('\\[', '\\('):
            disp += 1
        elif t[k:k + 2] in ('\\]', '\\)'):
            disp -= 1
        k += 2
        continue
    if c == '$':
        in_math = not in_math
    math = in_math or disp > 0 or any(e in MATHENV or e in TABENV and e != 'tabular' for e in envstack)
    if c in '_^' and not math:
        err('T6 %s outside math near line %d' % (c, line_no))
    if c == '#':
        err('T6 unescaped # near line %d' % line_no)
    if c == '&' and not any(e in TABENV for e in envstack):
        err('T6 & outside alignment near line %d' % line_no)
    k += 1

n_lines = src.count('\n')
print('lines %d, labels %d, refs %d, environments ok: %s' % (
    n_lines, len(labels), len(re.findall(r'\\ref\{', text2)), not any('T1' in e for e in ERR)))
print('CHECK TEX: ALL PASS' if not ERR else 'CHECK TEX: FAIL (%d)' % len(ERR))
sys.exit(0 if not ERR else 1)
