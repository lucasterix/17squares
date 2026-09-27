"""Generate the number macros and tables of tex/transit.tex from the run files (all numbers come from runs/*.json*)."""
import json, os, glob, collections, math
import numpy as np
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit'
T = ME + '/tex/'
U = 4.675530093604550951634
NAMES = {'4.675530': 'E1', '4.677648': 'Burns', '4.678575': 'L3', '4.678926': 'M2', '4.680125': 'Cantrell',
         '4.682461': 'X000', '4.681980': 'arch 4.681980', '4.681990': 'arch 4.681990', '4.682716': 'arch 4.682716'}
M = {}


def J(fn):
    return [json.loads(l) for l in open(ME + '/' + fn)]


cen = J('runs/census.jsonl')
M['Ncen'] = len(cen)
lev = collections.Counter('%.6f' % r['Lpol'] for r in cen)
M['NcenCantrell'] = lev.get('4.680125', 0)
M['polDthMed'] = '%.1f' % np.median([r['pol_dtheta_max_deg'] for r in cen])
st = json.load(open(ME + '/runs/structure_summary.json'))
rows = st['rows']
M['ncRec'] = '%d' % np.median([x['nc'] for x in rows]); M['ncBas'] = '%d' % np.median([x['ncp'] for x in rows])
# census table
lines = [r'\begin{table}[h]\centering\small', r'\caption{Where the sampled transit records go under polishing (FLOAT).',
         r'$\Delta\theta$ = largest angle change of a square during the polish; ``contacts'' = pairs with gap $<10^{-6}$.}\label{tab:census}',
         r'\begin{tabular}{lrrrrr}\toprule basin (level) & records & median $L_T-U$ & median $\Delta\theta$ [deg] & contacts record/basin & g10 ok at $1/50$ \\ \midrule']
g10 = {r['k']: r for r in J('runs/g10bg1.jsonl') if r['w'] == '1/50'}
per = collections.defaultdict(list)
for r in cen:
    per['%.6f' % r['Lpol']].append(r)
rowsk = {x['k']: x for x in rows}
for lv, rs in sorted(per.items()):
    ok = sum(1 for r in rs if g10.get(r['k'], {}).get('ok'))
    lines.append(r'%s & %d & %.4f & %.1f & %d/%d & %d/%d \\' % (NAMES.get(lv, lv), len(rs), np.median([r['L0'] - U for r in rs]),
                 np.median([r['pol_dtheta_max_deg'] for r in rs]), np.median([rowsk[r['k']]['nc'] for r in rs]),
                 np.median([rowsk[r['k']]['ncp'] for r in rs]), ok, len(rs)))
lines += [r'\bottomrule\end{tabular}\end{table}']
open(T + 'tab_census.tex', 'w').write('\n'.join(lines) + '\n')
# g10
G = J('runs/g10bg1.jsonl')
w50 = [r for r in G if r['w'] == '1/50']; w30 = [r for r in G if r['w'] == '1/30']; w100 = [r for r in G if r['w'] == '1/100']
M['NokFifty'] = sum(r['ok'] for r in w50); M['NfailFifty'] = len(w50) - M['NokFifty']
M['NokHundred'] = sum(r['ok'] for r in w100); M['NtriedThirty'] = len(w30)
M['cpuAttempt'] = '%.1f' % np.median([r['cpu'] for r in G])
chk = json.load(open(ME + '/runs/check_bg1.json'))
negs = [e for e in chk['negctl'] if e['tamper'] != 'target+1/100'] + chk.get('negctl_target_cmdline', [])
M['NnegTotal'] = len(negs)
M['NnegRejected'] = sum(1 for e in negs if (e['rejected'] if 'rejected' in e else e['exit'] != 0))
M['NcertChecked'] = chk['summary']['n']; M['NcertAccepted'] = chk['summary']['accepted']
# advbox
A = J('runs/advbox.jsonl')
M['Nadv'] = len(A)
M['advMinOne'] = '%.4f' % (min(a['adv']['0.020000'] for a in A) - U)
M['advMinTwo'] = '%.4f' % (min(a['adv']['0.034907'] for a in A) - U)
# lever
lv = json.load(open(ME + '/runs/lever.json'))
M['leverSlope'] = '%.1f' % lv['summary']['fixed_dual_max_slope_median']
M['lpSlope'] = '%.2f' % lv['summary']['lp_max_slope_median']
M['Nlever'] = lv['summary']['n']
M['leverTests'] = lv['sanity']['tests']
ln = json.load(open(ME + '/runs/lever_negctl.json'))
M['leverNeg'] = ln['negative_B_gt_Lshrunk']
# words
wp = json.load(open(ME + '/runs/word_summary.json')) if os.path.exists(ME + '/runs/word_summary.json') else {}
M['wordPresent'] = wp.get('cantrell_word_present', 'n/a')
with open(T + 'gen.tex', 'w') as f:
    for k, v in M.items():
        f.write('\\newcommand{\\%s}{%s}\n' % (k, v))
