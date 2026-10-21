#!/usr/bin/env python3
"""Independent structural LaTeX checker (closure-v2-check; not derived from check_v2.py).
No TeX engine is available: this is a structural check, not a compilation.
Usage: python3 tex_struct.py FILE [FILE...]
Checks: comment stripping; verbatim skipping; brace balance (with line of each unmatched);
[ ] balance inside optional arguments of \\begin{env}[..] and \\item[..], \\section[..];
environment begin/end nesting; inline $ and \\[ \\] math balance per paragraph;
bare _ ^ & # outside math / \\path / \\url / verbatim / tabular(&);
labels unique, every \\ref/\\eqref target defined.
Prints a summary per file; exit code 1 on any error.
"""
import re, sys

VERB_ENVS = {'verbatim', 'Verbatim', 'lstlisting'}
MATH_ENVS = {'equation', 'equation*', 'align', 'align*', 'gather', 'gather*', 'multline', 'multline*', 'displaymath', 'eqnarray', 'eqnarray*'}
TAB_ENVS = {'tabular', 'tabular*', 'array', 'align', 'align*', 'aligned', 'cases', 'pmatrix', 'bmatrix', 'matrix', 'eqnarray', 'eqnarray*', 'split'}

def strip_comment(line):
    out = []
    i = 0
    while i < len(line):
        c = line[i]
        if c == '\\' and i + 1 < len(line):
            out.append(line[i:i+2]); i += 2; continue
        if c == '%':
            break
        out.append(c); i += 1
    return ''.join(out)

