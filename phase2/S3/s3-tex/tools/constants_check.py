#!/usr/bin/env python3
"""Cross-check every numeric constant of the hand-written parts of local_e1_v2.tex against the phase-1 sources.

For every numeric token (decimals, fractions, a*10^{b}, 10^{b}, 2^{b}, integers >= 2 digits) in src/part*.tex
the script searches a fixed list of source files for textual variants of the token and records up to three hits
(file:line). The generated/verbatim parts (gen/*.tex) are checked separately: they are regenerated from the sources
and must be byte-identical to what is inlined in local_e1_v2.tex; the E1 pose table is also compared number by
number with Table tab:squares of SOLUTION_20260922_2045.tex.
Output: ../constants_auto.json (all tokens with hits) -- CONSTANTS_CHECK.md is written by constants_report.py.
"""
import glob, json, os, re, sys, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..'))
WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
A = WS + '/phase1/A'
SOLUTION = ('/Users/lucas/Documents/ChatGPT/maths/17squares/archive/packing17_proof_7pc6f5x7/reviews/'
            'coord_snapshot_20260922_r2/SOLUTION_20260922_2045.tex')
SOURCES = [
    A + '/LOCAL_E1_ASSEMBLED.md',
    A + '/a4-lemmas/local_e1.tex',
    A + '/a2-radius/a2_radius_Bp.tex',
    A + '/a4b-slot-exact/slot_exact.tex',
    A + '/a1b-chartBprime/CHART_Bprime.md',
    A + '/a1b-chartBprime/a1b_zero_cones_Bprime.tex',
    WS + '/phase1/results/a1b-chartBprime.md', WS + '/phase1/results/a2-radius.md',
    WS + '/phase1/results/a3-independent-checker.md', WS + '/phase1/results/a4-lemmas.md',
    WS + '/phase1/results/a4b-slot-exact.md', WS + '/phase1/results/a5-adversarial-review.md',
    WS + '/phase1/BERICHT_2026-09-26.md', WS + '/phase1/HANDOFF.md', WS + '/phase2/PLAN.md',
    SOLUTION,
]
SOURCES += sorted(glob.glob(A + '/a3-checker/logs/final/*.log')) + sorted(glob.glob(A + '/a3-checker/logs/final/*.txt'))
SOURCES += [A + '/a3-checker/STATE.md', A + '/a4b-slot-exact/STATE.md', A + '/a2-radius/STATE.md',
            A + '/a1b-chartBprime/STATE.md', A + '/a4-lemmas/STATE.md', A + '/a5-review/STATE.md']
SOURCES += sorted(glob.glob(A + '/a4b-slot-exact/runs/*.log')) + sorted(glob.glob(A + '/a4b-slot-exact/runs/*.txt'))
SOURCES += sorted(glob.glob(A + '/a2-radius/*.log'))
SOURCES += sorted(glob.glob(A + '/a4-lemmas/*.log'))
SOURCES += sorted(glob.glob(A + '/a1b-chartBprime/*.log'))
SOURCES += sorted(glob.glob(A + '/a5-review/*.log'))
SOURCES += [WS + '/phase1/shared/e1_exact.json', A + '/a2-radius/a2_results.json']
SOURCES = [s for s in SOURCES if os.path.exists(s)]

src_lines = {}
for s in SOURCES:
    try:
        src_lines[s] = open(s, encoding='utf-8', errors='replace').read().splitlines()
    except Exception:
        pass

SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')