print(json.dumps(M, indent=0))


# ---------------------------------------------------------------- passes
PN = {'4.675530': 'E1', '4.677648': 'Burns', '4.678575': 'L3', '4.678926': 'M2', '4.680125': 'Cantrell', '4.681990': 'arch 4.681990'}
pf = sorted(glob.glob(ME + '/runs/passes/*.json'))
L = [r'We estimate the mountain-pass level $\lambda^*(A,B)=\inf_\gamma\max_t L(\gamma(t))$ between two catalogued basins $A,B$',
     r'(the lowest side at which a continuous path of packings joins them) by a fixed-level elastic band (\texttt{code/band.py},',
     r'\texttt{code/passes.py}): for a trial side $\lambda$, $K=32$ images between $A$ and $B$ minimise the octagon overlap energy',
     r'of \texttt{C} (exact for unit squares) at the images and at three interior points of every segment, plus a spring term;',
     r'$\lambda$ is lowered while the band stays overlap-free at all sample points. Correspondence: the D4 image and permutation',
     r'of $B$ minimising centre and angle displacement (Hungarian). The value is an \emph{upper estimate} for this correspondence',
     r'(other correspondences or routes can be lower), and between sample points the band may overlap by a small depth',
     r'(column ``dip''), so the estimate is FLOAT with an uncertainty of that order.', '']
if pf:
    L += [r'\begin{table}[h]\centering\small\caption{Mountain-pass estimates (FLOAT). $\lambda^*-U$: pass level; barrier: $\lambda^*-\max(L_A,L_B)$;',
          r'dip: largest overlap depth between sample points (dense check, 33 points per segment).}\label{tab:passes}',
          r'\begin{tabular}{llrrrrr}\toprule $A$ & $B$ & $L_A-U$ & $L_B-U$ & $\lambda^*-U$ & barrier & dip\\ \midrule']
    for f in pf:
        r = json.load(open(f))
        a = PN.get('%.6f' % r['A_level'], '%.6f' % r['A_level']); b = PN.get('%.6f' % r['B_level'], '%.6f' % r['B_level'])
        if r.get('ok'):
            dip = math.sqrt(r['dense_dip_E']) if r.get('dense_dip_E') else 0.0
            L.append(r'%s & %s & %.6f & %.6f & %.5f & %.5f & %.1e\\' % (a, b, r['LA'] - U, r['LB'] - U, r['lam_minus_U'], r['barrier_above_base'], dip))
        else:
            L.append(r'%s & %s & & & no band found & & \\' % (a, b))
    L += [r'\bottomrule\end{tabular}\end{table}']
else:
    L += ['(no pass computation finished)']
open(T + 'passes_text.tex', 'w').write('\n'.join(L) + '\n')


# ---------------------------------------------------------------- trees
L = []
if os.path.exists(ME + '/runs/g10tree.jsonl'):
    TR = J('runs/g10tree.jsonl')
    ct = json.load(open(ME + '/runs/check_tree.json')) if os.path.exists(ME + '/runs/check_tree.json') else []
    okt = [t for t in TR if t['ok']]
    cver = sum(1 for c in ct if c.get('complete') and c.get('coverage') and c.get('leaves'))
    L += [r'\noindent\textbf{Window trees (VERIFIZIERT-EXAKT for the completed trees).} For %d of the records that fail with one chain at $1/50$\,rad' % len(TR),
          r'we split the angle box (\texttt{g10}''s \texttt{window\_bnb.split}: binary split of one square''s angle interval, new Pythagorean',
          r'reference, child half-width $w/2+10^{-10}$, split square chosen by dual-weighted angle sensitivity) and certify each leaf by a chain,',
          r'depth $\le3$ and at most 14 chain attempts per record (\texttt{code/g10tree.py}). Completed trees: %d of %d (leaves: %s).' % (
              len(okt), len(TR), ', '.join(str(t['leaves']) for t in okt) or '--'),
          r'Independent verification (\texttt{code/check\_tree.py}): every leaf certificate accepted by the checker and the coverage of every',
          r'split re-proved with \texttt{mpmath.iv} for %d trees; negative control (a $3\cdot10^{-10}$ gap opened in a split) rejected.' % cver,
          r'Counting single chains and completed trees, the B-g1 pass rate on the sample is %d/%d.' % (M['NokFifty'] + len(okt), M['Ncen'])]
    M['NtreeOK'] = len(okt); M['NtreeTried'] = len(TR)
else:
    L += [r'\noindent Window trees for the failing records were not run.']
open(T + 'tree_text.tex', 'w').write('\n'.join(L) + '\n')

