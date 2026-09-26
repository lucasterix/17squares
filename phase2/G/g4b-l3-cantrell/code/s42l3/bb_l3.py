"""COST PROBE only (not a production run): primary B&B roots for the L3 pocket network (node test of S4.2, verbatim).
Roots: (t, g) slab [t0, t0+s] x [g0, g0+s] times orthants of the 10 deviation parameters (bit (9-k) = sign of param k)."""
import sys, json, time
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, rig
from bb_s42_orig import certify_root, U_HI, MU_P
DEV = geom.SUB['l3h']['params'][2:]
t0, g0, s = F(sys.argv[1]), F(sys.argv[2]), F(sys.argv[3])
orths = [int(x) for x in sys.argv[4].split(',')]
w = geom.W_DEG
for o in orths:
    lo = {'t': t0, 'g': g0}; hi = {'t': t0 + s, 'g': g0 + s}
    for k, nm in enumerate(DEV):
        bit = (o >> (len(DEV) - 1 - k)) & 1
        lo[nm], hi[nm] = (F(0), w) if bit else (-w, F(0))
    c0 = time.process_time()
    status, tree, st = certify_root('l3h', lo, hi, U_HI + MU_P, 400)
    print('orth %4d %s nodes %d leaves %d tests %d lps %d min_tot %.6f cpu %.1f s' % (o, status, st['nodes'], st['leaves'], st['tests'], st['lps'], st.get('min_tot', 0), time.process_time() - c0), flush=True)