def variants(tok):
    """textual variants of a normalised token"""
    v = {tok}
    kind, val = tok.split(':', 1)
    if kind == 'dec':
        v = {val}
        if '.' in val:
            t = val.rstrip('0')
            if not t.endswith('.'):
                v.add(t)                          # trailing zeros dropped, still a decimal
    elif kind == 'sci':
        m, e = val.split('e')
        v = {f'{m}e{e}', f'{m}E{e}', f'{m}\\cdot10^{{{e}}}', f'{m}\\cdot 10^{{{e}}}', f'{m}*10^{e}',
             f'{m}·10{e.translate(SUP)}', f'{m.replace(".", ",")}·10{e.translate(SUP)}', f'{m} * 10^{e}',
             f'{m}e{e.replace("-", "-0")}' if len(e.lstrip('-')) == 1 else f'{m}e{e}'}
    elif kind == 'pow10':
        e = val
        v = {f'1e{e}', f'10^{{{e}}}', f'10^{e}', f'10{e.translate(SUP)}', f'1e{e.replace("-", "-0")}' if len(e.lstrip('-')) == 1 else f'1e{e}'}
    elif kind == 'pow2':
        v = {f'2^{{{val}}}', f'2^{val}', f'2{val.translate(SUP)}'}
    elif kind == 'frac':
        p, q = val.split('/')
        v = {f'{p}/{q}', f'\\frac{{{p}}}{{{q}}}', f'\\frac{p}{{{q}}}', f'\\tfrac{p}{{{q}}}', f'\\frac{{{p}}}{q}',
             f'{p}/{q}'.replace('/', ' / ')}
    elif kind == 'int':
        n = val
        v = {n}
        if len(n) > 3:
            groups = []
            s = n
            while len(s) > 3:
                groups.insert(0, s[-3:]); s = s[:-3]
            groups.insert(0, s)
            v |= {'\\,'.join(groups), ' '.join(groups), '\u202f'.join(groups), '\u00a0'.join(groups), ','.join(groups)}
    return v

GERMAN = ('BERICHT_2026-09-26.md', 'HANDOFF.md', 'PLAN.md')

def find(tok, maxhits=3):
    hits = []
    kind = tok.split(':', 1)[0]
    for s, lines in src_lines.items():
        vs = set(variants(tok))
        if kind == 'dec' and s.endswith(GERMAN):
            vs |= {x.replace('.', ',') for x in vs}   # German decimal comma only in the German reports
        for i, ln in enumerate(lines, 1):
            for v in vs:
                j = ln.find(v)
                while j >= 0:
                    # boundary checks: the match must not be part of a longer number
                    before = ln[j - 1] if j > 0 else ' '
                    after = ln[j + len(v)] if j + len(v) < len(ln) else ' '
                    ok = True
                    if kind in ('dec', 'int', 'frac', 'sci'):
                        if before.isdigit() or (before == '.' and kind != 'frac'):
                            ok = False
                        if after.isdigit():
                            ok = False
                        if kind == 'int' and after == '.' and j + len(v) + 1 < len(ln) and ln[j + len(v) + 1].isdigit():
                            ok = False
                        if kind == 'dec' and after == '.' :
                            ok = True
                    if ok:
                        hits.append(f'{os.path.relpath(s, WS) if s.startswith(WS) else "repo:" + os.path.basename(s)}:{i}')
                        break
                    j = ln.find(v, j + 1)
                if hits and hits[-1].endswith(f':{i}') and hits[-1].startswith(os.path.relpath(s, WS) if s.startswith(WS) else 'repo:'):
                    break
            if len(hits) >= maxhits:
                return hits
    return hits

def strip_comment(ln):
    out = []
    i = 0
    while i < len(ln):
        if ln[i] == '%' and (i == 0 or ln[i - 1] != '\\'):
            break
        out.append(ln[i]); i += 1
    return ''.join(out)

