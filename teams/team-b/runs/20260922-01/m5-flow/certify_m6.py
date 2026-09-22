"""Exact certificate for Theorem M6 (conditional): at most SIX tilts above delta.

Team B worker m5-flow, round 20260922-01.  Standard library only; all decisions are
fractions.Fraction comparisons.  Uses the independent kernel, the parameter
recomputation and the eight-line enumeration of certify_m5.py (same directory).

For a row (delta, beta, H, S) that passes certify_m5.certify, this script:
  1. enumerates every pattern of the eight-line abstraction with m = 6 T squares
     (pinned J-sets: every consecutive set of 2-4 lines containing the mandatory
     lines; extras: every consecutive set of 2-4 lines containing a q and an r,
     unordered) that survives the exact line-capacity count;
  2. for every surviving pattern and every A-count vector produced by an assignment
     of the 11 A squares to adjacent (q,r) pairs (these vectors are dominated by
     every admissible A assignment), runs an exact branch-and-bound over the centre
     coordinates of the six T squares and certifies that no box survives:
        - J-membership:  L in J(T)  =>  |x-L| < ell_R(w_delta^-)/2,
                         L not in J(T) => |x-L| >= ell_R(w_beta^+)/2;
        - walls: w_delta^-/2 <= x <= V - w_delta^-/2, width w(T) <= W(x) =
          min(w_beta^+, 2x, 2(V-x));
        - pins P_k^- <= p_{k+1} <= P_k^+ and p3-p2 >= b, p4-p3 >= b;
        - chord of T on L >= g(W, u) = min(1, (W-2u)/(W^2-1)) for u=|x-L| < 1/2,
          and > R when L in J(T);
        - line budget  H*n_A(L) + sum_T chord_T(L) <= V.
Replay:  python certify_m6.py [ROW ...]      (default: F1)
"""
import sys, json, time
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from pathlib import Path
import certify_m5 as C

V = C.V


def row_constants(name):
    r = [x for x in C.ROWS if x[0] == name][0]
    base = C.certify(*r)
    assert base['certified'], name
    _, delta, unit, beta, H, S = r
    H, S = F(H), F(S)
    (cdl, cdh), (sdl, sdh) = C.trig(delta, unit)
    (cbl, cbh), (sbl, sbh) = C.trig(beta, 'deg')
    wd_lo, wb_hi = cdl + sdl, cbh + sbh
    R = V - 4 * H
    k = dict(name=name, H=H, R=R, S=S, b=F(base['b']), wd_lo=wd_lo, wb_hi=wb_hi,
             c_lo=F(base['c_window'][0]), c_hi=F(base['c_window'][1]))
    k['lRin'] = C.ell(R, wd_lo) / 2      # >= ell_R(w)/2 for every T (w > w_delta >= wd_lo)
    k['lRout'] = C.ell(R, wb_hi) / 2     # <= ell_R(w)/2 for every T (w <= w_beta <= wb_hi)
    b = k['b']
    k['Pm'] = [1 + (2 * j - 1) * b / 2 for j in (1, 2, 3)]
    k['Pp'] = [V - 1 - (7 - 2 * j) * b / 2 for j in (1, 2, 3)]
    # merged line order q0 r3 q1 r2 q2 r1 q3 r0 ; exact position intervals over c in window
    q = [(k['c_lo'] + j * S, k['c_hi'] + j * S) for j in range(4)]
    rr = [(V - hi, V - lo) for lo, hi in q]
    k['LINT'] = [q[0], rr[3], q[1], rr[2], q[2], rr[1], q[3], rr[0]]
    return k


def g(W, u):
    """lower bound of the chord of a square of width w in (1, W] at offset u (u>=0)."""
    if u >= F(1, 2):
        return F(0)
    v = (W - 2 * u) / (W * W - 1)
    return min(F(1), max(v, F(0)))


def lb_piece(K, a, e, L, kind):
    llo, lhi = K['LINT'][L]
    wb = K['wb_hi']
    if kind == 'mid':
        return g(wb, max(abs(e - llo), abs(a - lhi), abs(a - llo), abs(e - lhi)))
    if kind == 'left':
        # W(x)=2x on [a,e].  If the piece lies left of the line (x<=llo) and lhi<1,
        # x -> g(2x, lhi-x) is 0 then decreasing: min at an endpoint.  If it lies right
        # of the line (x>=lhi), x -> g(2x, x-llo) is decreasing then 0: min at an endpoint.
        if e <= llo and lhi < 1:
            return min(g(2 * a, lhi - a), g(2 * e, lhi - e))
        if a >= lhi:
            return min(g(2 * a, a - llo), g(2 * e, e - llo))
        return g(min(wb, 2 * e), max(abs(e - llo), abs(a - lhi), abs(a - llo), abs(e - lhi)))
    # right wall: mirror image of 'left' under x -> V-x
    ma, me = V - e, V - a
    mlo, mhi = V - lhi, V - llo
    if me <= mlo and mhi < 1:
        return min(g(2 * ma, mhi - ma), g(2 * me, mhi - me))
    if ma >= mhi:
        return min(g(2 * ma, ma - mlo), g(2 * me, me - mlo))
    return g(min(wb, 2 * (V - a)), max(abs(e - llo), abs(a - lhi), abs(a - llo), abs(e - lhi)))


