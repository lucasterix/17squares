"""Print the minimal translational structures of a basin as force graphs (FLOAT)."""
import sys, json, math, numpy as np
sys.dont_write_bytecode = True
from run_census import load_items, sq_type, dir_angle
from cclib import *
ids = sys.argv[1:]
for it in load_items(4.75):
    if it['id'] not in ids: continue
    P, L, w, h = normalize(np.array(it['P'], float)); n = 17
    tilts = [signed_tilt_deg(t) for t in P[:, 2]]
    rows = contact_rows(P, L, 1e-7); dvec = dil_weights(P, L, rows); M = L / dvec
    nonvv = np.array([q for q in range(len(rows)) if not rows[q]['vv']], int)
    A = build_A(rows, n, 'trans'); e = e_vec(n, 'trans')
    lam, pos = max_support(A, e, cols=nonvv); cols = np.where(pos)[0]
    sols, st = minimal_supports(A, e, rows, n, M, cols, max_sol=6, extra=6)
    print('=====', it['id'], '%.7f' % L, 'squares:', ' '.join('%d:%s%.1f@(%.2f,%.2f)' % (i, sq_type(tilts[i]), tilts[i], P[i,0], P[i,1]) for i in range(n)))
    for S, lamS in sols:
        colsS = rows_within(rows, S, cols)
        # a vertex (basic) solution inside S: minimise sum lam (gives sparse support)
        from scipy.optimize import linprog
        rr = linprog(np.ones(len(colsS)), A_eq=A[:, colsS], b_eq=e, bounds=[(0, None)] * len(colsS), method='highs')
        lv = np.zeros(len(rows)); lv[colsS] = rr.x
        print('  structure', S, 'size', len(S))
        for q in np.where(lv > 1e-9)[0]:
            r = rows[q]
            share = lv[q] * dvec[q] / L
            if r['kind'] == 'wall':
                print('     wall %s -> %d   force %.4f dir %.2f  share %.3f  at (%.3f,%.3f)' % (r['wall'], r['sq'][0], lv[q], dir_angle(r['nrm']), share, r['pt'][0], r['pt'][1]))
            else:
                print('     %d -> %d   force %.4f dir %.2f  share %.3f  at (%.3f,%.3f)' % (r['sq'][1], r['sq'][0], lv[q], dir_angle(r['nrm']), share, r['pt'][0], r['pt'][1]))
