"""Required-failure control ON THE CERTIFICATE (Team B adversary h16w-adv, run 20260923-01).

The producer's exact relaxation witnesses A and B (fifteen axis unit squares + two disjoint free
open disks of radius 1/2 at L = 467/100 < V; rebuilt here from the statement in H16W_results.tex
and validated exactly with the adversary's own geometry) satisfy every rule of RS+ when the
square Z is replaced by its inscribed disk (h = 0, so (K) holds; (O) holds because the disks are
disjoint; (G),(V1),(V2),(E) hold because their proofs only use that the two open objects miss the
fifteen narrow interiors and each other).  Hence, if the adversary verifier's Z-membership test
is replaced by the inscribed-disk test, EVERY leaf of cert_w1050 whose closed cell contains such a
parameter (p, c, 0) MUST be rejected.  A pass would expose a soundness defect of the lemma
implementation.  With the true (full-body) Z test the same leaves pass, which shows that the
certificate uses Z's body beyond its inscribed disk exactly where the relaxation lives.

usage: python teams/team-b/runs/20260923-01/h16w-adv/adv_zdisk_control.py teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz
expected last line: ADV H16W ZDISK CONTROL PASS
"""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as av            # noqa: E402
import adv_lemma_control as lc     # noqa: E402  (own exact geometry: Sq, Disk, sep, dist2)

V = av.V
LW = Fr(467, 100)


def witness_A():
    g = Fr(67, 100)
    cols = [Fr(0), Fr(1), 2 + g, 3 + g]
    sq = [lc.Sq(x + lc.HALF, y + lc.HALF, Fr(0), 'A%s%s' % (x, y)) for x in cols for y in cols if (x, y) != (1, 1)]
    return sq, (Fr(3, 2), Fr(3, 2)), (2 + Fr(259, 1250), 2 + Fr(259, 1250))


def witness_B():
    L = LW
    sq = [lc.Sq(x + lc.HALF, y + lc.HALF, Fr(0), 'B') for x in (Fr(0), Fr(1), Fr(2), L - 1) for y in (Fr(0), Fr(1), Fr(2))]
    sq += [lc.Sq(x + lc.HALF, L - 1 + lc.HALF, Fr(0), 'B') for x in (Fr(0), Fr(1), Fr(2))]
    return sq, (Fr(69, 20), Fr(69, 20)), (L - lc.HALF, L - lc.HALF)


def validate(sq, d1, d2):
    av.req(len(sq) == 15, '15 squares')
    for Q in sq:
        for (x, y) in Q.verts():
            av.req(0 <= x <= LW and 0 <= y <= LW, 'square outside [0,467/100]^2')
    for i in range(15):
        for j in range(i + 1, 15):
            av.req(lc.sep(sq[i], sq[j]), 'squares overlap')
    for (px, py) in (d1, d2):
        av.req(lc.HALF <= px <= LW - lc.HALF and lc.HALF <= py <= LW - lc.HALF, 'disk outside')
        for Q in sq:
            av.req(lc.dist2_point_square(Q, px, py) >= lc.QU, 'disk meets a square')
    av.req((d1[0] - d2[0]) ** 2 + (d1[1] - d2[1]) ** 2 >= 1, 'disks overlap')


def normalise(p, c):
    """D4 map of [0,V]^2 of Theorem PR(a) applied to (p, c)"""
    (px, py), (cx, cy) = p, c
    if px > V / 2:
        px, cx = V - px, V - cx
    if py > V / 2:
        py, cy = V - py, V - cy
    if px > py:
        px, py, cx, cy = py, px, cy, cx
    return (px, py, cx, cy, Fr(0))


def containing_leaves(d, par):
    L, HM = av.fr(d['L']), av.fr(d['HM'])
    root = ((Fr(1, 2), L / 2), (Fr(1, 2), L / 2), (Fr(1, 2), L - Fr(1, 2)), (Fr(1, 2), L - Fr(1, 2)), (-HM, HM))
    codes = d['codes']
    out = []
    todo = [root]
    pos = li = 0
    while todo:
        iv = todo.pop()
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            if all(a <= v <= b for (a, b), v in zip(iv, par)):
                out.append((li, av.Cell(*iv)))
            li += 1
        else:
            dd = 'abcde'.index(ch)
            a, b = iv[dd]
            mid = (a + b) / 2
            lo, hi = list(iv), list(iv)
            lo[dd], hi[dd] = (a, mid), (mid, b)
            todo.append(tuple(hi))
            todo.append(tuple(lo))
    return out


def main(argv):
    d = av.load(argv[1])
    G = av.Geo(av.fr(d['w1']), av.fr(d['L']), int(d['NS']), int(d['NL']), av.fr(d['HM']), av.fr(d['H1']), int(d['NT']))
    true_memZ = av.memZ

    def disk_memZ(cell, q):
        qx, qy = q
        return all((qx - x) ** 2 + (qy - y) ** 2 < av.QU for (x, y) in cell.cc)
    total = 0
    for name, wit in (('A', witness_A), ('B', witness_B)):
        sq, d1, d2 = wit()
        validate(sq, d1, d2)
        for (p, c) in ((d1, d2), (d2, d1)):
            par = normalise(p, c)
            av.req(par[0] <= par[1] <= V / 2 and par[0] >= Fr(1, 2), 'normalised p not in Phi')
            leaves = containing_leaves(d, par)
            av.req(len(leaves) >= 1, 'parameter not covered by any leaf')
            for li, cell in leaves:
                w = d['witnesses'][li]
                av.memZ = true_memZ
                av.check(G, cell, w)              # passes with the full body of Z
                av.memZ = disk_memZ
                try:
                    av.check(G, cell, w)
                except av.AdvError as e:
                    print('witness %s, D at %s: leaf %d (%s) REJECTED under inscribed-disk Z (%s)'
                          % (name, tuple(str(v) for v in par[:2]), li, w[0], e))
                    total += 1
                    continue
                finally:
                    av.memZ = true_memZ
                raise av.AdvError('leaf %d witness %s ACCEPTED under inscribed-disk semantics at a satisfiable '
                                  'relaxation parameter: soundness defect' % (li, w[0]))
    print('%d leaves containing relaxation parameters, all rejected under inscribed-disk Z, all pass with full Z'
          % total)
    print('ADV H16W ZDISK CONTROL PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
