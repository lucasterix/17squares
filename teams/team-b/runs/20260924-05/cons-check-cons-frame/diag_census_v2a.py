"""diag_census_v2a.py -- DIAGNOSTIC REPLAY of the producer's float census functions (lib/frame_geom_v1.py, imported
read-only with bytecode writing disabled) on the two L3 exports; not part of the independent checker.
usage: python diag_census_v2a.py > logs/diag_census_v2a.json
"""
import sys, os, json, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
sys.path.insert(0, os.path.join(OBJ, 'lib'))
import frame_geom_v1 as G
from fractions import Fraction as F
R = os.path.normpath(os.path.join(HERE, '..', '..', '20260923-01', 'cons-lpx', 'exact'))
out = {}
for fn, cores in (('V2a-S971_ref_4p67857483.exact.json', ([9, 10, 11, 13, 14, 15, 16], [9, 11, 12, 13, 14, 15, 16])),
                  ('S971P_ref_4p67857483.exact.json', ([9, 10, 11, 13, 14, 15, 16], [9, 10, 12, 13, 14, 15, 16]))):
    d = json.load(open(os.path.join(R, fn)))
    L = float(F(d['L']))
    sqs = [(float(F(s['x'])), float(F(s['y'])), math.atan2(float(F(s['sin'])), float(F(s['cos'])))) for s in d['squares']]
    rows = {}
    for core_idx in cores:
        core = [sqs[i] for i in core_idx]
        intr = G.wall_caps_float(core, L, 1e-8)
        caps = {w: G.greedy_count_float(intr[w], 1.0, L - 1.0, 1e-8) for w in G.WALLS}
        vecs, gt = G.feasible_vectors_float(core, L, 10, 1e-8)
        rows[str(core_idx)] = {'all_corner_caps_float': caps, 'f10_vectors': vecs, 'G': gt,
                               'intrusions': {w: [[round(a, 9), round(b, 9)] for a, b in intr[w]] for w in intr}}
    cc = G.capacity_classify_float(L, sqs)
    out[fn] = {'cores': rows, 'capacity_relocatable': cc.get('relocatable_tilted'), 'core_after': cc.get('core_after_relocation')}
json.dump(out, sys.stdout, indent=1)
sys.stdout.write('\n')
