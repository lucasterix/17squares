"""Boundary-tight soundness test of adv_box's chord lower bound (a test, not a certificate).
adv_selftest.py samples tilts spread over (delta, beta]; there the width bound w_beta^+ has slack,
so a small unsafe inflation of the bound can go unnoticed.  Here the configurations are TIGHT:
  * tilt: rational Pythagorean angle with sin t <= (sin beta)^- and within ~1e-12 of it, so the
    actual width w is within ~1e-11 of w_beta^+ (checked: w <= w_beta^+);
  * centre: touching the left wall (x = w/2, so W(x) = 2x = w exactly), touching the right wall,
    or interior;
  * boxes: the actual centre at a corner or inside; targets: points or short intervals, the
    actual line position chosen at the far end;
and it asserts  lb_exact(box, target) <= actual chord  exactly, recording the tightness
min(actual/lb) over lb > 0.  Then the same draws are replayed with three unsafe mutations of
adv_box (chord bound +1%, monotone wall piece at the wrong endpoint, middle piece with the
smallest corner distance), each of which must be caught.
Usage: python adv_selftest_tight.py [N] [SEED]
"""
import sys, random
from fractions import Fraction as F
import adv_kernel as AK
import adv_box as AB

N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 4242
V = AK.V


def tight_square(row):
    """rational Pythagorean (c, s) with s <= sin(beta)^- and s > sin(beta)^- - 1e-12."""
    _, _, bsl, _ = AK.angle_enc(AK.ROW_CHOICES[row][2], 'deg')
    # s = 2tau/(1+tau^2) increasing in tau on [0,1]; bisection in exact rationals
    lo, hi = F(0), F(1, 5)
    while True:
        mid = (lo + hi) / 2
        s = 2 * mid / (1 + mid * mid)
        if s <= bsl:
            lo = mid
        else:
            hi = mid
        s_lo = 2 * lo / (1 + lo * lo)
        if bsl - s_lo < F(1, 10 ** 12):
            break
    tau = lo
    c = (1 - tau * tau) / (1 + tau * tau); s = 2 * tau / (1 + tau * tau)
    return c, s, c + s


def chord(T, u):
    c, s, w = T
    u = abs(u)
    if u >= w / 2:
        return F(0)
    return min(1 / c, (w / 2 - u) / (c * s))


def draws(row, rng):
    R = AB.Row(row)
    T = tight_square(row)
    assert T[2] <= R.wb, 'width exceeds w_beta^+'
    w = T[2]
    out = []
    for t in range(N):
        k = t % 4
        if k in (0, 1):
            x = w / 2                                    # touches the left wall
        elif k == 2:
            x = V - w / 2                                # touches the right wall
        else:
            x = w / 2 + (V - w) * F(rng.randrange(10 ** 6 + 1), 10 ** 6)
        d = F(rng.randrange(1, 2001), 10 ** 5)           # box half-size up to 0.02
        shape = rng.randrange(3)
        if shape == 0:
            p, q = x, x
        elif shape == 1:
            p, q = x, x + d                               # centre at the left corner
        else:
            p, q = x - d, x                               # centre at the right corner
        p, q = max(p, R.wd / 2), min(q, V - R.wd / 2)
        side = 1 if (x < V / 2) == (rng.random() < 0.85) else -1
        off = F(rng.randrange(0, 5 * 10 ** 5), 10 ** 6)  # |x - L| in [0, 1/2)
        L = x + side * off
        e = F(rng.randrange(0, 500), 10 ** 5) if rng.random() < 0.5 else F(0)
        l1, l2 = (L, L + e) if side > 0 else (L - e, L)   # actual line at the NEAR end is L
        # actual line at the far end of the target interval (smallest chord):
        Lfar = l2 if side > 0 else l1
        out.append((p, q, l1, l2, x, Lfar))
    return R, T, out


def run(R, T, items):
    worst = None; npos = 0
    for (p, q, l1, l2, x, Lfar) in items:
        lb = R.lb_exact(p, q, l1, l2)
        act = chord(T, x - Lfar)
        if lb > act:
            return False, (str(p), str(q), str(l1), str(l2), str(x), str(lb), str(act)), None, npos
        if lb > 0:
            npos += 1
            r = act / lb
            if worst is None or r < worst:
                worst = r
    return True, None, worst, npos


def mutate(name):
    saved = (AB._G, AB._wall_piece, AB.lb_generic)
    if name == 'G_plus1pct':
        G0 = AB._G
        AB._G = lambda W, u, h, o, z: min(o, G0(W, u, h, o, z) * (F(101, 100) if isinstance(W, F) else 1.01))
    elif name == 'wall_left_end':
        W0 = AB._wall_piece
        def wp(a, e, L1, L2, wb, h, o, z, n):
            if e <= L1 and L2 < o:
                return AB._G(2 * a, L2 - a, h, o, z)
            return W0(a, e, L1, L2, wb, h, o, z, n)
        AB._wall_piece = wp
    elif name == 'mid_min_corner':
        def lbg(p, q, l1, l2, V_, wb, hw, h, o, z, n):
            u = min(abs(p - l1), abs(p - l2), abs(q - l1), abs(q - l2))
            return AB._G(min(wb, 2 * q, 2 * (V_ - p)), u, h, o, z)
        AB.lb_generic = lbg
    return saved


def restore(saved):
    AB._G, AB._wall_piece, AB.lb_generic = saved


if __name__ == '__main__':
    rng = random.Random(SEED)
    allok = True
    for row in ('F1', 'F13'):
        R, T, items = draws(row, rng)
        ok, bad, worst, npos = run(R, T, items)
        print('%s control: sound %s ; %d draws, %d with lb > 0 ; tightness min(actual/lb) = %.12f ; w_beta^+ - w = %.2e'
              % (row, ok, len(items), npos, float(worst) if worst else float('nan'), float(R.wb - T[2])))
        allok = allok and ok
        for mut in ('G_plus1pct', 'wall_left_end', 'mid_min_corner'):
            saved = mutate(mut)
            try:
                okm, badm, _, _ = run(R, T, items)
            finally:
                restore(saved)
            print('  mutant %-15s caught %s%s' % (mut, not okm, ('' if okm else '  first violation lb > actual at box/target/x ' + str(badm[:5]))))
            allok = allok and not okm
    print('TIGHT SELFTEST', 'OK (controls sound, every mutant caught)' if allok else 'FAILED')
    assert allok
