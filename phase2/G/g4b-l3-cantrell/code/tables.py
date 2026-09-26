"""Generate tex tables from runs/*.json|jsonl|log (FLOAT numbers unless stated)."""
import json, os, re, glob
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
R = DIR + '/runs/'
out = []


def load(fn):
    try:
        return json.load(open(R + fn))
    except Exception:
        return None


def wtab(name, data, caption):
    if not data or name not in data:
        return
    d = data[name]
    out.append('\\begin{table}[h]\\centering\\small\\caption{%s}\\begin{tabular}{rrrrr}\\toprule' % caption)
    out.append('square & rate$^+$ (/rad) & $W^+$ ($^\\circ$) & rate$^-$ (/rad) & $W^-$ ($^\\circ$)\\\\\\midrule')
    for q, rr in d['rows']:
        (rp, wp), (rm, wm) = rr
        f = lambda w: ('$\\ge20$' if w >= 19.999 else '%.3f' % w)
        out.append('%d & %+.4f & %s & %+.4f & %s\\\\' % (q, rp, f(wp), rm, f(wm)))
    out.append('\\bottomrule\\end{tabular}\\\\[2pt] $M_0=%.9f$ (min over the common angles), $M_0-U=%.3e$.\\end{table}' % (d['M0'], d['M0'] - 4.675530093604551))


wp = load('windows_C-arch_L3-H.json')
wtab('C-arch', wp, 'Cantrell double arch: per-direction loss rates and windows (\\lab{FLOAT}; common tilts free in $[0,85^\\circ]^2$).')
wtab('L3-H', wp, 'L3 pocket network: per-direction loss rates and windows (\\lab{FLOAT}; $(\\theta,\\gamma)$ free in $[0,85^\\circ]^2$).')
wf = load('windows_C-full_L3-full.json')
wtab('C-full', wf, 'Cantrell full word (16 links): rates and windows (\\lab{FLOAT}; tilts free in $[5,80^\\circ]^2$).')
wtab('L3-full', wf, 'L3 full word (17 forced links): rates and windows (\\lab{FLOAT}; $\\theta\\in[5,85^\\circ]$, $\\gamma\\in[0,80^\\circ]$).')
open(DIR + '/tex/tables_windows.tex', 'w').write('\n'.join(out) + '\n')
print('tables_windows.tex', len(out))
