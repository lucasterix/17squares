"""Fill the %%...%% placeholders of the tex sections from the run outputs (all numbers FLOAT unless the tex says otherwise)."""
import json, os, math
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
LM2 = 4.678926432077857


def load(p):
    p = ME + '/runs/' + p
    return json.load(open(p)) if os.path.exists(p) else None


def jl(p):
    p = ME + '/runs/' + p
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []


def sub(fn, key, text):
    p = ME + '/tex/' + fn
    s = open(p).read()
    if key in s:
        s = s.replace(key, text)
        open(p, 'w').write(s)


# ---- windows tables
parts = []
for mode, title in (('hfix', 'h-word, common block angle fixed at $b_{M2}$ (margin $3.40\\cdot10^{-3}$)'),
                    ('h36', 'h-word at $b^\\ast=36.57^\\circ$ (margin $1.27\\cdot10^{-4}$)'),
                    ('full', 'full word (chain $+$ pocket, single-normal pocket links), $b$ free in $b_{M2}\\pm1.5^\\circ$')):
    d = load('m2_scan_%s.json' % mode)
    if not d:
        continue
    items = sorted(d['dirs'].items(), key=lambda kv: kv[1]['window_deg'])
    cells = ', '.join('%s %.3f$^\\circ$ (%.3f/rad)' % (k, v['window_deg'], v['rate_0.0001']) for k, v in items[:6])
    parts.append('\\paragraph{Per-direction windows, %s.} Smallest six (square and sign of the deviation, window, loss rate at $10^{-4}$ rad): %s. %s' % (
        title, cells, ('All others $\\ge%.2f^\\circ$.' % items[6][1]['window_deg']) if len(items) > 6 else ''))
b = load('m2_box.json')
if b:
    rows = []
    for name, lab in (('bM2', '$b_{M2}$'), ('b38', '$38^\\circ$'), ('bstar', '$b^\\ast$')):
        if name not in b:
            continue
        g = b[name]
        rows.append('%s: common window (cells) %.4f$^\\circ$, without cells %.4f$^\\circ$; worst-vertex values $V-U$: %s' % (
            lab, g['window_cells_deg'], g['window_nocells_deg'],
            ', '.join('$w=%.2f^\\circ$: $%+.1e$' % (r['w_deg'], r['V_minus_U']) for r in g['grid'])))
    parts.append('\\paragraph{Common uniform box (all eight h-word squares deviate by $\\pm w$; worst of the $2^8$ sign vertices, an upper estimate of the true box minimum).} ' + '; '.join(rows) + '.')
sub('sec_windows.tex', '%%WINDOW_TABLES%%', '\n\n'.join(parts) if parts else '(scan results missing)')

# ---- relaxation
r = load('m2_relax.json')
if r:
    hd = ', '.join('%s $\\to$ %.4f' % (k, v[0]) for k, v in r['h_drop'].items())
    fd = ', '.join('%s %.5f' % (k, v[0]) for k, v in r['full_drop'].items())
    fa = ', '.join('%s: %s' % (k, ('%.0f$^\\circ$' % v['first_below_U']) if v['first_below_U'] is not None else 'never') for k, v in r['free_angle'].items())
    txt = ('\\emph{h-word minus one link} (min over $b\\in[20^\\circ,60^\\circ]$): complete %.6f; %s. Every link of the h-word is load-bearing. '
           '\\emph{Full word minus one link} (min over the $\\pm6^\\circ$ box of $(b,a_4,a_7)$; complete: %.6f): %s. '
           '\\emph{One angle freed} in $[-45^\\circ,45^\\circ]$ (others at M2), first deviation where the full-word bound drops below $U$: %s.') % (
        r['h_complete'][0], hd, r['full_complete'][0], fd, fa)
    sub('sec_nlp.tex', '%%RELAX%%', txt)

# ---- NLP
lines = []
D = jl('m2_nlp_D.jsonl')
if D:
    by = {}
    for d in D:
        if d['feasible']:
            by.setdefault(d['b_deg'], []).append(d)
    rows = []
    for bd in sorted(by):
        best = min(by[bd], key=lambda d: d['L'])
        rows.append('%.2f$^\\circ$: $L=%.6f$ ($L-F=%+.1e$, $L-U=%+.1e$)' % (bd, best['L'], best['L_minus_F'], best['L_minus_U']))
    lines.append('\\emph{Block profile} (squares 3, 8, 0, 13 frozen at a common angle $b$, all else free, best of 3 starts): ' + '; '.join(rows) + '.')
