"""Build the final tables (LaTeX + Markdown) from runs/search_table.json, runs/final_census.json and the ranking
spec below.  Writes tex/tables.tex and runs/ranking.md, runs/ranking.json."""
import json, math
from fractions import Fraction as F
U = 4.675530093604550951634
V = 11689 / 2500
S = {r['cls']: r for r in json.load(open('../runs/search_table.json'))}
C = {r['name']: r for r in json.load(open('../runs/final_census.json'))}
cert = {}
for k, fn in (('corner:10:0.5', 'cert_corner_10_05_ub'), ('wall:2:5:0.1', 'cert_wall_2_5_0_1_ub'),
              ('band:6:30:3', 'cert_band_6_30_3_ub'), ('frame:10:45.01:0.2', 'cert_frame_10_45_01_0_2_ub'),
              ('cpoint:20:0', 'cert_cpoint_20_ub'), ('central:20:1.6', 'cert_central_20_1_6_ub'),
              ('band:10:30:2', 'cert_band_10_30_k2_burns'), ('afar:1:0.3', 'cert_afar_1_0_3_ub')):
    try:
        cert[k] = float(F(json.load(open('../certs/%s.json' % fn))['L'])) - U
    except Exception:
        pass

RANK = [
    # key, lemma, census name, share proxy (-log10), what it removes, proof route, cost guess
    ('cpoint:20:0', 'CENTRE-STEEP$(20^\\circ)$: the centre $(L/2,L/2)$ is interior to a square with $\\tau>20^\\circ$',
     'CENTRE-STEEP(20deg)', 0.3,
     'pins one steep square (centre in a unit region around $(L/2,L/2)$); kills hollow-centre and axis-centre layouts',
     'far-field B\\&B at level $4+1/\\sqrt2-\\varepsilon$, jointly with SIX-TILT$(25^\\circ)$ and FULL-RING (same cross floor)',
     '$\\ge 10^2$--$10^3$ CPU-h (VERMUTUNG)'),
    ('central:20:1.6', 'CENTRAL-FAR$(20^\\circ,1.6)$: no square with $\\tau\\le20^\\circ$ has its centre within $1.6$ of $(L/2,L/2)$',
     'CENTRAL-FAR(20deg,1.6)', 2.3,
     'removes $60\\%$ of the centre domain of every near-axis square (the core is steep)',
     'same far-field B\\&B; branch on the offending square first', '$\\ge 10^2$--$10^3$ CPU-h (VERMUTUNG)'),
    ('afar:10:0.5', 'AXIS-ON-FRAME$(10^\\circ,0.5)$: every square with $\\tau\\le10^\\circ$ has a wall gap $\\le0.5$',
     'AXIS-ON-FRAME(10deg,0.5)', 2.0,
     'confines all near-axis squares to the frame strip (centre within $1.0$--$1.2$ of a wall)',
     'far-field B\\&B; note $(1^\\circ,0.3)$ fails at Burns ($+0.0021$)', '$\\ge10^3$ CPU-h (VERMUTUNG)'),
    ('frame:10:45.01:0.2', 'FRAME-ANY$(10,0.2)$: $\\ge10$ squares have a wall gap $\\le0.2$',
     'FRAME-ANY(10,0.2)', 3.2,
     'at most $7$ squares in the interior $[0.2,L-0.2]^2$ region; ring of $\\ge10$',
     'B\\&B on the violation class (8 interior squares); strip-capacity lemmas (repo FULL-COLUMN-FENCE) as node bounds',
     '$\\ge10^3$ CPU-h (VERMUTUNG)'),
    ('corner:10:0.5', 'CORNER-AXIS$(10^\\circ,1/2)$: every corner has a square with $\\tau\\le10^\\circ$ within Chebyshev distance $1/2$',
     'CORNER-AXIS(10deg,0.5)', 4.7,
     'four near-axis corner squares in $1/2\\times1/2$ boxes (12 of 51 coordinates boxed)',
     'B\\&B (corner square pinned, 16 free); class-conditioned charge not promising above $4.66$',
     '$\\ge10^3$--$10^4$ CPU-h (VERMUTUNG)'),
    ('band:6:30:3', 'TILT-DICHOTOMY$(6^\\circ,30^\\circ;2)$: at most $2$ tilts in $(6^\\circ,30^\\circ)$',
     'TILT-DICHOTOMY(6,30;m=2)', 3.3,
     'every square but two has $\\tau\\in[0,6]\\cup[30,45]$ ($21^\\circ$ of $45^\\circ$)',
     'angle-interval B\\&B (S2 engine with tilt splits); the two exceptions cover Burns\' free squares',
     '$\\ge10^4$ CPU-h (VERMUTUNG)'),
    ('wall:2:5:0.1', 'WALL-AXIS-MIN$(2,5^\\circ,0.1)$: every wall has $\\ge2$ squares with $\\tau\\le5^\\circ$ and gap $\\le0.1$',
     'WALL-AXIS-MIN(2,5deg,0.1)', 11.7,
     'eight wall slots with near-axis squares (corners may count twice)',
     'B\\&B; implied by CORNER-AXIS$(5^\\circ,0.1)$, which is false at $V$', '$\\ge10^4$ CPU-h (VERMUTUNG)'),
]


