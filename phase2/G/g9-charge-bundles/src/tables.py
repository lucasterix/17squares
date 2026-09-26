# tables.py -- g9: EXACT per-(interval, cell) minimum-charge tables of a bundle (PATH A, S8 engine_a).
#
# Bundle = Kleddamag-format certificate in unit-parent coordinates (L = T, A = 1), see design.export.
# For every interval I of the 2048-chain and every lower-left-quadrant cell q of the n x n tiling of
# [1/2, T-1/2]^2:   m[I][q] = min over centres c in (cell_q cap envelope_I) of F(core_I(c))   (exact integer).
# By the C4 symmetry of a D4-closed bundle (rotation by pi/2 keeps the orientation mod pi/2) the value of a
# cell equals that of its quadrant representative.  Output (json):
#   per-class signed tables  cls[kappa][k]      (k = j*n + i, orientation phi in [0,45deg] mod 90)
#   unsigned-tilt tables     uns[kappa][k] = min(cls[kappa][(i,j)], cls[kappa][(j,i)])
#   orientation-unknown      all[k] = min_kappa uns[kappa][k]
import sys, os, json, time, argparse, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
import numpy as np
from design import load_bundle_design
from common import chain, class_of_intervals, edges, quadrant_cells, c4_rep, CLASSES
from exact import ExactCells


def check_chain(cert, rows):
    ent = cert['entries']
    assert len(ent) == len(rows)
    for e, r in zip(ent, rows):
        assert Fr(e[0]) == r['a'] and Fr(e[1]) == r['b'] and Fr(e[2]) == r['t'] and Fr(e[3]) == r['B']


def assemble(n, per, rows, M, classes=None):
    """per: dict I -> list over quadrant cells (int or None). Returns dict of full tables.
    classes: subset of class indices computed (others: value 0 = trivial lower bound, flagged)."""
    Q = quadrant_cells(n)
    qi = {c: i for i, c in enumerate(Q)}
    cls_iv = class_of_intervals(rows)
    INF = None
    clsq = []
    for kap, lst in enumerate(cls_iv):
        v = []
        for q in range(len(Q)):
            if classes is not None and kap not in classes:
                v.append(0)
                continue
            assert all(I in per for I in lst), 'missing interval'
            vals = [per[I][q] for I in lst if per[I][q] is not None]
            v.append(min(vals) if vals else INF)
        clsq.append(v)
    def mn(*v):
        v = [z for z in v if z is not None]
        return min(v) if v else None
    full = [[clsq[kap][qi[c4_rep(i, j, n)]] for j in range(n) for i in range(n)] for kap in range(len(cls_iv))]
    uns = [[mn(full[kap][j * n + i], full[kap][i * n + j]) for j in range(n) for i in range(n)] for kap in range(len(cls_iv))]
    allt = [mn(*[uns[kap][k] for kap in range(len(cls_iv))]) for k in range(n * n)]
    return dict(n=n, M=M, classes=[c[0] for c in CLASSES], cls=full, uns=uns, all=allt,
                classes_computed=list(range(len(cls_iv))) if classes is None else sorted(classes),
                note='k = j*n + i (i = x-index, j = y-index); cls = signed orientation phi mod 90 in [0,45]; '
                     'for phi mod 90 in (45,90) use cell (j,i) (diagonal reflection); uns = min over both signs; '
                     'all = min over all orientations.  Test: pattern killed if sum of the 17 values > M.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bundle', required=True)
    ap.add_argument('--n', type=int, nargs='+', default=[6])
    ap.add_argument('--out', required=True)
    ap.add_argument('--only', default=None, help='comma list of intervals (debug)')
    ap.add_argument('--classes', default=None, help='comma list of class indices to compute (others -> 0)')
    ap.add_argument('--slow', action='store_true', help='use the unmodified S8 query builder')
    a = ap.parse_args()
    raw = open(a.bundle, 'rb').read()
    sha = hashlib.sha256(raw).hexdigest()
    des, w, cert = load_bundle_design(a.bundle)
    des.check_d4()
    rows = chain()
    check_chain(cert, rows)
    T = des.T
    ex = ExactCells(des, w, region=(Fr(0), T / 2, Fr(0), T / 2), fast=not a.slow)
    M = ex.M
    assert M == cert['budget_units'], 'budget mismatch'
    classes = None if a.classes is None else [int(v) for v in a.classes.split(',')]
    if a.only is not None:
        Is = [int(v) for v in a.only.split(',')]
    elif classes is not None:
        civ = class_of_intervals(rows)
        Is = sorted({I for c in classes for I in civ[c]})
    else:
        Is = list(range(len(rows)))
    res = {}
    t0 = time.process_time()
    per = {n: {} for n in a.n}
    boxes = {}
    for n in a.n:
        E = edges(T, n)
        boxes[n] = [(E[i], E[i + 1], E[j], E[j + 1]) for (i, j) in quadrant_cells(n)]
    allboxes = [bx for n in a.n for bx in boxes[n]]
    for I in Is:
        mins, pts = ex.cell_mins(rows[I], allboxes, want_points=False)
        o = 0
        for n in a.n:
            per[n][I] = mins[o:o + len(boxes[n])]
            o += len(boxes[n])
    cpu = time.process_time() - t0
    out = dict(bundle=os.path.basename(a.bundle), bundle_sha256=sha, T=str(T), M=M, cpu_s=round(cpu, 1),
               intervals=len(Is), images_used=ex.n_img,
               engine='S8 engine_a (path A), copied unmodified' + ('' if a.slow else ' + g9 FastEngine.queries (identical output, test_fastq.py)'))
    for n in a.n:
        out['n%d' % n] = dict(per_interval={str(I): per[n][I] for I in Is})
        if a.only is None:
            out['n%d' % n].update(assemble(n, per[n], rows, M, classes))
    json.dump(out, open(a.out, 'w'))
    print(json.dumps(dict(out=a.out, cpu_s=round(cpu, 1), M=M, images=ex.n_img)))


if __name__ == '__main__':
    main()