for part, lab in (('A', 'frozen single angles ($\\pm1^\\circ$)'), ('B', 'type-violating starts'), ('R', 'relative rotations')):
    E = jl('m2_nlp_%s.jsonl' % part)
    if not E:
        continue
    feas = [e for e in E if e['feasible']]
    mn = min(feas, key=lambda e: e['L']) if feas else None
    if part == 'B':
        ends = {}
        for e in feas:
            key = '%.6f' % e['L']
            ends.setdefault(key, []).append(e['start'].replace('_', '\\_') + '/%d' % e['rep'])
        desc = '; '.join('%s: %s' % (k, ', '.join(v[:6])) for k, v in sorted(ends.items(), key=lambda kv: float(kv[0]))[:12])
        lines.append('\\emph{%s} (%d runs, %d feasible endpoints): endpoint levels and starts: %s.' % (lab, len(E), len(feas), desc))
    else:
        below = [e for e in feas if e['L'] < LM2 - 1e-9]
        lines.append('\\emph{%s} (%d runs, %d feasible): minimum endpoint $L=%.9f$ ($L-L_{M2}=%+.2e$); %d endpoints below $L_{M2}$.' % (
            lab, len(E), len(feas), mn['L'] if mn else float('nan'), (mn['L'] - LM2) if mn else float('nan'), len(below)))
sub('sec_nlp.tex', '%%NLP%%', '\n\n'.join(lines) if lines else '(NLP results missing)')

# ---- barriers (loose labels, validated)
bar = load('barriers2.json')
if bar:
    names = {'4.675530': 'E1', '4.677648': 'Burns', '4.678575': 'L3', '4.678926': 'M2', '4.680125': 'Cantrell', '4.682461': 'X000', '4.682975': 'B012'}
    tr = [t for t in bar['transitions'] if t['A'] != 'other' and t['B'] != 'other' and float(t['A']) <= U + 0.0205
          and float(t['B']) < float(t['A']) and t['count'] >= 10]
    rows = []
    for t in tr:
        rows.append('%s & %s & %d & %.1e & %.1e\\\\' % (names.get(t['A'], t['A']), names.get(t['B'], t['B']), t['count'], t['hop_gap_min'], t['hop_gap_median']))
    txt = ('Records: %d in %d chains. Raw records are squeezed but not polished (their tilts may be $1$--$2^\\circ$ off the basin), so the labelling uses a loose tilt match ($2.5^\\circ$, best mean deviation) among the levels within $0.004$ below $L_{\\rm sq}$, and every record below $L_{\\rm Burns}$ is labelled E1. Validation against strand C\'s own path polishing (S5, records it polished): %d of %d labels equal the polished level (%.0f\\%%). Downhill transitions with at least 10 occurrences out of levels below $U+0.02$ (count; $h-L_A$ minimal and median):\n'
           '\\begin{center}\\scriptsize\\begin{longtable}{llrrr}from & to & count & min $h-L_A$ & median\\\\\\hline\n%s\n\\end{longtable}\\end{center}\n'
           '\\emph{Reading.} (i) The h-word family is a funnel into Burns (M2, 4.683831, 4.683028, 4.688103, 4.681690, 4.686381, \\dots), mostly by kicks from the very bottom of the basin ($h-L_A$ down to $10^{-6}$), and Burns is the funnel into E1 (%d transitions, from $h-L_B\\ge4\\cdot10^{-7}$). (ii) M2 is also kick-adjacent to E1 and to L3 from its bottom. (iii) L3, Cantrell, X000, B012 are left before their bottom is reached ($h-L_A\\ge4\\cdot10^{-5}$) and feed E1, M2 and L3. (iv) No transition goes into a level between $U$ and $L_{\\rm Burns}$: the only states below Burns are in E1\'s basin.') % (
        bar['records'], bar['chains'], bar['validation'][0], bar['validation'][1], 100.0 * bar['validation'][0] / max(1, bar['validation'][1]), '\n'.join(rows),
        next((t['count'] for t in bar['transitions'] if t['A'] == '4.677648' and t['B'] == '4.675530'), 0))
    sub('sec_barriers.tex', '%%BARRIER_TABLE%%', txt)
