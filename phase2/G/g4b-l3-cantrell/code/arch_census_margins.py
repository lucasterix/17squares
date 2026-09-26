"""FLOAT: for each catalogued basin containing a double arch (runs/arch_census.json), the arch-type data: frame tilts,
relative tilts of the parallel pairs, and the eight cell margins (distance of Delta_j inside the open cell F_j)."""
import sys, json, math
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code')
from wlib import DIR, om, unit
from arch_census import B, norm, d4
res = json.load(open(DIR + '/runs/arch_census.json'))
LK = [('L1', 0, 1, [(0, 1), (1, 1)], [(0, 0), (1, 0)]), ('L2', 1, 2, [(1, 1)], [(1, 0), (2, 0), (2, 1)]),
      ('L3', 2, 3, [(2, 1), (3, 1)], [(2, 0), (3, 0)]), ('L4', 3, 4, [(3, 1)], [(3, 0), (4, 0), (4, 1)]),
      ('L5', 8, 7, [(8, 1), (7, 1)], [(8, 0), (7, 0)]), ('L6', 7, 6, [(7, 1)], [(7, 0), (6, 0), (6, 1)]),
      ('L7', 6, 5, [(6, 0), (5, 0)], [(6, 1), (5, 1)]), ('L8', 5, 4, [(5, 0)], [(5, 1), (4, 0), (4, 1)])]
# labels in hit order: (s9, s3, s13, s15, s1, s16, s14, s4, s10) -> positions 0..8
out = []
def data_for(r, h):
    P, L = norm(np.array(B[r['idx']]['sq'], float))
    Q = d4(P, L, h['d4'])
    sq = h['sq']
    # representatives: frames near 0, 13/15 near 90 - tR, 14/16 near tL
    def rep(q, target):
        a = math.degrees(Q[q, 2])
        return a - 90 * round((a - target) / 90)
    phi = [rep(sq[0], 0), rep(sq[1], 0), rep(sq[2], 90 - h['tR']), rep(sq[3], 90 - h['tR']), rep(sq[4], 0),
           rep(sq[5], h['tL']), rep(sq[6], h['tL']), rep(sq[7], 0), rep(sq[8], 0)]
    ax = lambda k, i: unit(math.radians(phi[k] + 90 * i))
    mins = []
    for (nm, A, Bq, N, T) in LK:
        D = Q[sq[Bq], :2] - Q[sq[A], :2]
        rho = 0.5 * (1 + om(math.radians(phi[A] - phi[Bq])))
        m = min([rho - abs(ax(k, i) @ D) for (k, i) in T] + [ax(k, i) @ D + rho for (k, i) in N])
        mins.append(round(m, 4))
    fr = [round(phi[k], 4) for k in (0, 1, 4, 7, 8)]
    rel = (round(phi[3] - phi[2], 4), round(phi[5] - phi[6], 4))
    return dict(idx=r['idx'], L=r['L'], tR=h['tR'], tL=h['tL'], frame=fr, rel=rel, cell_margins=[float(x) for x in mins], sq=h['sq'], d4=h['d4'])


for r in res:
    best = max((data_for(r, h) for h in r['hits']), key=lambda d: min(d['cell_margins']))
    out.append(best)
    print('basin %3d L=%.6f tilts (%.3f,%.3f) frame %s rel %s min cell margin %.4f (%d hits) %s' % (best['idx'], best['L'], best['tR'], best['tL'],
          best['frame'], best['rel'], min(best['cell_margins']), r['nhits'], 'ARCH TYPE' if min(best['cell_margins']) > 0 else 'cells violated'))
json.dump(out, open(DIR + '/runs/arch_census_margins.json', 'w'), indent=1)