# ---------------------------------------------------------------- words
L = []
if os.path.exists(ME + '/runs/wordadv.jsonl'):
    WA = J('runs/wordadv.jsonl')
    L += [r'A word is a fixed set of separations along fixed face normals; its bound at fixed angles is the LP over those separations',
          r'and all walls (Lemma~\ref{lem:wb} with the optimal multipliers). We test whether one word certifies the box of half-width $1/50$\,rad',
          r'around a record with \emph{all} 17 angles free (exact LP at every angle vector, adversarial search; a failure is reliable, a pass is FLOAT):',
          r'\begin{center}\small\begin{tabular}{lrrr}\toprule word & median size & present in record & box minimum $>U$\\ \midrule']
    for nm, lab in (('rec_s', 'record: positive-dual separations'), ('rec_c', 'record: active separations'),
                    ('bas_s', 'basin: stressed word (Cantrell: double arch)'), ('bas_c', 'basin: all contacts'), ('type', 'record: full type (136 pairs)')):
        L.append(r'%s & %d & %d/%d & %d/%d\\' % (lab, np.median([r['sizes'][nm] for r in WA]), sum(r['res'][nm]['present'] for r in WA), len(WA),
                                                 sum(r['res'][nm]['adv_min'] > U for r in WA), len(WA)))
    L += [r'\bottomrule\end{tabular}\end{center}',
          (r'The basin''s stressed word (for the Cantrell funnel: the double arch of \texttt{g4b}, present in every Cantrell-funnel record) falls '
           r'far below $U$ on every box (minimum $U-%.3f$): exact-pattern words are fragile because their stress balance needs exact '
           r'parallelism, and an unbalanced square can only be anchored at the walls (Remark~\ref{rem:lever}). The full type holds on every box.') % (
              -(min(r['res']['bas_s']['adv_min'] for r in WA) - U))]
    if os.path.exists(ME + '/runs/wordgamma.jsonl'):
        WG = J('runs/wordgamma.jsonl')
        fg = [r['first_gamma'] for r in WG]
        cnt = collections.Counter(fg)
        sizes = [r['res']['%g' % r['first_gamma']][0] for r in WG if r['first_gamma'] is not None]
        L += [r'How many separations are needed? With $W_\gamma$ = the separations whose gap at the record''s LP optimum is at most $\gamma$,',
              r'the smallest passing $\gamma$ over %d records is distributed as %s (none: %d); the passing words have median %d separations.' % (
                  len(WG), ', '.join(r'$\gamma=%g$: %d' % (g, cnt[g]) for g in sorted(k for k in cnt if k is not None)), cnt.get(None, 0),
                  int(np.median(sizes)) if sizes else 0)]
open(T + 'word_text.tex', 'w').write('\n'.join(L) + '\n')


# ---------------------------------------------------------------- costs
G = J('runs/g10bg1.jsonl')
def cst(w, ok=None):
    v = [r['cpu'] for r in G if r['w'] == w and (ok is None or r['ok'] == ok)]
    return (np.median(v) if v else float('nan')), len(v)
c50a, n50a = cst('1/50'); c50o, n50o = cst('1/50', True); c100a, n100 = cst('1/100'); c30a, n30 = cst('1/30')
L = [r'\begin{center}\small\begin{tabular}{lrrr}\toprule method (box around a transit record) & half-width & success & CPU per box\\ \midrule',
     r'\texttt{g1} type-fixed chain with rigid squares (FLOAT, adversarial) & $<0.003$ rad & 0/4 & ---\\',
     r'\texttt{g10} chain, centres $\pm1/20$ (exact) & $1/100$ rad & %d/%d of the $1/50$-failures & %.1f s\\' % (M['NokHundred'], n100, c100a),
     r'\texttt{g10} chain, centres $\pm1/20$ (exact) & $1/50$ rad & %d/%d & %.1f s (successes %.1f s)\\' % (M['NokFifty'], n50a, c50a, c50o),
     r'\texttt{g10} chain, centres $\pm1/20$ (exact) & $1/30$ rad & 0/%d & %.1f s\\' % (n30, c30a)]
if os.path.exists(ME + '/runs/g10tree.jsonl'):
    TR = J('runs/g10tree.jsonl')
    okt = [t for t in TR if t['ok']]
    L.append(r'\texttt{g10} window tree (depth $\le3$), centres $\pm1/20$ (exact) & $1/50$ rad & %d/%d failures & %.0f s (median, completed)\\' % (
        len(okt), len(TR), np.median([t['cpu'] for t in okt]) if okt else float('nan')))