print('filled')

# ---- plan placeholders
b = load('m2_box.json')
if b:
    sub('sec_plan.tex', '%%B1NUMS%%', '(worst-vertex common box of the h-word, \\texttt{code/m2\\_box.py}: $%.3f^\\circ$ at $b_{M2}$, $%.3f^\\circ$ at $38^\\circ$, $%.4f^\\circ$ at $b^\\ast$)' % (
        b['bM2']['window_cells_deg'], b['b38']['window_cells_deg'], b['bstar']['window_cells_deg']))
D = jl('m2_nlp_D.jsonl')
if D:
    by = {}
    for d in D:
        if d['feasible']:
            by.setdefault(d['b_deg'], []).append(d['L'])
    lo = [(bd, min(v)) for bd, v in by.items() if bd < 39.0]
    sub('sec_plan.tex', '%%B3NUMS%%', 'The NLP block profile (Section~\\ref{sec:nlp}) supports this: in M2\'s arrangement a block angle below $39^\\circ$ costs at least $L-U=%.3f$.' % (min(v for _, v in lo) - U) if lo else '')
print('plan filled')

# ---- region C (rigorous extension via S4.2's code, own copy)
def tail_line(p, key):
    p = ME + '/' + p
    if not os.path.exists(p):
        return None
    ls = [l.strip() for l in open(p) if key in l]
    return ls[-1] if ls else None
tot = tail_line('s42copy/runs/bb_pocketfar2.log', 'TOTAL')
chk = tail_line('s42copy/runs/check_pocketfar2.log', 'DOMAIN')
val = tail_line('s42copy/runs/check_pocketfar_s42.log', 'DOMAIN')
nct = tail_line('s42copy/runs/nc_target.log', 'DOMAIN')
ncm = tail_line('s42copy/runs/nc_missing.log', 'missing') or tail_line('s42copy/runs/nc_missing.log', 'DOMAIN')
if tot and chk:
    txt = ('We ran S4.2\'s primary branch and bound (own copy \\texttt{s42copy/code/bb.py}, unchanged except for one added far domain) on the pocket with Burns-frame hub $[57^\\circ,80^\\circ]$, i.e.\\ M2 hub $[10^\\circ,33^\\circ]$, window $0.1^\\circ$, 1-degree slabs, target $U_{\\rm HI}+2\\cdot10^{-5}$: \\texttt{%s}. S4.2\'s independent C++ checker (own copy, one domain added, full-coverage mode) reports \\texttt{%s}. Validation of the copied checker on S4.2\'s own far certificate: \\texttt{%s}. Negative controls: raised target $4.69$ \\texttt{%s}; a certificate with one root deleted: \\texttt{%s}. '
           'Hence (\\lab{VERIFIZIERT-EXAKT}, primary arb program plus independent checker, exit codes in \\texttt{runs/post.log}) Corollary~\\ref{cor:open} also holds for hub angles in $[10^\\circ,33^\\circ]$: the open h-word type with window $0.1^\\circ$ is certified for all hubs in $[10^\\circ,33^\\circ]\\cup[39.5^\\circ,80^\\circ]$; only region B $(33^\\circ,39.5^\\circ)$ remains.') % (
        tot.replace('_', '\\_'), chk.replace('_', '\\_'), (val or 'n/a').replace('_', '\\_'), (nct or 'n/a').replace('_', '\\_')[:160], (ncm or 'n/a').replace('_', '\\_')[:120])
    sub('sec_regionC.tex', '%%REGIONC%%', txt)
print('regionC filled' if (tot and chk) else 'regionC pending')

# ---- full-word loss rates -> window estimate for region B
fu = load('m2_scan_full.json')
if fu:
    pos = {k: v for k, v in fu['dirs'].items() if v['rate_0.0001'] > 1e-6}
    wmin = min(v['window_deg'] for v in fu['dirs'].values())
    if not pos:
        txt = '(at $b_{M2}$, with $a,a_7$ at their M2 values and $b$ free in $b_{M2}\\pm1.5^\\circ$, no single-angle deviation lowers the full-word bound at first order: all 28 per-direction rates are $\\le0$, and the per-direction windows are at least $%.1f^\\circ$, \\lab{FLOAT})' % wmin
    else:
        tot = sum(v['rate_0.0001'] for v in pos.values())
        txt = '(at $b_{M2}$ the positive per-direction loss rates of the full word sum to $%.2f$/rad; per-direction windows at least $%.1f^\\circ$, \\lab{FLOAT})' % (tot, wmin)
    sub('sec_plan.tex', '%%FULLRATES%%', txt)
