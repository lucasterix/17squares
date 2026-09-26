"""a4-lemmas SLOT step 3c (FLOAT, rigorous-by-construction bounds): SAT-branch validity on every surviving cell of
step 3b for the pairs (2,6),(3,13),(12,13),(4,8),(4,16): every edge line that is NOT E1-tight (identified by owner and
normal direction) must certainly fail (some vertex certainly on the wrong side) for all poses in the cell and all
core perturbations of radius rho.  Negative control: the E1-tight lines must NOT be certainly failing on the cell
containing the E1 pose.  Usage: python slot_step3c.py cells_step3b.npz rho"""
import numpy as np, sys, json
from geom import Z0
G = np.load(sys.argv[1]); RHO = float(sys.argv[2])
S2 = np.sqrt(2); W = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)/2; MARG = 1e-9
TB = Z0[2]
# tight normals at E1: (owner 'Q' or 'C', normal angle)
PAIRS = {('2', 6): [('Q', np.pi/2), ('C', -np.pi/2)],
         ('13', 3): [('C', TB - np.pi/2), ('Q', TB + np.pi/2)],
         ('13', 12): [('Q', TB - np.pi/2)],
         ('4', 8): [('C', TB - np.pi/2), ('Q', TB + np.pi/2)],
         ('4', 16): [('Q', TB - np.pi/2)]}
def angdist(a, b): return np.abs(((a - b + np.pi) % (2*np.pi)) - np.pi)
out = {}; allok = True
for (sq, c), tight in PAIRS.items():
    M = G[sq]
    xc = (M[:, 0] + M[:, 1])/2; yc = (M[:, 2] + M[:, 3])/2; tc = (M[:, 4] + M[:, 5])/2
    hx = (M[:, 1] - M[:, 0])/2; hy = (M[:, 3] - M[:, 2])/2; ht = (M[:, 5] - M[:, 4])/2
    bx, by, bt = Z0[3*c], Z0[3*c+1], Z0[3*c+2]; rho = RHO
    cth, sth = np.cos(tc), np.sin(tc)
    QV = np.stack([xc[:, None] + W[:, 0]*cth[:, None] - W[:, 1]*sth[:, None], yc[:, None] + W[:, 0]*sth[:, None] + W[:, 1]*cth[:, None]], -1)
    R = np.array([[np.cos(bt), -np.sin(bt)], [np.sin(bt), np.cos(bt)]]); VB = np.array([bx, by]) + W @ R.T
    bad = np.zeros(len(M), bool); nnontight = 0; tight_fail = np.zeros(len(M), bool)
    # lines of C
    for m in range(4):
        ang = bt + m*np.pi/2; nx, ny = np.cos(ang), np.sin(ang)
        g0 = (QV[..., 0] - bx)*nx + (QV[..., 1] - by)*ny - 0.5
        D = np.hypot(QV[..., 0] - bx, QV[..., 1] - by) + (hx + hy + (S2/2)*ht)[:, None] + S2*rho
        e = (abs(nx) + rho)*hx[:, None] + (abs(ny) + rho)*hy[:, None] + (S2/2)*ht[:, None] + rho*(abs(nx) + abs(ny) + 2*rho) + rho*D
        fails = ((g0 + e) < -MARG).any(-1)
        is_tight = any(o == 'C' and angdist(ang, a) < 0.5 for o, a in tight)
        if is_tight: tight_fail |= fails
        else: bad |= ~fails; nnontight += 1
    # lines of Q (angle per cell)
    for m in range(4):
        ang = tc + m*np.pi/2; nx, ny = np.cos(ang), np.sin(ang)
        g0 = (VB[None, :, 0] - xc[:, None])*nx[:, None] + (VB[None, :, 1] - yc[:, None])*ny[:, None] - 0.5
        D = np.hypot(VB[None, :, 0] - xc[:, None], VB[None, :, 1] - yc[:, None]) + (hx + hy)[:, None] + 2.2*rho
        e = ((abs(nx) + ht)*hx + (abs(ny) + ht)*hy)[:, None] + D*ht[:, None] + (rho*(abs(nx) + abs(ny) + 2*ht) + (S2/2)*rho)[:, None]
        fails = ((g0 + e) < -MARG).any(-1)
        is_tight = np.zeros(len(M), bool)
        for o, a in tight:
            if o == 'Q': is_tight |= angdist(ang, a) < 0.5
        tight_fail |= fails & is_tight
        bad |= ~fails & ~is_tight
    # negative control: the cell containing the E1 pose of the slot square must not have a tight line certainly failing
    e1 = {'2': 2, '4': 4, '13': 13}[sq]; ex, ey = Z0[3*e1], Z0[3*e1+1]; et = ((Z0[3*e1+2] + np.pi/4) % (np.pi/2)) - np.pi/4
    has = (M[:, 0] <= ex) & (ex <= M[:, 1]) & (M[:, 2] <= ey) & (ey <= M[:, 3]) & (M[:, 4] <= et) & (et <= M[:, 5])
    neg_ok = bool(has.any() and not tight_fail[has].any())
    out["%s-%d" % (sq, c)] = dict(cells=int(len(M)), cells_with_undecided_nontight_line=int(bad.sum()), E1_cell_present=bool(has.any()), negative_control_ok=neg_ok)
    allok &= (not bad.any())
    print(sq, c, out["%s-%d" % (sq, c)])
print("RESULT", "PASS" if allok else "FAIL"); json.dump(out, open(sys.argv[1].replace('.npz', '_step3c.json'), 'w'), indent=1)
sys.exit(0 if allok else 1)
