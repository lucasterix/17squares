# check_dual.py -- INDEPENDENT checker (second code path) for g2-dual-obstruction-v1 certificates.
# Own parser of the Kleddamag v1.1.0 data, own split transport, FLINT fmpq geometry, direct rule evaluation.
# Checks: masses >= 0, total 17, conditioned mass >= n_cond, conditioned positions lie in intervals with
# a_j <= tan(alpha/2) (arb, rigorous), positions in the closed envelope, and recomputes
# lambda = max_o load_o / M_o exactly.  Exit 0: obstruction confirmed (lambda < 1 and equal to the declared
# value); exit 3: rejected.
import sys, json, argparse
from flint import fmpq, arb, ctx

KCERT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge/data/kleddamag/certificate.json'


def Q(s):
    s = str(s)
    if '/' in s:
        a, b = s.split('/')
        return fmpq(int(a), int(b))
    if '.' in s:
        ip, fp = s.split('.')
        return fmpq(int(ip + fp), 10 ** len(fp))
    return fmpq(int(s))


class Bad(Exception):
    pass


def chk(c, m):
    if not c:
        raise Bad(m)


def imgs8(x, y, N):
    return {(x, y), (N - x, y), (x, N - y), (N - x, N - y), (y, x), (N - y, x), (y, N - x), (N - y, N - x)}


def rnd(q, D):
    # round half to even to a multiple of 1/D
    z = q * D
    f = z.p // z.q
    r = z - f
    if r > fmpq(1, 2) or (r == fmpq(1, 2) and f % 2 == 1):
        f += 1
    return fmpq(f, D)


def build(T, D=10 ** 12):
    c = json.load(open(KCERT))
    DK = c['coordinate_denominator']
    LK = Q(c['L']); AK = Q(c['A'])
    NKq = LK * DK
    chk(NKq.q == 1, "L*D not integral")
    NK = int(NKq.p)
    TK = LK / AK
    d = T - TK
    half = TK / 2
    def f(x):
        return x if x < half else (x + d if x > half else T / 2)
    sites = []
    for (x, y, w) in c['point_orbits']:
        for (a, b) in sorted(imgs8(x, y, NK)):
            sites.append((rnd(f(fmpq(a, DK) / AK), D), rnd(f(fmpq(b, DK) / AK), D)))
    chk(len(set(sites)) == len(sites), 'duplicate transported sites')
    orbits = []
    for e in c['threshold_orbits']:
        n = len(e['sets'][0])
        k = e['threshold']
        if 'winning_masks' in e:
            ms = e['winning_masks']
            tab = [1 if any((st & m) == m for m in ms) else 0 for st in range(1 << n)]
            bud = 1
        else:
            a = e.get('coefficients', [1] * n)
            tab = [1 if sum(a[j] for j in range(n) if st >> j & 1) >= k else 0 for st in range(1 << n)]
            bud = sum(a) // k
        orbits.append(([tuple(img) for img in e['sets']], tab, bud * len(e['sets'])))
    return sites, orbits


def half_angle_rows(n=2048, top=fmpq(207107, 500000), eps=fmpq(1, 10 ** 11)):
    out = []
    for i in range(n):
        a = top * i / n; b = top * (i + 1) / n; t = (a + b) / 2
        def cs(u):
            return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)
        ct, st = cs(t)
        g = []
        for u in (a, b):
            cu, su = cs(u)
            dot = ct * cu + st * su
            cr = ct * su - st * cu
            cr = cr if cr >= 0 else -cr
            chk(dot > 0 and dot >= cr, 'span')
            g.append(dot + cr)
        gm = max(g)
        B = (1 - eps) / gm
        r = min(sum(cs(a)), sum(cs(b))) / 2
        out.append((a, b, t, B, r))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cert')
    a = ap.parse_args()
    try:
        cert = json.load(open(a.cert))
        chk(cert.get('kind') == 'g2-dual-obstruction-v1', 'kind')
        T = Q(cert['T'])
        alpha = cert['alpha_deg']
        ncond = int(cert['n_cond'])
        ctx.prec = 200
        tan_half = arb.tan(arb.pi() * arb(fmpq(int(round(alpha * 10 ** 6)), 10 ** 6)) / 360)
        chk(abs(alpha * 10 ** 6 - round(alpha * 10 ** 6)) < 1e-6, 'alpha must have <= 6 decimals')
        sites, orbits = build(T)
        rows = half_angle_rows()
        # site -> list of (orbit, image, bit)
        tot = fmpq(0); cm = fmpq(0)
        loads = [fmpq(0)] * len(orbits)
        for (j, xs, ys, ms, cflag) in cert['positions']:
            j = int(j); cx, cy, m = Q(xs), Q(ys), Q(ms)
            chk(m >= 0, 'negative mass')
            A_, B_, t, Bc, r = rows[j]
            chk(r <= cx <= T - r and r <= cy <= T - r, 'position outside envelope (interval %d)' % j)
            if cflag:
                ok = (mode_cond(cert['mode'], A_, B_, tan_half))
                chk(ok, 'conditioned flag on an interval outside the class (interval %d)' % j)
                cm += m
            tot += m
            p_, q_ = t.p, t.q
            C, S, R = q_ * q_ - p_ * p_, 2 * p_ * q_, q_ * q_ + p_ * p_
            lim = Bc * R / 2
            cap = set()
            for idx, (x, y) in enumerate(sites):
                dx, dy = x - cx, y - cy
                u = C * dx + S * dy
                if u > lim or -u > lim:
                    continue
                v = -S * dx + C * dy
                if v <= lim and -v <= lim:
                    cap.add(idx)
            for oi, (imgs, tab, M_o) in enumerate(orbits):
                val = 0
                for img in imgs:
                    st = 0
                    for bit, s in enumerate(img):
                        if s in cap:
                            st |= 1 << bit
                    if st:
                        val += tab[st]
                if val:
                    loads[oi] += m * val
        chk(tot == 17, 'total mass %s != 17' % tot)
        chk(cm >= ncond, 'conditioned mass %s < %d' % (cm, ncond))
        lam = max(loads[oi] / orbits[oi][2] for oi in range(len(orbits)) if orbits[oi][2] > 0)
        chk(lam == Q(cert['lam']), 'declared lambda differs: %s vs %s' % (lam, cert['lam']))
        chk(lam < 1, 'lambda >= 1: no obstruction')
        print(json.dumps(dict(status='OBSTRUCTION_CONFIRMED', lam=str(lam), lam_float=float(lam.p) / float(lam.q),
                              positions=len(cert['positions']), cond_mass=str(cm))))
        sys.exit(0)
    except Bad as e:
        print(json.dumps(dict(status='REJECTED', reason=str(e))))
        sys.exit(3)


def mode_cond(mode, a, b, tan_half):
    if mode == 'A':   # conditioned: tilt <= alpha possible only via a_j <= tan(alpha/2); require certainty
        return bool(arb(a) < tan_half)
    if mode == 'B':
        return bool(arb(b) > tan_half)
    return False


if __name__ == '__main__':
    main()
