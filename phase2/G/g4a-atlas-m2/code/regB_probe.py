"""FLOAT probe: worst-vertex h-word margins (all 8 squares +-w, cells on) at hub angles in region B, to choose certificate windows."""
import sys, math, itertools, json
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from m2word import G, m2_angles, LINKS_H, SQ_H, D2R, U, F_chain


def vmin(w, b):
    best = math.inf
    for signs in itertools.product((-1, 1), repeat=len(SQ_H)):
        dev = {q: s * w for q, s in zip(SQ_H, signs)}
        best = min(best, G(m2_angles(b, dev=dev), LINKS_H, SQ_H, cells=True))
    return best


out = []
for bd, ws in ((38.5, (0.1,)), (38.0, (0.05,)), (37.5, (0.05, 0.02)), (37.0, (0.02, 0.01)), (36.5746, (0.01,)), (36.0, (0.02, 0.01)), (35.5, (0.05, 0.02)), (35.0, (0.1, 0.05))):
    for w in ws:
        v = vmin(w * D2R, bd * D2R)
        out.append(dict(hub=bd, w=w, F_minus_U=F_chain(bd * D2R) - U, V_minus_U=v - U))
        print('hub %.4f  w=%.3f  F-U=%.2e  worst-vertex V-U=%+.2e' % (bd, w, F_chain(bd * D2R) - U, v - U), flush=True)
json.dump(out, open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/runs/regB_probe.json', 'w'), indent=1)