TOKRES = [
    ('sci', re.compile(r'(\d+(?:\.\d+)?)\s*\\cdot\s*10\^\{(-?\d+)\}')),
    ('pow10', re.compile(r'(?<![\d.}])10\^\{(-?\d+)\}')),
    ('pow2', re.compile(r'(?<![\d.])2\^\{(-?\d+)\}')),
    ('texfrac', re.compile(r'\\[td]?frac\s*(?:\{(\d+)\}|(\d))\s*(?:\{(\d+)\}|(\d))')),
    ('frac', re.compile(r'(?<![\w.\\/])(\d+)/(\d+)(?![\w.]*\d)')),
    ('thin', re.compile(r'(?<![\d.])(\d{1,3}(?:\\,\d{3})+)(?![\d])')),
    ('dec', re.compile(r'(?<![\w.])(\d+\.\d+)')),
    ('int', re.compile(r'(?<![\w.\\^{}_/-])(\d{2,})(?![\w./]*\d|\.\d)')),
]

def tokens(line):
    toks = []
    work = line
    # remove labels/refs/file names/urls to avoid false tokens
    work = re.sub(r'\\(label|ref|eqref|file|path|texttt|cite|input|includegraphics)\{[^}]*\}', ' ', work)
    work = re.sub(r'\\begin\{[^}]*\}(\{[^}]*\})*|\\end\{[^}]*\}', ' ', work)
    work = re.sub(r'p\{\d+(\.\d+)?cm\}', ' ', work)
    work = re.sub(r'(\\[a-zA-Z]+)(?=[\d.])', r'\1 ', work)   # e.g. \ge0.99 -> \ge 0.99
    consumed = []
    def mark(span):
        consumed.append(span)
    def free(span):
        return all(span[1] <= a or span[0] >= b for a, b in consumed)
    for kind, rx in TOKRES:
        for m in rx.finditer(work):
            if not free(m.span()):
                continue
            if kind == 'sci':
                toks.append(f'sci:{m.group(1)}e{m.group(2)}')
            elif kind == 'pow10':
                toks.append(f'pow10:{m.group(1)}')
            elif kind == 'pow2':
                toks.append(f'pow2:{m.group(1)}')
            elif kind == 'texfrac':
                p = m.group(1) or m.group(2); q = m.group(3) or m.group(4)
                if (p, q) in (('1', '2'), ('3', '2'), ('1', '4'), ('5', '2')):
                    mark(m.span()); continue      # structural halves
                toks.append(f'frac:{p}/{q}')
            elif kind == 'frac':
                toks.append(f'frac:{m.group(1)}/{m.group(2)}')
            elif kind == 'thin':
                toks.append('int:' + m.group(1).replace('\\,', ''))
            elif kind == 'dec':
                toks.append(f'dec:{m.group(1)}')
            elif kind == 'int':
                toks.append(f'int:{m.group(1)}')
            mark(m.span())
    return toks

# ---------------------------------------------------------------- hand-written parts
assembled = open(os.path.join(ROOT, 'local_e1_v2.tex')).read().splitlines()
_hc = json.load(open(os.path.join(ROOT, 'hashcheck.json')))
_c = _hc['counts']
PLACE = {'HC_CITED': _c['cited'], 'HC_REHASHED': _c['rehashed'], 'HC_MATCH': _c['match'], 'HC_MISMATCH': _c['mismatch'],
         'HC_MISSING': _c['missing'], 'HC_NOTIN': _c['not_in_manifest'],
         'HC_MB': round(sum(r.get('bytes', 0) for r in _hc['rows']) / 1e6)}
records = {}
ptr = 0
for part in sorted(glob.glob(os.path.join(ROOT, 'src', 'part*.tex'))):
    for sl in open(part).read().splitlines():
        for k, v in PLACE.items():
            sl = sl.replace('@@' + k + '@@', str(v))
        if '\\input{gen/' in sl:
            continue
        # locate the line in the assembled file
        lineno = None
        for k in range(ptr, len(assembled)):
            if assembled[k] == sl:
                lineno = k + 1; ptr = k + 1; break
        code = strip_comment(sl)
        for t in tokens(code):
            rec = records.setdefault(t, {'token': t, 'tex_lines': [], 'context': code.strip()[:160]})
            if lineno and lineno not in rec['tex_lines']:
                rec['tex_lines'].append(lineno)