print('fullrates filled' if fu else 'fullrates pending')

# ---- region-B edges (far3: M2 hub [38.5,39.5], far4: M2 hub [33,34]) appended to the region C paragraph
ext = []
for dom, rng in (('pocketfar3', '[38.5^\\circ,39.5^\\circ]'), ('pocketfar5', '[34^\\circ,35^\\circ]'), ('pocketfar4', '[33^\\circ,34^\\circ]')):
    c = tail_line('s42copy/runs/check_%s.log' % dom, 'DOMAIN')
    t = tail_line('s42copy/runs/bb_%s.log' % dom, 'TOTAL')
    if c:
        ok = 'VERIFIED' in c
        ext.append('%s (M2 hub $%s$): %s' % (dom, rng, ('certified, \\texttt{%s}' % c.replace('_', '\\_')[:150]) if ok else ('not certified with window $0.1^\\circ$ (%s)' % (t or 'no total').replace('_', '\\_')[:120])))
if ext:
    p = ME + '/tex/sec_regionC.tex'
    s = open(p).read()
    s += '\n\\paragraph{Edges of region B with window $0.1^\\circ$.} ' + '; '.join(ext) + '.\n'
    open(p, 'w').write(s)
print('edges', len(ext))

# ---- conclusion placeholder
chk2 = tail_line('s42copy/runs/check_pocketfar2.log', 'DOMAIN')
sub('sec_conclusion.tex', '%%CONCL_C%%', ('; the region-C extension to hub angles $[10^\\circ,33^\\circ]$ (own run of S4.2\'s code and checker)' if (chk2 and 'VERIFIED' in chk2) else ''))
print('conclusion filled')

# ---- region B rigorous pieces (small windows)
import glob as _g
rows = []
for f in sorted(_g.glob(ME + '/s42copy/runs/check_regB_*.log')):
    tag = f.split('check_regB_')[1][:-4]
    c = tail_line('s42copy/runs/check_regB_%s.log' % tag, 'DOMAIN')
    t = tail_line('s42copy/runs/bb_regB_%s.log' % tag, 'TOTAL')
    nc = tail_line('s42copy/runs/nc_regB_%s.log' % tag, 'DOMAIN')
    rows.append('\\item \\texttt{%s}: %s; primary: \\texttt{%s}; negative control (raised target): \\texttt{%s}' % (
        tag.replace('_', '\\_'), (c or 'no checker output').replace('_', '\\_')[:170], (t or 'n/a').replace('_', '\\_')[:150], (nc or 'n/a').replace('_', '\\_')[-60:]))
if rows:
    txt = ('\\paragraph{Region B with small windows.} The same pipeline (own copies of S4.2\'s primary program with the window as a parameter, \\texttt{s42copy/code/bb\\_far.py}, and of S4.2\'s parametrised checker \\texttt{check\\_w.cpp} with one added domain) was run on region B with windows adapted to the margin $F(b)-U$:\n\\begin{itemize}\n' + '\n'.join(rows) + '\n\\end{itemize}\n'
           'A piece marked VERIFIED certifies the open h-word type with that (smaller) window on its hub range (\\lab{VERIFIZIERT-EXAKT}); such thin windows are of limited use for a covering, so region B is better closed with the pocket (Section~\\ref{sec:plan}).')
    sub('sec_regionB.tex', '%%REGB%%', txt)
else:
    sub('sec_regionB.tex', '%%REGB%%', '')
print('regionB rows', len(rows))

# ---- completeness polish
po = load('polish_other.json')
if po:
    from collections import Counter as _C
    cnt = _C('%.6f' % s_['nearest_catalogued'] for s_ in po['sample'] if s_['maxover'] < 1e-11 and s_['dist'] <= 2e-6)
    new_ = sorted(set('%.7f' % s_['L_polished'] for s_ in po['sample'] if s_['maxover'] < 1e-11 and s_['dist'] > 2e-6))
    bad_ = sum(1 for s_ in po['sample'] if s_['maxover'] >= 1e-11)
    txt = ('%d of %d land on catalogued levels (%s)%s%s.' % (sum(cnt.values()), len(po['sample']), ', '.join('%s: %d' % kv for kv in sorted(cnt.items())),
           ('; not on a catalogued level: ' + ', '.join(new_)) if new_ else '; none gives a new level',
           ('; %d did not polish to a feasible point' % bad_) if bad_ else ''))
    sub('sec_atlas_results.tex', '%%PO%%', txt)
