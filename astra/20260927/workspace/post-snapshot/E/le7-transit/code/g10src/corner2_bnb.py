"""
CORNER2: corner capacity of two unit squares (primary code path, arb interval B&B).

Statement (to certify for rational R < rho_2 = 0.87292460691...):
  For two closed unit squares Q1, Q2 with disjoint interiors inside the closed quadrant [0,inf)^2,
  max(dist(0,Q1), dist(0,Q2)) >= R.
Parametrisation (per square): angle t in [0, T], T = 355/226 > pi/2 (covers every angle mod pi/2);
  gaps a = min_{Q} x >= 0, b = min_{Q} y >= 0; centre c = (a + w/2, b + w/2), w = cos t + sin t.
  If dist(0,Q) < R then a, b < R.  Domain: t1, t2 in [0,T], a1, b1, a2, b2 in [0,R]; swap symmetry t1 <= t2.
Leaf tests (any one closes the box):
  D1: dist(0,Q1) >= R on the box;  D2: dist(0,Q2) >= R;
  OV: for all four axes n of Q1, Q2:  |n.(c2-c1)| < H(t1-t2)  (no separating axis -> interiors overlap; SAT);
  SYM: t1_lo > t2_hi.
Output: DFS tree as a list of records (split dim or leaf code), replayable by an independent checker.
"""
import sys
import json
import time
import hashlib
from fractions import Fraction as F
from flint import arb, fmpq, ctx

ctx.prec = 100

T = F(355, 226)


def A(lo, hi):
    lo, hi = F(lo), F(hi)
    mid = (lo + hi) / 2
    rad = (hi - lo) / 2
    return arb(fmpq(mid.numerator, mid.denominator), fmpq(rad.numerator, rad.denominator)) if rad else \
        arb(fmpq(mid.numerator, mid.denominator))


def sq_data(t, a, b):
    ct, st = t.cos(), t.sin()
    w = ct + st
    cx = a + w / 2
    cy = b + w / 2
    return ct, st, cx, cy


def dist_ok(box, k, R2):
    """certify dist(0,Q_k)^2 >= R2"""
    t, a, b = box[3 * k], box[3 * k + 1], box[3 * k + 2]
    # Lemma MONO: dist(0,Q) is non-decreasing in the gaps a, b (Q stays in the quadrant), so it suffices
    # to bound it at a = a_lo, b = b_lo with t ranging over its interval.
    T_, A_, B_ = A(*t), A(a[0], a[0]), A(b[0], b[0])
    ct, st, cx, cy = sq_data(T_, A_, B_)
    u = -(ct * cx + st * cy)
    v = st * cx - ct * cy
    hu = abs(u) - arb(0.5)
    hv = abs(v) - arb(0.5)
    # max(h,0)^2 lower bound: if h.lower() > 0 -> h^2 lower; else 0
    def lowsq(h):
        lo = h.lower()
        if lo > 0:
            return (arb(lo)) ** 2
        return arb(0)
    d2 = lowsq(hu) + lowsq(hv)
    return (d2 - arb(fmpq(R2.numerator, R2.denominator))) >= 0 if False else (d2.lower() >= fmpq(R2.numerator, R2.denominator))


def overlap_ok(box):
    T1, A1, B1 = A(*box[0]), A(*box[1]), A(*box[2])
    T2, A2, B2 = A(*box[3]), A(*box[4]), A(*box[5])
    c1, s1, x1, y1 = sq_data(T1, A1, B1)
    c2, s2, x2, y2 = sq_data(T2, A2, B2)
    dx, dy = x2 - x1, y2 - y1
    d = T1 - T2
    Hl = ((1 + abs(d.cos()) + abs(d.sin())) / 2).lower()
    for (nx, ny) in ((c1, s1), (-s1, c1), (c2, s2), (-s2, c2)):
        p = abs(nx * dx + ny * dy)
        if not (p.upper() < Hl):
            return False
    return True


def widths(box):
    return [float(hi - lo) for (lo, hi) in box]


def run(R, maxleaves=10 ** 8, out=None, log_every=200000):
    R = F(R)
    R2 = R * R
    root = [(F(0), T), (F(0), R), (F(0), R), (F(0), T), (F(0), R), (F(0), R)]
    stack = [root]
    recs = []  # DFS preorder: 'S<dim>' or leaf code
    counts = {'D1': 0, 'D2': 0, 'OV': 0, 'SYM': 0}
    nsplit = 0
    t0 = time.time()
    fail = None
    while stack:
        box = stack.pop()
        if box[0][0] > box[3][1]:
            recs.append('Y'); counts['SYM'] += 1; continue
        if dist_ok(box, 0, R2):
            recs.append('1'); counts['D1'] += 1; continue
        if dist_ok(box, 1, R2):
            recs.append('2'); counts['D2'] += 1; continue
        if overlap_ok(box):
            recs.append('O'); counts['OV'] += 1; continue
        ws = widths(box)
        k = max(range(6), key=lambda i: ws[i])
        if ws[k] < 1e-9:
            fail = [[str(lo), str(hi)] for (lo, hi) in box]
            break
        lo, hi = box[k]
        m = (lo + hi) / 2
        b1 = list(box); b1[k] = (lo, m)
        b2 = list(box); b2[k] = (m, hi)
        recs.append('S%d' % k)
        nsplit += 1
        stack.append(b2)
        stack.append(b1)   # b1 processed first (DFS preorder: split, left subtree, right subtree)
        if len(recs) % log_every == 0:
            print('recs', len(recs), counts, 'stack', len(stack), round(time.time() - t0, 1), flush=True)
        if len(recs) > maxleaves:
            fail = 'maxleaves'
            break
    res = {'R': str(R), 'T': str(T), 'nrecs': len(recs), 'nsplit': nsplit, 'counts': counts,
           'time': time.time() - t0, 'fail': fail, 'complete': fail is None}
    if out and fail is None:
        s = ''.join(r if r[0] != 'S' else r for r in recs)
        # compact encoding: split 'S<k>' -> digit k, leaves -> letters
        enc = ''.join(r[1] if r[0] == 'S' else {'Y': 'Y', '1': 'A', '2': 'B', 'O': 'O'}[r] for r in recs)
        with open(out, 'w') as f:
            f.write(enc)
        res['tree_file'] = out
        res['tree_sha256'] = hashlib.sha256(enc.encode()).hexdigest()
    return res


if __name__ == '__main__':
    R = F(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else None
    res = run(R, out=out)
    print(json.dumps(res))
