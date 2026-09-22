"""DISCOVERY ONLY (floats): refined eight-line check PLUS adaptive gap probes.
An A square whose pair is (L_k, L_{k+1}) has K_H containing the whole segment [L_k, L_{k+1}],
so at any point s of that gap at least a_k A chords (>= H) are present.  Probe points: the
midpoints mu12=(p2+p3)/2 and mu23=(p3+p4)/2 of adjacent pinned centres, used when the
midpoint interval of the current box lies strictly inside one gap for all phases c.
usage: python refined_gap_float.py M"""
import sys
from itertools import product, combinations_with_replacement
from fractions import Fraction as F
import refined_m6_float as RF
import certify_m5 as C

V = RF.V


def pair_avecs(caps, nA):
    out = []
    def rec(k, prev, acc, tot):
        if k == 7:
            if tot == nA and prev <= caps[7]:
                out.append(tuple(acc))
            return
        for a in range(0, caps[k] - prev + 1):
            if tot + a > nA:
                break
            rec(k + 1, a, acc + [a], tot + a)
    rec(0, 0, [], 0)
    return out


def gap_of(lo, hi):
    """index k such that [lo,hi] lies strictly between LINT[k] (upper end) and LINT[k+1] (lower end)."""
    for k in range(7):
        if RF.LINT[k][1] < lo and hi < RF.LINT[k + 1][0]:
            return k
    return None


def point_lb(box, s_lo, s_hi):
    """decoupled lower bound of the chord of a T in x-box at a probe point in [s_lo,s_hi]."""
    xlo, xhi = box
    umax = max(abs(xhi - s_lo), abs(xlo - s_hi))
    W = min(RF.wb, 2 * xhi, 2 * (V - xlo))
    return RF.g(W, umax)


def feasible(Js, a, max_nodes=300000):
    nA = [0] * 8
    for k, x in enumerate(a):
        nA[k] += x; nA[k + 1] += x
    boxes = []
    for i, J in enumerate(Js):
        lo, hi = RF.wd / 2, V - RF.wd / 2
        if i < 3:
            lo, hi = max(lo, RF.Pm[i]), min(hi, RF.Pp[i])
        for L in J:
            lo = max(lo, RF.LINT[L][0] - RF.lRin); hi = min(hi, RF.LINT[L][1] + RF.lRin)
        boxes.append((lo, hi))
    stack = [boxes]; nodes = 0
    while stack:
        bx = stack.pop(); nodes += 1
        if nodes > max_nodes:
            return 'UNDECIDED', bx
        dead = False
        for i, J in enumerate(Js):
            lo, hi = bx[i]
            if lo > hi:
                dead = True; break
            for L in range(8):
                umin, umax = RF.offset_range(lo, hi, L)
                if (L in J and umin >= RF.lRin) or (L not in J and umax < RF.lRout):
                    dead = True; break
            if dead:
                break
        if dead:
            continue
        if bx[1][1] - bx[0][0] < RF.b or bx[2][1] - bx[1][0] < RF.b:
            continue
        for L in range(8):
            tot = RF.H * nA[L]
            for i, J in enumerate(Js):
                tot += RF.lb_chord(bx[i], J, L)[0]
            if tot > V:
                dead = True; break
        if dead:
            continue
        # gap probes at pinned midpoints
        for (i1, i2) in ((0, 1), (1, 2)):
            mlo = (bx[i1][0] + bx[i2][0]) / 2; mhi = (bx[i1][1] + bx[i2][1]) / 2
            k = gap_of(mlo, mhi)
            if k is None:
                continue
            half = (bx[i2][1] - bx[i1][0]) / 2          # max offset of each defining T
            tot = RF.H * a[k] + 2 * RF.g(RF.wb, half)
            for i in range(len(Js)):
                if i in (i1, i2):
                    continue
                tot += point_lb(bx[i], mlo, mhi)
            if tot > V:
                dead = True; break
        if dead:
            continue
        widths = [bx[i][1] - bx[i][0] for i in range(len(bx))]
        i = max(range(len(bx)), key=lambda j: widths[j])
        if widths[i] < 1e-5:
            return 'FEASIBLE_BOX', bx
        lo, hi = bx[i]; mid = (lo + hi) / 2
        b1 = list(bx); b1[i] = (lo, mid); b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b1); stack.append(b2)
    return 'INFEASIBLE', None


if __name__ == '__main__':
    m = int(sys.argv[1]); nAtot = 17 - m
    H, R = F(RF.row['H']), C.V - 4 * F(RF.row['H'])
    pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I)] for P in C.PIN_R}
    pats = []
    for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
        for ex in combinations_with_replacement(C.INTS, m - 3):
            caps = []
            for L in range(8):
                nH = sum(1 for P in C.PIN_H if L in C.PIN_H[P])
                nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in C.PIN_H[P])
                nR += sum(1 for J in ex if L in J)
                caps.append(C.line_cap(H, R, nH, nR))
            if C.max_A(caps) >= nAtot:
                pats.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
    print('m', m, 'combinatorial survivors', len(pats), flush=True)
    alive = []; dead = 0
    for p in pats:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        rs = []
        for a in pair_avecs(p['caps'], nAtot):
            res, bx = feasible(Js, a)
            if res != 'INFEASIBLE':
                rs.append((res, a, bx))
        if rs:
            alive.append((p, rs))
        else:
            dead += 1
    print('dead', dead, 'alive/undecided', len(alive), flush=True)
    for p, rs in alive[:30]:
        print([C.NAMES[j] for j in p['P1']], [C.NAMES[j] for j in p['P2']], [C.NAMES[j] for j in p['P3']],
              [[C.NAMES[j] for j in J] for J in p['extras']], p['caps'],
              [(r[0], r[1], ['%.4f-%.4f' % t for t in r[2]]) for r in rs[:2]])