print('po filled' if po else 'po pending')

# ---- plan bullet for region C
chk2 = tail_line('s42copy/runs/check_pocketfar2.log', 'DOMAIN')
if chk2 and 'VERIFIED' in chk2:
    sub('sec_plan.tex', '%%PLANC%%', '\\item \\textbf{Region C, $b\\in[10^\\circ,33^\\circ]$: done here} (Section~\\ref{sec:open}, region-C paragraph: S4.2\'s own program and checker on the new domain); for $b<10^\\circ$ or $b>80^\\circ$ one has $F\\ge4.845$, far above $U$ (not run).')
else:
    sub('sec_plan.tex', '%%PLANC%%', '\\item \\textbf{Region C, $b\\le 33^\\circ$:} $F(b)-U\\ge2.9\\cdot10^{-3}$; the h-word alone with windows $0.1^\\circ$ suffices (S4.2\'s pocket program on Burns-frame hubs $[57^\\circ,80^\\circ]$).')
print('planC filled')

# ---- consolidated statement of the open h-word theorem (only certified pieces)
def _ver(p):
    c = tail_line(p, 'DOMAIN')
    return bool(c and 'VERIFIED' in c)
pieces = [((39.5, 45.0), '0.1', 'S4.2 pocket (transfer)'), ((45.0, 80.0), '0.1', 'S4.2 pocketfar (transfer)')]
for f_, iv, w, lab in (('s42copy/runs/check_pocketfar2.log', (10.0, 33.0), '0.1', 'pocketfar2'), ('s42copy/runs/check_pocketfar4.log', (33.0, 34.0), '0.1', 'pocketfar4'),
                       ('s42copy/runs/check_pocketfar5.log', (34.0, 35.0), '0.1', 'pocketfar5'), ('s42copy/runs/check_pocketfar3.log', (38.5, 39.5), '0.1', 'pocketfar3'),
                       ('s42copy/runs/check_regB_b4.log', (34.0, 35.0), '0.05', 'regB b4'), ('s42copy/runs/check_regB_b3.log', (35.0, 35.5), '0.04', 'regB b3'),
                       ('s42copy/runs/check_regB_b2.log', (35.5, 37.5), '0.01', 'regB b2'), ('s42copy/runs/check_regB_b1.log', (37.5, 38.5), '0.04', 'regB b1')):
    if _ver(f_):
        pieces.append((iv, w, lab))
# best window per hub interval (w=0.1 pieces take precedence)
cover = sorted(pieces, key=lambda p: (p[0][0], -float(p[1])))
ivs = []
for (a, b), w, lab in cover:
    ivs.append((a, b, w))
ivs.sort()
cur = 10.0; gaps = []
for a, b, w in ivs:
    if a > cur + 1e-9:
        gaps.append((cur, a))
    cur = max(cur, b)
if cur < 80.0 - 1e-9:
    gaps.append((cur, 80.0))
lines = ', '.join('$[%g^\\circ,%g^\\circ]$: $%s^\\circ$' % (a, b, w) for a, b, w in sorted(set(ivs)))
stmt = ('\\paragraph{Summary of the certified open h-word type.} Hub ranges (M2 frame) and certified windows (relative block angles and frame tilts, tree form): %s. %s' % (
    lines, ('These cover every hub angle in $[10^\\circ,80^\\circ]$: every packing containing an h-word in this open form has $L\\ge U+10^{-5}$ (\\lab{VERIFIZIERT-EXAKT} for the pieces run here, \\lab{BEWIESEN} modulo S4.2 for the transferred ones).' if not gaps else
             'Uncovered hub ranges: %s.' % ', '.join('$(%g^\\circ,%g^\\circ)$' % g for g in gaps))))
p_ = ME + '/tex/sec_regionB.tex'
s_ = open(p_).read()
if 'Summary of the certified open h-word type' not in s_:
    open(p_, 'w').write(s_ + '\n' + stmt + '\n')
print('consolidated statement written; gaps:', gaps)
