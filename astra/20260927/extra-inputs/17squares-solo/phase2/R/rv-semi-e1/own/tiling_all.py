"""rv-semi-e1: own tiling check of all node-certificate runs (uses only box_of/tiling of spot.py; no replay)."""
import sys, os, json, glob
from fractions import Fraction as F
from fractions import Fraction
import numpy as np
sys.argv = ['x']
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spot.py')).read()
exec(src.split('# ----------------------------------------------------------------------------- boxes and tiling (own)')[1].split('# ----------------------------------------------------------------------------- replay')[0])
S = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s13-semi/data'
runs = [('main0','leaves',F(3,100),None),('g0100','level',F(3,100),F(1,100)),('g0125','level',F(3,100),F(1,80)),('g0150','level',F(3,100),F(3,200)),
        ('g0175','level',F(3,100),F(7,400)),('g0200','level',F(3,100),F(1,50)),('g0225','level',F(3,100),F(9,400)),('g0250','level',F(3,100),F(1,40)),
        ('g0275','level',F(3,100),F(11,400)),('g0275h','level',F(3,100),F(11,400)),('g030','level',F(3,100),F(3,100)),
        ('main05','leaves',F(1,20),None),('g05_030','level',F(1,20),F(3,100)),('g05_030h','level',F(1,20),F(3,100))]
HC = F(9,1000); allok = True
for run, mode, D, dk in runs:
    boxes, paths, dls = [], [], set()
    for fn in sorted(glob.glob('%s/%s/shard_*.json' % (S, run))):
        m = json.load(open(fn))
        assert F(m['D']) == D and F(m['hinf']) == F(21,20)
        for lf in m['leaves']:
            lo, hi = box_of(lf['path'], D, HC)
            assert [str(x) for x in lo] == lf['lo'] and [str(x) for x in hi] == lf['hi']
            boxes.append((lo, hi)); paths.append(lf['path']); dls.add(lf['DL'])
    n = tiling(boxes, D, HC, with_central=(mode == 'level'))
    # journal consistency: inner leaves strictly inside (-dk, dk)^4 and fibre bound < dk
    jl = [json.loads(l) for l in open('%s/%s/journal.jsonl' % (S, run))]
    jpaths = {j['path'] for j in jl if j.get('closed')}
    inner_ok = True; ninner = 0
    if dk is not None:
        for j in jl:
            if j.get('inner_systems', 0) > 0:
                ninner += 1
                lo, hi = box_of(j['path'], D, HC)
                if not (all(max(abs(a), abs(b)) < dk for a, b in zip(lo, hi)) and j['max_fibre_bound'] < float(dk)):
                    inner_ok = False
    ok = (n == len(paths)) and (set(paths) == jpaths) and len(dls) == 1 and inner_ok
    allok &= ok
    print('%-9s %-6s leaves %4d tiling OK  journal leaves %4d match %s  DL %s  inner leaves %3d strictly inside %s' % (run, mode, n, len(jpaths), set(paths) == jpaths, list(dls)[0], ninner, inner_ok))
print('ALL OK' if allok else 'PROBLEM'); sys.exit(0 if allok else 1)
