"""DISCOVERY ONLY (floats): refined check of the m = 6 patterns of the eight-line
abstraction (row F1).  For each surviving combinatorial pattern and each minimal
A-count vector (pair assignments), branch-and-bound over the centre coordinates of
the six T squares with:
  * J-membership: L in J(T) => |x-L| < lRin ; L notin J(T) => |x-L| >= lRout
  * pins P_k^- <= p <= P_k^+, chain p3-p2 >= b, p4-p3 >= b
  * wall-coupled width bound W = min(w_beta, 2x, 2(V-x))
  * chord lower bound g(W,u) = min(1,(W-2u)/(W^2-1)) (u<=1/2), and >R on J-lines
  * line budget: H*nA(L) + sum_T lb_T(L) <= V   (strict if an R-bound is used)
Reports patterns for which no box survives (refined-infeasible) and survivors."""
import sys, math, json, itertools
sys.path.insert(0, '..')
import certify_m5 as C
from fractions import Fraction as F

V = 4.6756
row = json.load(open('../certificate_m5.json'))['rows'][0]
H = float(F(row['H'])); R = V - 4 * H; S = float(F(row['S'])); b = float(F(row['b']))
cl, ch = (float(F(x)) for x in row['c_window'])
beta = math.radians(8.28); delta = 1 / 64
wb = math.cos(beta) + math.sin(beta); wd = math.cos(delta) + math.sin(delta)
lRin = (wd - R * (wd * wd - 1)) / 2     # max half-length of K_R (smallest tilt)
lRout = (wb - R * (wb * wb - 1)) / 2    # min half-length of K_R (tilt beta)
Pm = [1 + (2 * k - 1) * b / 2 for k in (1, 2, 3)]
Pp = [V - 1 - (7 - 2 * k) * b / 2 for k in (1, 2, 3)]


def lines(c):
    q = [c + j * S for j in range(4)]; r = [V - x for x in q]
    return [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]


LO, HI = lines(cl), lines(ch)
LINT = [(min(a, b_), max(a, b_)) for a, b_ in zip(LO, HI)]


def g(W, u):
    if u >= 0.5 or u >= W / 2:
        return 0.0
    return min(1.0, (W - 2 * u) / (W * W - 1))


def offset_range(xlo, xhi, L):
    llo, lhi = LINT[L]
    umax = max(abs(xhi - llo), abs(xlo - lhi))
    if xhi < llo:
        umin = llo - xhi
    elif xlo > lhi:
        umin = xlo - lhi
    else:
        umin = 0.0
    return umin, umax


def lb_piece(a, e, L, kind):
    """min over x in [a,e] of g(W(x),|x-L|) with W(x)=2x ('left'), wb ('mid'), 2(V-x) ('right').
    Wall pieces: g(2x, L-x) = (4x-2L)/(4x^2-1) and g(2x, x-L) = 2L/(4x^2-1) are decreasing in x
    when L<1 (left wall); mirror for the right wall.  Falls back to the decoupled bound otherwise."""
    llo, lhi = LINT[L]
    if kind == 'mid':
        umax = max(abs(e - llo), abs(a - lhi))
        return g(wb, umax)
    if kind == 'left':
        if lhi < 1 and (e <= llo or a >= lhi):
            return g(2 * e, max(abs(e - llo), abs(e - lhi)))
        return g(min(wb, 2 * e), max(abs(e - llo), abs(a - lhi)))
    # right wall: mirror
    if llo > V - 1 and (e <= llo or a >= lhi):
        return g(2 * (V - a), max(abs(a - llo), abs(a - lhi)))
    return g(min(wb, 2 * (V - a)), max(abs(e - llo), abs(a - lhi)))


def lb_chord(box, J, L):
    xlo, xhi = box
    vals = []
    if xlo < wb / 2:
        vals.append(lb_piece(xlo, min(xhi, wb / 2), L, 'left'))
    if xhi > wb / 2 and xlo < V - wb / 2:
        vals.append(lb_piece(max(xlo, wb / 2), min(xhi, V - wb / 2), L, 'mid'))
    if xhi > V - wb / 2:
        vals.append(lb_piece(max(xlo, V - wb / 2), xhi, L, 'right'))
    val = min(vals)
    if L in J:
        return max(val, R), True
    return val, False


