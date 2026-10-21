#!/usr/bin/env python3
"""closure-v2 structural checker for FIFTEEN_CORE_CLOSURE_v2.tex (no TeX engine exists here).

Structure only (this is NOT a compilation):
  S1 braces balance (outside comments and verbatim; \\{ \\} ignored), never negative;
  S2 environments: every \\begin has a matching \\end, properly nested;
  S3 optional arguments of \\begin{env}[...] and \\item[...]: closed on the same logical
     unit and containing no '[' or ']' at brace depth 0 (a nested ']' would end the
     argument early: finding D1);
  S4 labels unique, every \\ref target defined;
  S5 inline '$' count even in every paragraph (outside verbatim; \\$ ignored);
  S6 \\path{...} arguments brace-balanced and free of '%' and '#'.
Invariance checks against the pinned original (documentary repairs only):
  I1 the original's sha256 is the pin c3809c47...;
  I2 every theorem-like environment (theorem, lemma, corollary, proposition,
     definition, remark) of the original occurs byte-identically in v2, except
     lem:gaps, which may differ only by the D1 braces;
  I3 the constants block and every displayed/inline fraction \\tfrac{..}{..} and
     a/b of the original occur in v2;
  I4 the hash appendix's verbatim block is byte-identical.
Negative control: S3 must FAIL on the original (line 184), and pass on v2.
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/closure-v2/check_v2.py
Expected last line: CHECK V2: ALL PASS
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ORIG = os.path.join(ROOT, 'teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex')
V2 = os.path.join(HERE, 'FIFTEEN_CORE_CLOSURE_v2.tex')
PIN = 'c3809c47c0e6132703a7ef85ad97545e11f6d33435f47eea7eb64e686ef89b68'


def strip(text):
    """Return list of (lineno, line) with comments removed and verbatim lines blanked."""
    out = []
    inverb = False
    for n, line in enumerate(text.split('\n'), 1):
        if inverb:
            if r'\end{verbatim}' in line:
                inverb = False
                out.append((n, line[line.index(r'\end{verbatim}'):]))
                continue
            out.append((n, ''))
            continue
        if r'\begin{verbatim}' in line:
            inverb = True
            out.append((n, line[:line.index(r'\begin{verbatim}')] + r'\begin{verbatim}'))
            continue
        # remove comments (unescaped %)
        m = re.search(r'(?<!\\)%', line)
        if m:
            line = line[:m.start()]
        out.append((n, line))
    return out


def structural(text):
    errs = []
    lines = strip(text)
    body = '\n'.join(l for _, l in lines)
    # S1 braces
    depth = 0
    for n, l in lines:
        i = 0
        while i < len(l):
            c = l[i]
            if c == '\\':
                i += 2
                continue
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth < 0:
                    errs.append(f'S1 negative brace depth at line {n}')
                    depth = 0
            i += 1
    if depth != 0:
        errs.append(f'S1 unbalanced braces, final depth {depth}')
    # S2 environments
    stack = []
    for n, l in lines:
        for m in re.finditer(r'\\(begin|end)\{([^}]*)\}', l):
            kind, env = m.group(1), m.group(2)
            if kind == 'begin':
                stack.append((env, n))
            else:
                if not stack or stack[-1][0] != env:
                    errs.append(f'S2 \\end{{{env}}} at line {n} does not match {stack[-1] if stack else None}')
                else:
                    stack.pop()
    if stack:
        errs.append(f'S2 unclosed environments {stack}')
    # S3 optional arguments
    flat = body
    starts = [m.end() for m in re.finditer(r'\\begin\{[^}]*\}\[', flat)]
    starts += [m.end() for m in re.finditer(r'\\item\[', flat)]
    for st in starts:
        d = 0
        j = st
        bad = None
        while j < len(flat):
            c = flat[j]
            if c == '\\':
                j += 2
                continue
            if c == '{':
                d += 1
            elif c == '}':
                d -= 1
            elif c == '[' and d == 0:
                bad = j
            elif c == ']' and d == 0:
                break
            if c == '\n' and flat[j:j + 2] == '\n\n':
                bad = j
                break
            j += 1
        if bad is not None or j >= len(flat):
            ln = flat.count('\n', 0, st) + 1
            errs.append(f'S3 optional argument starting at line {ln} contains a bracket at brace depth 0 or is unclosed: '
                        + flat[st:st + 70].replace('\n', ' '))
    # S4 labels and refs
    labels = re.findall(r'\\label\{([^}]*)\}', body)
    dup = sorted({x for x in labels if labels.count(x) > 1})
    if dup:
        errs.append(f'S4 duplicate labels {dup}')
    refs = set(re.findall(r'\\(?:ref|eqref|pageref)\{([^}]*)\}', body))
    miss = sorted(refs - set(labels))
    if miss:
        errs.append(f'S4 undefined refs {miss}')
    # S5 dollars per paragraph
    for k, para in enumerate(re.split(r'\n\s*\n', body)):
        cnt = len(re.findall(r'(?<!\\)\$', para))
        if cnt % 2:
            errs.append(f'S5 odd $ count in paragraph starting: {para.strip()[:70]!r}')
    # S6 \path args
    for m in re.finditer(r'\\path\{', body):
        j = m.end()
        d = 1
        while j < len(body) and d:
            if body[j] == '{':
                d += 1
            elif body[j] == '}':
                d -= 1
            j += 1
        arg = body[m.end():j - 1]
        if d or '%' in arg or '#' in arg or '\n' in arg:
            errs.append(f'S6 bad \\path argument {arg[:60]!r}')
    return errs, {'labels': len(labels), 'refs': len(refs)}


def envs(text, names):
    out = {}
    for m in re.finditer(r'\\begin\{(' + '|'.join(names) + r')\}', text):
        env = m.group(1)
        end = text.index(r'\end{' + env + '}', m.end()) + len(r'\end{' + env + '}')
        blk = text[m.start():end]
        lab = re.search(r'\\label\{([^}]*)\}', blk)
        key = lab.group(1) if lab else f'{env}@{text.count(chr(10), 0, m.start()) + 1}'
        out[key] = blk
    return out


def main():
    res = {}
    fails = []
    ob = open(ORIG, 'rb').read()
    oh = hashlib.sha256(ob).hexdigest()
    res['I1_original_sha256'] = oh
    if oh != PIN:
        fails.append('I1 original sha256 differs from pin')
    o = ob.decode('utf-8')
    v = open(V2, encoding='utf-8').read()
    res['v2_sha256'] = hashlib.sha256(v.encode()).hexdigest()
    ve, vinfo = structural(v)
    oe, _ = structural(o)
    res['v2_structural_errors'] = ve
    res['v2_counts'] = vinfo
    res['original_structural_errors'] = oe
    if ve:
        fails.append('v2 structural errors')
    if not any(e.startswith('S3') and 'line 184' in e for e in oe):
        fails.append('negative control: S3 did not flag original line 184')
    if any(not (e.startswith('S3') and 'line 184' in e) for e in oe):
        fails.append('original has structural errors other than D1: ' + '; '.join(oe))
    # I2 theorem-like environments
    names = ['theorem', 'lemma', 'corollary', 'proposition', 'definition', 'remark']
    oenv = envs(o, names)
    venv = envs(v, names)
    changed = []
    for key, blk in oenv.items():
        if key == 'lem:gaps':
            fixed = blk.replace(r'repair $E\subset[0,L]$]', r'repair {$E\subset[0,L]$}]')
            if fixed not in v:
                changed.append(key)
        elif blk not in v:
            changed.append(key)
    res['I2_original_statements'] = len(oenv)
    res['I2_changed'] = changed
    res['I2_new_in_v2'] = sorted(k for k, blk in venv.items() if blk not in o
                                 and not (k == 'lem:gaps'))
    if changed:
        fails.append(f'I2 changed statements {changed}')
    # I3 constants and fractions
    cb = o[o.index(r'\noindent\textbf{Constants.}'):o.index(r'Here $\gamma+d=7071/5000$')]
    fr = set(re.findall(r'\\tfrac\{\d+\}\{\d+\}', o)) | set(re.findall(r'\b\d+/\d+\b', o))
    missing = sorted(x for x in fr if x not in v)
    res['I3_fractions_checked'] = len(fr)
    res['I3_missing'] = missing
    if cb not in v:
        fails.append('I3 constants block changed')
    if missing:
        fails.append(f'I3 fractions missing {missing}')
    # I4 appendix verbatim
    vb = o[o.index(r'\begin{verbatim}'):o.index(r'\end{verbatim}')]
    res['I4_appendix_verbatim_identical'] = vb in v
    if vb not in v:
        fails.append('I4 appendix verbatim changed')
    res['fails'] = fails
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'check_v2.json'), 'w') as fh:
        json.dump(res, fh, indent=1)
    print('original structural findings:', oe)
    print('v2 structural findings:', ve, vinfo)
    print('theorem-like environments in original:', len(oenv), 'changed:', changed,
          'new in v2:', res['I2_new_in_v2'])
    print('fractions checked:', len(fr), 'missing:', missing)
    print('CHECK V2: ' + ('ALL PASS' if not fails else 'FAIL ' + '; '.join(fails)))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
