"""Negative control of the PRIMARY branch and bound: oversized windows must NOT be certified.
(a) pocket, slab [50.25, 50.5] deg, window 0.8 deg (contains (b_B, r6 = +0.6 deg) where G_pocket < U), orthants
    64 (r6 >= 0, rest <= 0), 127 (all >= 0), 96, 0 (all <= 0): each root must end with status 'below' (a node centre with
    float LP value < target, which can never be certified) or at least not 'ok'.
(b) chain, slab [50.5, 50.75] deg, window 0.8 deg, orthants 16 (r2 >= 0), 31, 0.
Writes runs/nc_primary.json (with a LaTeX sentence for the report)."""
import sys, os, json, time
from fractions import Fraction as F
os.environ['S42_KAPPA_BB'] = '139622/10000000'   # >= sin(0.8 deg) = 0.0139621800...
os.environ['S42_KAPPA_FF'] = '279217/10000000'   # >= sin(1.6 deg) = 0.0279216387...
sys.path.insert(0, '.')
import geom, bb

res = []
t0 = time.process_time()
for sub, slab, orths in (('pocket', 21, (64, 127, 96, 0)), ('chain', 0, (16, 31, 0))):
    for o in orths:
        lo, hi = bb.root_box(sub, slab, o, F(4, 5))
        st, tree, stats = bb.certify_root(sub, lo, hi, bb.U_HI + bb.MU_P, max_nodes=4000)
        r = dict(sub=sub, slab=slab, orth=o, status=st, nodes=stats['nodes'], below=stats.get('below'))
        res.append(r)
        print(r, flush=True)
ok = all(r['status'] != 'ok' for r in res)
nb = sum(1 for r in res if r['status'] == 'below')
tex = ('Primary negative control (\\texttt{code/nc\\_primary.py}): with the oversized window $0.8^\\circ$ on the handover '
       'slabs (pocket $[50.25^\\circ,50.5^\\circ]$, orthants 64, 127, 96, 0; chain $[50.5^\\circ,50.75^\\circ]$, orthants 16, 31, 0) '
       'no root is certified: %d of %d roots stop at a node centre with float LP value below $T_1$ (e.g.\\ near $r_6=+0.6^\\circ$, '
       'where $G_{\\rm pocket}=U-1.4\\cdot10^{-4}$), the others hit the node cap. %s' %
       (nb, len(res), 'Behaves as required.' if ok else '\\textbf{MISBEHAVED}.'))
json.dump(dict(results=res, all_refused=ok, cpu_s=time.process_time() - t0, tex=tex), open('../runs/nc_primary.json', 'w'),
          indent=1, default=str)
print('all refused:', ok, 'below:', nb, 'cpu %.1f' % (time.process_time() - t0))
sys.exit(0 if ok else 1)