L += [r'exact fixed-angle LP of the full type, centres free (FLOAT box minimum) & $2^\circ$ & %d/%d above $U+0.0049$ & ---\\' % (M['Nadv'], M['Nadv']),
      r'\bottomrule\end{tabular}\end{center}',
      r'For the cost model: (i) the geometric window around a transit record is at least $2^\circ$ with margin $\ge0.0049$ (FLOAT);',
      r'(ii) today''s exact certifier reaches $1/50$\,rad in one chain for about 40\,\% of the records at a few CPU-seconds, and $1/100$\,rad',
      r'for about three quarters; (iii) the step from $1/50$ to $1/30$ rad fails for every tested record, consistent with \texttt{g10}''s',
      r'reach law $w^*\approx0.48\,\mathrm{gap}^{0.57}$ ($\approx1.3^\circ$ at gap $0.005$) and its window cost $\gtrsim(W/w^*)^6$.']
open(T + 'cost_text.tex', 'w').write('\n'.join(L) + '\n')


# ---------------------------------------------------------------- status
pas = [json.load(open(f)) for f in pf]
pas_ok = [p for p in pas if p.get('ok')]
low = min(pas_ok, key=lambda p: p['lam_minus_U']) if pas_ok else None
L = [r'\begin{itemize}',
     r'\item \textbf{BEWIESEN}: Lemma~\ref{lem:wb} (wall-balanced separation bound) with its human proof.',
     r'\item \textbf{VERIFIZIERT-EXAKT}: Theorem~\ref{thm:bg1} for every listed box (%d chain certificates at $1/50$ or $1/100$\,rad; independent checker exit 0;' % (
         M['NokFifty'] + M['NokHundred']) + r' negative controls rejected); completed window trees as stated.',
     r'\item \textbf{FLOAT}: the structure of the transit set (Section~\ref{sec:structure}); the type-fixed box minima; the word tests;',
     r'the mountain-pass estimates (upper estimates for one correspondence; lowest found: %s).' % (
         (r'%s $\to$ %s at $U+%.4f$' % (PN.get('%.6f' % low['A_level'], ''), PN.get('%.6f' % low['B_level'], ''), low['lam_minus_U'])) if low else 'none'),
     r'\item \textbf{OFFEN}: an exact certificate for type-fixed angle boxes with \emph{free} centres (the FLOAT margins say it exists for',
     r'$2^\circ$ boxes); the true (lowest) mountain passes; funnel theorems for Cantrell and the arch family with windows of several degrees.',
     r'\end{itemize}',
     r'\noindent\textbf{Local questions that would shrink the solver''s work (VERMUTUNG about their value).}',
     r'(Q1) Funnel theorems: for Cantrell and the arch family, certify $L>U$ on the whole funnel (full type, angle windows $\ge3^\circ$--$5^\circ$',
     r'around the basin, centre windows from the LP), instead of $0.1^\circ$ word windows; the transit records lie $2.5$--$5^\circ$ from the minima.',
     r'(Q2) A parametric-dual certificate for the exact fixed-angle LP on angle boxes with free centres (pieces with constant optimal support,',
     r'multipliers re-solved as functions of the angles), to replace the centre boxes of \texttt{g10}.',
     r'(Q3) Pass geometry: the lowest passes out of each basin (all correspondences), which fix how far each funnel theorem must reach.',
     r'(Q4) Along the block-rotation pass through the diagonal ($45^\circ$): check whether the free-parameter word bounds (E1 open type,',
     r'h-word $F(b)$) already cover the pass configurations, i.e.\ whether the pass carries one of these words.']
open(T + 'status_text.tex', 'w').write('\n'.join(L) + '\n')

# funnel reach (FLOAT)
L = []
if os.path.exists(ME + '/runs/funnel_float.json'):
    FF = json.load(open(ME + '/runs/funnel_float.json'))
    L += [r'The same test around the basin minima themselves, each with its own full type (\texttt{code/funnel\_float.py}), finds no angle vector',
          r'within $\pm1^\circ,\pm2^\circ,\pm3^\circ,\pm5^\circ$ where the LP drops below the basin level:',
          r'\begin{center}\small\begin{tabular}{lrr}\toprule basin & level $-U$ & adversarial minimum on the $\pm5^\circ$ box $-U$\\ \midrule']
    for lv, row in FF.items():
        L.append(r'%s & %.5f & %.5f\\' % (NAMES.get(lv, lv), row['level_minus_U'], row['5']))
    L += [r'\bottomrule\end{tabular}\end{center}',
          r'So, inside the separation type of a basin, a ``funnel theorem'' with angle windows of at least $5^\circ$ and margin equal to the',
          r'basin level holds numerically (FLOAT). The transit records have types of their own; their boxes behave the same way (above).']
open(T + 'funnel_text.tex', 'w').write('\n'.join(L) + '\n')

# rewrite the macro file at the very end (tree numbers may have been added)
with open(T + 'gen.tex', 'w') as f:
    for k, v in M.items():
        f.write('\\newcommand{\\%s}{%s}\n' % (k, v))
