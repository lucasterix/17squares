"""Summarise the alpha-continuations (runs/alpha_cont.jsonl, runs/e1_clamp.jsonl): per alpha the smallest float-feasible
in-class witness L(alpha) (upper bound for the FLOAT class minimum of C(alpha,5)), crossings with 4+1/sqrt2 and V by
linear interpolation, and a LaTeX table tex/alpha_table.tex.  Also writes runs/alpha_witnesses.jsonl (the minimising
witness per alpha, with X) for the independent re-check by check_s6.py."""
import json, math
from collections import defaultdict

D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout'
CROSS = 4 + 1 / math.sqrt(2)
V = 11689 / 2500
U = 4.675530093604550951634

best = {}
fam_rows = defaultdict(dict)
for fn in ('alpha_cont.jsonl', 'e1_clamp.jsonl', 'alpha_cont2.jsonl', 'burns_clamp.jsonl'):
    try:
        lines = open(D + '/runs/' + fn).readlines()
    except FileNotFoundError:
        continue
    for l in lines:
        r = json.loads(l)
        if r.get('kind') == 'done' or not r.get('feasible') or not r.get('in_class'):
            continue
        a = r['alpha']
        fam = r['family'] + ('' if 'j' not in r else '[j=%d]' % r['j']) + ('' if 'variant' not in r else '{%s}' % r['variant'][10:])
        if a not in fam_rows[fam] or r['L'] < fam_rows[fam][a]:
            fam_rows[fam][a] = r['L']
        if a not in best or r['L'] < best[a]['L']:
            best[a] = r

alphas = sorted(best)
print('alpha  minL  family  tau(top 8)')
for a in alphas:
    r = best[a]
    fam = r['family'] + ('' if 'j' not in r else '[j=%d]' % r['j'])
    print('%6.2f %.9f %-22s %s' % (a, r['L'], fam, r['tau_sorted'][:8]))


def crossing(level):
    """largest alpha below which min L > level ... report first alpha (increasing) where minL <= level and the
    interpolated crossing with the previous grid point"""
    prev = None
    for a in alphas:
        L = best[a]['L']
        if L <= level:
            if prev is None:
                return a, None
            a0, L0 = prev
            return a, a0 + (a - a0) * (L0 - level) / (L0 - L)
        prev = (a, L)
    return None, None


a1, _ = crossing(CROSS - 1e-7)
a2, _ = crossing(V)


def fam_crossing(level):
    """per branch: interpolated alpha where the branch curve L(alpha) crosses 'level' from above (alpha increasing);
    returns the smallest such alpha over all branches (a branch counts only if it has points on both sides)."""
    out = {}
    for fam, pts in fam_rows.items():
        al = sorted(pts)
        for a0, a1_ in zip(al, al[1:]):
            L0, L1 = pts[a0], pts[a1_]
            if L0 > level >= L1:
                out[fam] = a0 + (a1_ - a0) * (L0 - level) / (L0 - L1)
                break
    return out


x1 = fam_crossing(CROSS - 1e-7)
x2 = fam_crossing(V)
print('first grid alpha with witness below 4+1/sqrt2:', a1, ' per-branch interpolated crossings:', x1)
print('first grid alpha with witness below V:', a2, ' per-branch interpolated crossings:', x2)
x1 = min(x1.values()) if x1 else None
x2 = min(x2.values()) if x2 else None
print('alpha* ~', x1, '  alpha_V ~', x2)

with open(D + '/runs/alpha_witnesses.jsonl', 'w') as f:
    for a in alphas:
        f.write(json.dumps(best[a]) + '\n')

rowsel = [a for a in alphas if a in (15.0, 20.0, 22.0, 24.0, 25.0, 25.5, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0, 32.0, 33.0,
                                     34.0, 35.0, 36.0, 37.0, 37.5, 38.0, 38.5, 39.0, 39.5, 39.8)]
# monotone envelope: the class C(alpha,5) grows with alpha and always contains the cross, so
# env(alpha) = min(cross, min over alpha' <= alpha of best(alpha')) is an upper bound for the class minimum.
env = {}
cur = (CROSS, None, None)
for a in alphas:
    r = best[a]
    if r['L'] < cur[0] - 1e-12:
        cur = (r['L'], r, a)
    env[a] = cur
with open(D + '/tex/alpha_table.tex', 'w') as f:
    f.write('\\begin{tabular}{rrrrl}\n\\toprule\n$\\alpha$ & best witness $L(\\alpha)$ & $L-(4+\\frac1{\\sqrt2})$ & $L-V$ & attained by\\\\\n\\midrule\n')
    for a in rowsel:
        L, r, a_src = env[a]
        if r is None or abs(L - CROSS) < 1e-7:
            fam = 'cross family'
        else:
            fam = r['family'] + ('' if 'j' not in r else ' ($j=%d$)' % r['j'])
            if a_src != a:
                fam += ' (witness at $%g^\\circ$)' % a_src
        f.write('%g$^\\circ$ & %.6f & %+.6f & %+.6f & %s\\\\\n' % (a, L, L - CROSS, L - V, fam))
    f.write('\\bottomrule\n\\end{tabular}\n')
print('envelope:', {str(a): round(env[a][0], 6) for a in rowsel})
print('families:', {k: len(v) for k, v in fam_rows.items()})
json.dump(dict(alpha_star_grid=a1, alpha_star_interp=x1, alpha_V_grid=a2, alpha_V_interp=x2,
               per_alpha={str(a): best[a]['L'] for a in alphas}),
          open(D + '/runs/alpha_summary.json', 'w'), indent=1)