def lb_chord(K, box, inJ, L):
    xlo, xhi = box
    wb2 = K['wb_hi'] / 2
    vals = []
    if xlo < wb2:
        vals.append(lb_piece(K, xlo, min(xhi, wb2), L, 'left'))
    if xhi > wb2 and xlo < V - wb2:
        vals.append(lb_piece(K, max(xlo, wb2), min(xhi, V - wb2), L, 'mid'))
    if xhi > V - wb2:
        vals.append(lb_piece(K, max(xlo, V - wb2), xhi, L, 'right'))
    v = min(vals)
    return max(v, K['R']) if inJ else v


def offsets(K, lo, hi, L):
    llo, lhi = K['LINT'][L]
    umax = max(abs(hi - llo), abs(lo - lhi))
    umin = llo - hi if hi < llo else (lo - lhi if lo > lhi else F(0))
    return umin, umax


def refute(K, Js, nA, max_nodes=10 ** 7):
    """Exact branch-and-bound; returns (True, nodes) if every box is pruned."""
    boxes = []
    for i, J in enumerate(Js):
        lo, hi = K['wd_lo'] / 2, V - K['wd_lo'] / 2
        if i < 3:
            lo, hi = max(lo, K['Pm'][i]), min(hi, K['Pp'][i])
        for L in J:   # L in J(T) forces |x-L| < lRin
            lo = max(lo, K['LINT'][L][0] - K['lRin'])
            hi = min(hi, K['LINT'][L][1] + K['lRin'])
        boxes.append((lo, hi))
    stack = [boxes]; nodes = 0
    while stack:
        bx = stack.pop(); nodes += 1
        if nodes > max_nodes:
            return False, nodes
        dead = False
        for i, J in enumerate(Js):
            lo, hi = bx[i]
            if lo > hi:
                dead = True; break
            for L in range(8):
                umin, umax = offsets(K, lo, hi, L)
                if (L in J and umin >= K['lRin']) or (L not in J and umax < K['lRout']):
                    dead = True; break
            if dead:
                break
        if dead:
            continue
        if bx[1][1] - bx[0][0] < K['b'] or bx[2][1] - bx[1][0] < K['b']:
            continue
        for L in range(8):
            tot = K['H'] * nA[L]
            for i, J in enumerate(Js):
                tot += lb_chord(K, bx[i], L in J, L)
                if tot > V:
                    break
            if tot > V:
                dead = True; break
        if dead:
            continue
        i = max(range(len(bx)), key=lambda j: bx[j][1] - bx[j][0])
        lo, hi = bx[i]
        if hi - lo < F(1, 10 ** 7):
            return False, nodes
        mid = (lo + hi) / 2
        b1 = list(bx); b1[i] = (lo, mid)
        b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b2); stack.append(b1)
    return True, nodes


def pair_vectors(caps, nA):
    vecs = set()
    def rec(k, prev, acc, tot):
        if k == 7:
            if tot == nA and prev <= caps[7]:
                n = [0] * 8
                for j, x in enumerate(acc):
                    n[j] += x; n[j + 1] += x
                vecs.add(tuple(n))
            return
        for a in range(0, caps[k] - prev + 1):
            if tot + a > nA:
                break
            rec(k + 1, a, acc + [a], tot + a)
    rec(0, 0, [], 0)
    return sorted(vecs)


def patterns(K, m):
    H, R = K['H'], K['R']
    pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I)] for P in C.PIN_R}
    out = []
    for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
        for ex in combinations_with_replacement(C.INTS, m - 3):
            caps = []
            for L in range(8):
                nH = sum(1 for P in C.PIN_H if L in C.PIN_H[P])
                nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in C.PIN_H[P])
                nR += sum(1 for J in ex if L in J)
                caps.append(C.line_cap(H, R, nH, nR))
            if C.max_A(caps) >= 17 - m:
                out.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
    return out


def certify_row(name, m=6):
    K = row_constants(name)
    t0 = time.time()
    pats = patterns(K, m)
    results = []
    all_ok = True
    for p in pats:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for n in pair_vectors(p['caps'], 17 - m):
            ok, nodes = refute(K, Js, n)
            results.append({'P1': [C.NAMES[j] for j in p['P1']], 'P2': [C.NAMES[j] for j in p['P2']],
                            'P3': [C.NAMES[j] for j in p['P3']],
                            'extras': [[C.NAMES[j] for j in J] for J in p['extras']],
                            'caps': p['caps'], 'nA': list(n), 'refuted': ok, 'nodes': nodes})
            all_ok = all_ok and ok
    return {'row': name, 'm': m, 'patterns': len(pats), 'cases': len(results),
            'all_refuted': all_ok, 'total_nodes': sum(r['nodes'] for r in results),
            'seconds': round(time.time() - t0), 'cases_detail': results}


if __name__ == '__main__':
    names = sys.argv[1:] or ['F1']
    out = []
    for nm in names:
        res = certify_row(nm)
        print(nm, 'm=6 patterns', res['patterns'], 'cases', res['cases'], 'all refuted:', res['all_refuted'],
              'nodes', res['total_nodes'], flush=True)
        out.append(res)
    for r in out:
        r.pop('seconds', None)
    Path(__file__).with_name('certificate_m6_%s.json' % '_'.join(names)).write_text(json.dumps(out, indent=1) + '\n')
    assert all(r['all_refuted'] for r in out)
    print('M6 EXACT_PASS:', ', '.join(names))