def feasible_pattern(Js, pinned_idx, nA, max_nodes=2000000):
    """Js: list of J-sets for the 6 T's; pinned_idx: indices of P1,P2,P3 in Js."""
    boxes = []
    for i, J in enumerate(Js):
        lo, hi = wd / 2, V - wd / 2
        if i in pinned_idx:
            k = pinned_idx.index(i)
            lo, hi = max(lo, Pm[k]), min(hi, Pp[k])
        for L in J:
            lo = max(lo, LINT[L][0] - lRin); hi = min(hi, LINT[L][1] + lRin)
        boxes.append((lo, hi))
    stack = [boxes]; nodes = 0
    while stack:
        bx = stack.pop(); nodes += 1
        if nodes > max_nodes:
            return 'UNDECIDED', bx
        ok = True
        for i, J in enumerate(Js):
            lo, hi = bx[i]
            if lo > hi:
                ok = False; break
            for L in range(8):
                umin, umax = offset_range(lo, hi, L)
                if L in J and umin >= lRin:
                    ok = False; break
                if L not in J and umax < lRout:
                    ok = False; break
            if not ok:
                break
        if not ok:
            continue
        p = [bx[i] for i in pinned_idx]
        if p[1][1] - p[0][0] < b or p[2][1] - p[1][0] < b:
            continue
        for L in range(8):
            tot = H * nA[L]; strict = False
            for i, J in enumerate(Js):
                v, s = lb_chord(bx[i], J, L)
                tot += v; strict = strict or s
            if tot > V or (strict and tot >= V):
                ok = False; break
        if not ok:
            continue
        widths = [bx[i][1] - bx[i][0] for i in range(len(bx))]
        i = max(range(len(bx)), key=lambda k: widths[k])
        if widths[i] < 1e-5:
            return 'FEASIBLE_BOX', bx
        lo, hi = bx[i]; mid = (lo + hi) / 2
        b1 = list(bx); b1[i] = (lo, mid); b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b1); stack.append(b2)
    return 'INFEASIBLE', None


def pair_vectors(caps, nA):
    out = []
    def rec(k, prev, acc, tot):
        if k == 7:
            if tot == nA and prev <= caps[7]:
                out.append(tuple(acc))
            return
        L = k  # pair k uses lines k and k+1; line k constraint: prev + a <= caps[k]
        for a in range(0, caps[k] - prev + 1):
            if tot + a > nA:
                break
            rec(k + 1, a, acc + [a], tot + a)
    rec(0, 0, [], 0)
    vecs = set()
    for a in out:
        n = [0] * 8
        for k, x in enumerate(a):
            n[k] += x; n[k + 1] += x
        vecs.add(tuple(n))
    return sorted(vecs)


if __name__ == '__main__':
    pats = C.enumerate_patterns(F(row['H']), V_ := C.V - 4 * F(row['H']), ms=(6,))
    seen = set(); up = []
    for p in pats:
        key = (p['P1'], p['P2'], p['P3'], tuple(sorted(p['extras'])))
        if key not in seen:
            seen.add(key); up.append(p)
    pats = up
    print('patterns (extras unordered)', len(pats))
    stats = {}
    survivors = []
    for p in pats:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        vecs = pair_vectors(p['caps'], 11)
        res_all = []
        for n in vecs:
            res, bx = feasible_pattern(Js, [0, 1, 2], n)
            res_all.append(res)
            if res != 'INFEASIBLE':
                survivors.append((p, n, res, bx))
        key = 'dead' if all(r == 'INFEASIBLE' for r in res_all) else 'alive'
        stats[key] = stats.get(key, 0) + 1
    print(stats)
    for p, n, res, bx in survivors[:15]:
        print(res, [C.NAMES[j] for j in p['P1']], [C.NAMES[j] for j in p['P3']],
              [[C.NAMES[j] for j in J] for J in p['extras']], 'caps', p['caps'], 'nA', n,
              ['%.4f-%.4f' % t for t in bx] if bx else None)