def fm(x):
    return '%.4f' % x if x is not None else '--'


def main():
    rows = []
    for key, lemma, cname, share, removes, route, cost in RANK:
        s = S.get(key, {})
        c = C.get(cname, {})
        rows.append(dict(key=key, lemma=lemma, margin_U=s.get('margin_U'), margin_V=s.get('margin_V'),
                         chains=s.get('valid'), within1e4=s.get('within1e4'), seeds1e3=s.get('seedlevels1e3'),
                         exact_ub=cert.get(key), data_margin=c.get('data_margin'),
                         frac=[c.get('frac_0.01'), c.get('frac_0.02'), c.get('frac_0.05')],
                         share=share, removes=removes, route=route, cost=cost))
    json.dump(rows, open('../runs/ranking.json', 'w'), indent=1)
    tex = ['\\begin{table}[p]\\centering\\scriptsize', '\\begin{tabular}{p{0.2\\textwidth}p{0.075\\textwidth}p{0.07\\textwidth}p{0.1\\textwidth}p{0.05\\textwidth}p{0.17\\textwidth}p{0.17\\textwidth}p{0.08\\textwidth}}',
           '\\toprule', 'lemma & FLOAT margin over $U$ (chains) & exact UB of margin & data fraction $\\le U{+}0.01/0.02/0.05$ & $-\\log_{10}$ share & what it removes & proof route & cost guess\\\\', '\\midrule']
    md = ['| rank | lemma | FLOAT margin over U (search; chains) | exact upper bound of margin | data: fraction satisfied at U+0.01/0.02/0.05 | -log10 retained (proxy) | removes | proof route | cost guess |',
          '|---|---|---|---|---|---|---|---|---|']
    for n, r in enumerate(rows, 1):
        fr = '/'.join('%.3f' % f if f is not None else '-' for f in r['frac'])
        tex.append('%d. %s & %s (%s) & %s & %s & %.1f & %s & %s & %s\\\\' % (
            n, r['lemma'], fm(r['margin_U']), r['chains'], fm(r['exact_ub']), fr, r['share'], r['removes'], r['route'], r['cost']))
        plain = lambda t: t.replace('$', '').replace('\\circ', ' deg').replace('\\le', '<=').replace('\\ge', '>=').replace('\\tau', 'tau').replace('\\times', 'x').replace('\\&', '&').replace('\\sqrt2', 'sqrt2').replace('\\varepsilon', 'eps').replace('\\cup', 'u').replace('\\%', '%').replace('\\', '')
        md.append('| %d | %s | %s (%s) | %s | %s | %.1f | %s | %s | %s |' % (
            n, plain(r['lemma']), fm(r['margin_U']), r['chains'], fm(r['exact_ub']), fr, r['share'], plain(r['removes']),
            plain(r['route']), plain(r['cost'])))
    tex += ['\\bottomrule', '\\end{tabular}',
            '\\caption{Ranked candidate global structure lemmas. Margins are FLOAT class minima of the violation classes '
            'minus $U$ (upper bounds in the numerical sense); ``exact UB'' is an exact upper bound on the class-minimum '
            'margin from a certificate (VERIFIZIERT-EXAKT). The share proxy is $-\\log_{10}$ of the retained probability '
            'under a naive product measure (independent uniform centres and tilts), a crude indicator only.}\\label{tab:rank}',
            '\\end{table}']
    open('../tex/tables.tex', 'w').write('\n'.join(tex) + '\n')
    open('../runs/ranking.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
