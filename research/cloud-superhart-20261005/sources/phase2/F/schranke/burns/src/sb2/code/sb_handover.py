"""SEMI-Burns HANDOVER test (exact): is a node (17 boxes in ACTUAL coordinates, side L in [L_lo, L_hi]) inside the
certified pocket chart C for some g in D4 and injective labelling pi?  If PASS, every packing in the node has
delta_B <= 1, hence L > 4675540093604551/10^15 (Theorem SEMI-Burns), so the node contains no packing with L <= T.
Node JSON: {"L": [L_lo, L_hi], "sq": [{"x": [a,b], "y": [a,b], "th": [a,b]}, ... 17]}  (rational strings; th in radians,
an interval of representatives; the square's angle set is th + (pi/2)Z).
Chart parameters from a spec JSON (spec_v3.json).  Positions: exact Fractions; angles: python-flint arb (200 bits),
second path mpmath.iv.  usage: sb_handover.py SPEC.json NODE.json   (exit 0 PASS, 1 FAIL)"""
import sys, json, itertools
from fractions import Fraction as Q
import flint
from mpmath import iv
flint.ctx.prec = 200; iv.prec = 200
F2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/data/burns_F2_exact.json'
POCKET = [3, 14, 11, 10, 16, 13, 9, 4]; BLOCK = {14, 11, 10, 4}


def load_ref():
    d = json.load(open(F2))
    return [dict(x=Q(s['x']), y=Q(s['y']), c=Q(s['cos']), s=Q(s['sin'])) for s in d['squares']]


def d4_box(bx, g, Llo, Lhi):
    """image of a box under g in D4 acting on [0,L]^2 for some L in [Llo,Lhi] (enclosure); angles negated for reflections"""
    (x0, x1), (y0, y1), (t0, t1) = bx
    fx = lambda a, b: (a, b)
    rx = lambda a, b: (Llo - b, Lhi - a)          # L - x
    if g == 0: return (x0, x1), (y0, y1), (t0, t1)
    if g == 1: return rx(x0, x1), (y0, y1), (-t1, -t0)
    if g == 2: return (x0, x1), rx(y0, y1), (-t1, -t0)
    if g == 3: return rx(x0, x1), rx(y0, y1), (t0, t1)
    if g == 4: return (y0, y1), (x0, x1), (-t1, -t0)
    if g == 5: return rx(y0, y1), (x0, x1), (t0, t1)
    if g == 6: return (y0, y1), rx(x0, x1), (t0, t1)
    if g == 7: return rx(y0, y1), rx(x0, x1), (-t1, -t0)


def pos_ok(q, bx, REF, sp, u, v):
    """node position box inside the chart position set of q (all 4 corners satisfy the rows)"""
    rp = Q(sp['rp'])
    (x0, x1), (y0, y1) = bx
    for X in (x0, x1):
        for Y in (y0, y1):
            dx, dy = X - REF[q]['x'], Y - REF[q]['y']
            if q == 14:
                s = dx * u[0] + dy * u[1]; t = dx * v[0] + dy * v[1]; lo, hi = (Q(w) for w in sp['s14_range'])
            elif q == 4:
                s = dx * v[0] + dy * v[1]; t = dx * u[0] + dy * u[1]; lo, hi = (Q(w) for w in sp['s4_range'])
            elif q == 16:
                s, t = dx, dy; lo, hi = (Q(w) for w in sp['s16_range'])
            else:
                s, t = dx, dy; lo, hi = Q(0), Q(0)
            if not (lo - rp <= s <= hi + rp and -rp <= t <= rp):
                return False
    return True


def beta_interval(q, th, REF, sp):
    """set of beta (as a rational-endpoint enclosure, conservative) with th subset theta_q^R + beta + [-ra, ra] + m pi/2;
    returns (blo, bhi) certified in BOTH arb and iv, or None. Frame squares: returns (0,0) if th inside theta^R+[-ra,ra]."""
    ra = Q(sp['ra'])
    A = lambda z: flint.arb(z.numerator) / flint.arb(z.denominator)
    I = lambda z: iv.mpf(z.numerator) / z.denominator
    thR_a = flint.arb.atan2(A(REF[q]['s']), A(REF[q]['c']))
    thR_i = iv.atan2(I(REF[q]['s']), I(REF[q]['c']))
    t0, t1 = th
    best = None
    for m in range(-4, 5):
        # beta must satisfy: t1 - m pi/2 - thR - ra <= beta <= t0 - m pi/2 - thR + ra
        lo_a = A(t1) - m * flint.arb.pi() / 2 - thR_a - A(ra); hi_a = A(t0) - m * flint.arb.pi() / 2 - thR_a + A(ra)
        lo_i = I(t1) - m * iv.pi / 2 - thR_i - I(ra); hi_i = I(t0) - m * iv.pi / 2 - thR_i + I(ra)
        # conservative rational enclosure: round lo UP, hi DOWN (using both libraries' bounds)
        den = 10 ** 15
        lo_r = max(Q(int(float((lo_a).upper()) * den) + 1, den), Q(int(float(lo_i.b) * den) + 1, den))
        hi_r = min(Q(int(float((hi_a).lower()) * den) - 1, den), Q(int(float(hi_i.a) * den) - 1, den))
        if lo_r <= hi_r:
            # windows are narrow (r_a << pi/4): keep the representative whose beta interval is closest to 0
            if best is None or abs(lo_r + hi_r) < abs(best[0] + best[1]):
                best = (lo_r, hi_r)
    return best


def main():
    sp = json.load(open(sys.argv[1])); node = json.load(open(sys.argv[2]))
    REF = load_ref(); u = (REF[14]['c'], REF[14]['s']); v = (-REF[14]['s'], REF[14]['c'])
    Llo, Lhi = (Q(w) for w in node['L'])
    boxes = [((Q(s['x'][0]), Q(s['x'][1])), (Q(s['y'][0]), Q(s['y'][1])), (Q(s['th'][0]), Q(s['th'][1]))) for s in node['sq']]
    blo_s, bhi_s = (Q(w) for w in sp['beta_range'])
    for g in range(8):
        img = [d4_box(b, g, Llo, Lhi) for b in boxes]
        cand = {}
        for q in POCKET:
            cq = []
            for j, (bx, by, bt) in enumerate(img):
                if not pos_ok(q, (bx, by), REF, sp, u, v):
                    continue
                bi = beta_interval(q, bt, REF, sp)
                if bi is None:
                    continue
                if q not in BLOCK and not (bi[0] <= 0 <= bi[1]):
                    continue
                cq.append((j, bi))
            cand[q] = cq
        if any(not cand[q] for q in POCKET):
            continue
        order = sorted(POCKET, key=lambda q: len(cand[q]))

        def search(k, used, blo, bhi, assign):
            if k == len(order):
                return assign
            q = order[k]
            for j, (a, b) in cand[q]:
                if j in used:
                    continue
                nlo, nhi = (max(blo, a), min(bhi, b)) if q in BLOCK else (blo, bhi)
                if nlo > nhi:
                    continue
                r = search(k + 1, used | {j}, nlo, nhi, dict(assign, **{str(q): j}))
                if r:
                    return r
            return None
        r = search(0, frozenset(), blo_s, bhi_s, {})
        if r:
            print(json.dumps({'verdict': 'PASS', 'g': g, 'pi': r}))
            sys.exit(0)
    print(json.dumps({'verdict': 'FAIL'}))
    sys.exit(1)


if __name__ == '__main__':
    main()
