"""FLOAT census: for every catalogued basin, does its side equal one of the closed-form word bounds evaluated at its own
angle groups?  H_C(tR, tL) (tilts t or 90-t of the groups), H_L3(theta, gamma), F_C(phi), F_L3(theta, gamma), and the
chain/pocket f, h of E1/Burns.  |L - bound| < 1e-9 counts as 'tight'."""
import sys, json, math, itertools
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from closed import H_C2, H_L3, F_C, F_L3
from wlib import DIR
B = json.load(open(DIR + '/data/basins_all_copy.json'))
B.sort(key=lambda r: r['L'])
def f_chain(b):
    c, s = math.cos(math.radians(b)), math.sin(math.radians(b)); return (3 + 2 * c + 3 * s) / (c + s)
def h_burns(b):
    c, s = math.cos(math.radians(b)), math.sin(math.radians(b)); return 1 + (s * c + s * s + 3 * s + 2 * c * c + 2 * c) / (1 + c * s)
out = []
for k, r in enumerate(B):
    L = r['L']
    raw = sorted(math.degrees(q[2]) % 90.0 for q in r['sq'])
    angs = []
    for a in raw:
        if min(a, 90 - a) < 1e-5:
            continue
        if not angs or abs(a - angs[-1]) > 1e-6:
            angs.append(a)
    cand = set()
    for a in angs:
        cand.update([a, 90 - a])
    hits = []
    for tR, tL in itertools.product(cand, repeat=2):
        if 0 < tR < 85 and 0 < tL < 85 and abs(H_C2(tR, tL) - L) < 1e-9:
            hits.append(('H_C', round(tR, 3), round(tL, 3), float('%.1e' % (L - H_C2(tR, tL)))))
    for th, ga in itertools.product(cand, repeat=2):
        if 0 < th < 85 and 0 < ga < 85:
            if abs(H_L3(th, ga) - L) < 1e-9:
                hits.append(('H_L3', round(th, 3), round(ga, 3)))
            if ga < th and abs(F_L3(th, ga) - L) < 1e-9:
                hits.append(('F_L3', round(th, 3), round(ga, 3)))
    for a in cand:
        if 45 <= a < 90 and abs(F_C(a) - L) < 1e-9:
            hits.append(('F_C', round(a, 3)))
        if 0 < a < 90 and abs(f_chain(a) - L) < 1e-9:
            hits.append(('f_chain', round(a, 3)))
        if 0 < a < 90 and abs(h_burns(a) - L) < 1e-9:
            hits.append(('h_burns', round(a, 3)))
    hits = sorted(set(hits))
    if hits:
        out.append(dict(idx=k, L=L, hits=hits))
        if L < 4.70:
            print('basin %3d L=%.6f  %s' % (k, L, hits))
print('basins with a tight closed-form word: %d of %d (listed: L < 4.70)' % (len(out), len(B)))
json.dump(out, open(DIR + '/runs/closed_census.json', 'w'), indent=1)