def check(path):
    errs = []
    raw = open(path, encoding='utf-8').read().split('\n')
    # verbatim removal (keep line count)
    lines = []
    in_verb = None
    verb_count = 0
    for ln, l in enumerate(raw, 1):
        if in_verb:
            if re.search(r'\\end\{' + re.escape(in_verb) + r'\}', l):
                in_verb = None
                lines.append((ln, ''))
            else:
                lines.append((ln, ''))
            continue
        m = re.search(r'\\begin\{(' + '|'.join(VERB_ENVS) + r')\}', l)
        if m:
            in_verb = m.group(1); verb_count += 1
            lines.append((ln, strip_comment(l[:m.start()])))
            continue
        lines.append((ln, strip_comment(l)))
    if in_verb:
        errs.append('unterminated verbatim')
    # tokenise into a char stream with line numbers
    text = []
    for ln, l in lines:
        for ch in l:
            text.append((ch, ln))
        text.append(('\n', ln))
    s = ''.join(c for c, _ in text)
    lnof = [ln for _, ln in text]
    # 1 brace balance
    stack = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            i += 2; continue
        if c == '{':
            stack.append(i)
        elif c == '}':
            if not stack:
                errs.append(f'unmatched }} at line {lnof[i]}')
            else:
                stack.pop()
        i += 1
    for p in stack:
        errs.append(f'unmatched {{ at line {lnof[p]}')
    # 2 \path{...}/\url{...} spans (treated as opaque)
    opaque = []
    for m in re.finditer(r'\\(path|url|nolinkurl)\{', s):
        d = 1; j = m.end()
        while j < len(s) and d:
            if s[j] == '{': d += 1
            elif s[j] == '}': d -= 1
            j += 1
        opaque.append((m.start(), j))
    def in_opaque(k):
        return any(a <= k < b for a, b in opaque)
    # 3 optional arguments: \begin{env}[ ... ] , \item[ ... ], \section[ ... ]
    optcount = 0
    for m in re.finditer(r'(\\begin\{[A-Za-z*]+\}|\\item|\\(?:sub)*section\*?|\\caption|\\\\)\s*\[', s):
        head = m.group(1)
        if head == '\\\\':
            # \\[len] is an optional length after a line break: flag if content not a length
            j = m.end(); k = s.find(']', j)
            content = s[j:k]
            if not re.fullmatch(r'\s*-?[0-9.]+\s*(pt|em|ex|cm|mm|in|bp)\s*', content):
                errs.append(f'"\\\\[" at line {lnof[m.start()]} followed by non-length {content[:30]!r} (use \\\\ \\relax or {{[}})')
            continue
        if head.startswith('\\begin') and head[7:-1] in ('tabular', 'tabular*', 'center', 'itemize', 'enumerate', 'array'):
            if head[7:-1] not in ('itemize', 'enumerate'):
                continue
        optcount += 1
        j = m.end(); depth = 0; bdepth = 0
        while j < len(s):
            c = s[j]
            if c == '\\': j += 2; continue
            if c == '{': depth += 1
            elif c == '}': depth -= 1
            elif c == '[' and depth == 0: bdepth += 1
            elif c == ']' and depth == 0:
                if bdepth == 0: break
                bdepth -= 1
            j += 1
        arg = s[m.end():j]
        # LaTeX ends the optional arg at the first ] at brace depth 0 regardless of '[' count
        k = m.end(); depth = 0; first = None
        while k < len(s):
            c = s[k]
            if c == '\\': k += 2; continue
            if c == '{': depth += 1
            elif c == '}': depth -= 1
            elif c == ']' and depth == 0: first = k; break
            k += 1
        if first != j:
            errs.append(f'optional argument at line {lnof[m.start()]} contains an unbraced [ ]: LaTeX ends it at {s[m.end():first+1][:60]!r}')
        if '\n\n' in arg:
            errs.append(f'optional argument at line {lnof[m.start()]} spans a paragraph break')
    # 4 environments
    envstack = []
    envs = {}
    for m in re.finditer(r'\\(begin|end)\{([^}]*)\}', s):
        kind, name = m.groups()
        if kind == 'begin':
            envstack.append((name, lnof[m.start()]))
            envs[name] = envs.get(name, 0) + 1
        else:
            if not envstack:
                errs.append(f'\\end{{{name}}} at line {lnof[m.start()]} without begin')
            elif envstack[-1][0] != name:
                errs.append(f'\\end{{{name}}} at line {lnof[m.start()]} closes \\begin{{{envstack[-1][0]}}} of line {envstack[-1][1]}')
                envstack.pop()
            else:
                envstack.pop()
    for name, l in envstack:
        errs.append(f'\\begin{{{name}}} at line {l} not closed')
    # 5 math balance and bare specials; track math/tabular state
    docstart = s.find('\\begin{document}')
    mathmode = None  # None, '$', '$$', '\\[', '\\(', or env name
    tabdepth = 0
    envmath = []
    i = 0
    dollar_open_line = None
    bare = []
    while i < len(s):
        c = s[i]
        if in_opaque(i):
            i += 1; continue
        if c == '\\':
            two = s[i:i+2]
            m = re.match(r'\\(begin|end)\{([^}]*)\}', s[i:])
            if m:
                kind, name = m.groups()
                if name in MATH_ENVS:
                    if kind == 'begin':
                        if mathmode: errs.append(f'math env {name} inside math at line {lnof[i]}')
                        mathmode = name
                    else:
                        if mathmode != name: errs.append(f'\\end{{{name}}} at line {lnof[i]} while math={mathmode}')
                        mathmode = None
                if name in TAB_ENVS:
                    tabdepth += 1 if kind == 'begin' else -1
                i += m.end(); continue
            if two == '\\[':
                if mathmode: errs.append(f'\\[ inside math ({mathmode}) at line {lnof[i]}')
                mathmode = '\\['; dollar_open_line = lnof[i]; i += 2; continue
            if two == '\\]':
                if mathmode != '\\[': errs.append(f'\\] without \\[ at line {lnof[i]}')
                mathmode = None; i += 2; continue
            if two == '\\(':
                mathmode = '\\('; i += 2; continue
            if two == '\\)':
                if mathmode != '\\(': errs.append(f'\\) mismatch at line {lnof[i]}')
                mathmode = None; i += 2; continue
            # skip control word
            m2 = re.match(r'\\([A-Za-z]+|.)', s[i:])
            i += m2.end(); continue
        if c == '$':
            if s[i:i+2] == '$$':
                if mathmode == '$$': mathmode = None
                elif mathmode is None: mathmode = '$$'; dollar_open_line = lnof[i]
                else: errs.append(f'$$ inside {mathmode} at line {lnof[i]}')
                i += 2; continue
            if mathmode == '$': mathmode = None
            elif mathmode is None: mathmode = '$'; dollar_open_line = lnof[i]
            else: errs.append(f'$ inside {mathmode} at line {lnof[i]}')
            i += 1; continue
        if c == '\n' and s[i+1:i+2] == '\n' and mathmode in ('$', '$$', '\\[', '\\('):
            errs.append(f'paragraph break inside {mathmode} math opened at line {dollar_open_line}')
            mathmode = None
        if mathmode is None and i > docstart:
            if c in '_^':
                bare.append(f'bare {c} in text at line {lnof[i]}')
            elif c == '#':
                bare.append(f'bare # at line {lnof[i]}')
            elif c == '&' and tabdepth <= 0:
                bare.append(f'bare & outside alignment at line {lnof[i]}')
        i += 1
    if mathmode:
        errs.append(f'math {mathmode} not closed (opened line {dollar_open_line})')
    errs.extend(bare)
    # 6 labels / refs
    labels = {}
    for m in re.finditer(r'\\label\{([^}]*)\}', s):
        labels.setdefault(m.group(1), []).append(lnof[m.start()])
    for k, v in labels.items():
        if len(v) > 1: errs.append(f'duplicate label {k} at lines {v}')
    refs = set()
    for m in re.finditer(r'\\(?:ref|eqref|pageref|autoref|cref)\{([^}]*)\}', s):
        for r in m.group(1).split(','):
            refs.add(r.strip())
            if r.strip() not in labels:
                errs.append(f'undefined ref {r} at line {lnof[m.start()]}')
    unused = sorted(set(labels) - refs)
    return errs, dict(lines=len(raw), labels=len(labels), refs=len(refs), envs=sum(envs.values()),
                      optional_args=optcount, verbatim_blocks=verb_count, unreferenced_labels=len(unused))

if __name__ == '__main__':
    bad = False
    for p in sys.argv[1:]:
        errs, info = check(p)
        print(p.split('/')[-1], info)
        for e in errs[:40]:
            print('  ERROR', e)
        print('  ', 'STRUCT OK' if not errs else f'STRUCT FAIL ({len(errs)} errors)')
        bad |= bool(errs)
    sys.exit(1 if bad else 0)
