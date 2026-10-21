"""xa_c2d_negctl.py -- full-pipeline negative control for xa_c2d.py: the certifier must FAIL on a
relaxation that is known to be nonempty.

Instance: the HOME-class pattern (0,0),(1,1),(2,2) with tilt boxes containing the four tilts of the
exact level-A witness W-H (40.21, 13.91, 3.67, 1.72 deg), and with the RS tests switched off (level A
= container + disjointness + occupied boxes only).  W-H is an exact point of this relaxation
(xa_witness.py), so a sound certifier cannot PASS; the expected output is FAIL with an unrefuted
cell (at the minimal width).  To keep the run short the stage-1 grid of each square is restricted to
a window of +-1/64 around the W-H centre (the restricted relaxation still contains W-H).
prints XA_C2D_NEGCTL PASS (meaning: the certifier correctly FAILED)
"""
from fractions import Fraction as Fr
import time, json, os
import xa_c2d

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    holes = [(0, 0), (1, 1), (2, 2)]
    boxes = [(Fr(40), Fr(161, 4)), (Fr(55, 4), Fr(14)), (Fr(7, 2), Fr(15, 4)), (Fr(3, 2), Fr(7, 4))]
    X = xa_c2d.C2D(holes, boxes, 7, 9)
    W = json.load(open(os.path.join(HERE, '..', 'c13-residual', 'witness_H_levelA.json')))['squares']
    G = xa_c2d.G
    def grid_axis(i, axis):
        v = Fr(W[i]['x' if axis == 0 else 'y'])
        lo = int((v - Fr(1, 64)) * G); hi = int((v + Fr(1, 64)) * G)
        cells = []; a = lo
        while a < hi:
            b = min(hi, a + X.r0); cells.append((a, b)); a = b
        return cells
    def tuples(R):
        axis = 0 if R is X.RSc else 1
        cells = [grid_axis(i, axis) for i in range(4)]
        trie = {}; count = [0]
        def rec(i, node):
            for c in cells[i]:
                if i == 3:
                    node[c] = None; count[0] += 1
                else:
                    ch = {}; rec(i + 1, ch); node[c] = ch
        rec(0, trie)
        return trie, count[0]
    X.tuples = tuples
    for R in (X.RSr, X.RSc):
        R.offset = 0; R.mask = 0          # RS switched off: level-A relaxation
    t = time.time()
    ok, bad = X.run()
    print('certifier result on a NONEMPTY relaxation:', 'PASS (WRONG)' if ok else 'FAIL (correct)', X.stats, 'secs %.1f' % (time.time() - t))
    if bad:
        print('  unrefuted cell:', [(sg, lev, idx, (round(xc[0] / xa_c2d.G, 4), round(xc[1] / xa_c2d.G, 4)), (round(yc[0] / xa_c2d.G, 4), round(yc[1] / xa_c2d.G, 4))) for (sg, lev, idx, xc, yc) in bad])
    print('XA_C2D_NEGCTL', 'PASS' if not ok else 'FAIL')

if __name__ == '__main__':
    main()