for t, rec in records.items():
    rec['hits'] = find(t)
    rec['found'] = bool(rec['hits'])

# ---------------------------------------------------------------- generated parts
gen_ok = {}
subprocess.run([sys.executable, os.path.join(HERE, 'gen_tables.py')], check=True, capture_output=True)
full = open(os.path.join(ROOT, 'local_e1_v2.tex')).read()
for g in sorted(glob.glob(os.path.join(ROOT, 'gen', '*.tex'))):
    if os.path.basename(g) == 'data_table.tex':
        continue
    gen_ok[os.path.basename(g)] = open(g).read().rstrip('\n') in full
# E1 pose table vs SOLUTION tab:squares (printed digits)
sol = open(SOLUTION).read().splitlines()
i0 = next(i for i, l in enumerate(sol) if '\\label{tab:squares}' in l)
tabrows = {}
for l in sol[i0 - 30:i0]:
    m = re.match(r'^(\d+) & .*? & ([\d.]+) & ([\d.]+) & ([\d.]+) & ([\d.]+) & ([\d.]+)\\\\', l.strip())
    if m:
        tabrows[int(m.group(1))] = [float(m.group(k)) for k in range(2, 7)]
poses = open(os.path.join(ROOT, 'gen', 'e1_poses.tex')).read().splitlines()
pose_cmp = {'rows': 0, 'values': 0, 'max_abs_diff': 0.0}
for l in poses:
    m = re.match(r'^(\d+) & ([\d.]+)(?: \(\$=[^$]*\$\))? & ([\d.]+)(?: \(\$=[^$]*\$\))? & ([\d.]+) & ([\d.]+) & ([\d.]+) &', l)
    if m:
        i = int(m.group(1)); vals = [float(m.group(k)) for k in range(2, 7)]
        ref = tabrows[i]
        for a, b in zip(vals, ref):
            pose_cmp['values'] += 1
            pose_cmp['max_abs_diff'] = max(pose_cmp['max_abs_diff'], abs(a - b))
        pose_cmp['rows'] += 1
pose_cmp['ok'] = pose_cmp['rows'] == 17 and pose_cmp['max_abs_diff'] < 1e-6

# negative controls: tampered constants must NOT be found, true ones must be found
negctl = {}
for tok, expect in (('dec:0.006742', False), ('dec:0.013482034522', True), ('dec:0.013482034529', False),
                    ('int:181675', False), ('int:5839252', False), ('int:181676', True), ('frac:17/999', False), ('sci:7.074e-4', False),
                    ('dec:0.002767492', False), ('dec:0.002767491', True)):
    negctl[tok] = {'expected_found': expect, 'found': bool(find(tok, 1))}
negctl_ok = all(v['expected_found'] == v['found'] for v in negctl.values())
out = {'n_tokens': len(records), 'n_found': sum(r['found'] for r in records.values()),
       'n_not_found': sum(not r['found'] for r in records.values()), 'generated_inline_identical': gen_ok,
       'e1_pose_table_vs_solution_tex': pose_cmp, 'negative_controls': negctl, 'negative_controls_ok': negctl_ok, 'sources_searched': [os.path.relpath(s, WS) if s.startswith(WS) else s for s in SOURCES],
       'records': sorted(records.values(), key=lambda r: (r['found'], r['tex_lines'][0] if r['tex_lines'] else 0))}
json.dump(out, open(os.path.join(ROOT, 'constants_auto.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ('n_tokens', 'n_found', 'n_not_found', 'generated_inline_identical', 'e1_pose_table_vs_solution_tex', 'negative_controls_ok')}, indent=1))
if not (negctl_ok and all(gen_ok.values()) and pose_cmp['ok']):
    sys.exit(1)
for r in out['records']:
    if not r['found']:
        print('NOT FOUND', r['token'], r['tex_lines'][:3], '|', r['context'][:110])
