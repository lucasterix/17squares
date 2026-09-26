# e1_control.py -- consistency control: E1 (Bidwell) rescaled into the certificate container,
# charged with the FROZEN Kleddamag v1.1.0 sites/weights (MIT, Copyright (c) 2026 Kleddamag and
# contributors).  Own code (S8).  Since E1 is a packing, the 17 strict cores are pairwise disjoint
# and the budget argument forces sum of charges <= M; a violation would mean the budget logic is wrong.
#
# Parents: E1 float poses (container [0,U]^2, side 1) scaled by L/T_U with T_U = 4675530093604551/10^15 >= U,
# so parents have side A_U = L/T_U and lie in [0,L]^2.  Cores: interval of the reduced angle,
# B_U = (A_U - 10^-11)/gmax (recomputed for A_U), orientation theta(t), concentric.  Exact fmpq capture tests.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import fmpq
from pathb import parse, Q, trig
import pathb

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json'


def fq(x):
    n, d = float(x).as_integer_ratio()
    return fmpq(n, d)


def main():
    cert = json.load(open(os.path.join(HERE, 'data', 'certificate.json')))
    P = parse(cert)
    L = Q(cert['L'])
    D = P['D']
    TU = fmpq(4675530093604551, 10 ** 15)
    AU = L / TU
    kappa = L / TU
    ent = [[Q(v) for v in e] for e in cert['entries']]
    eps = fmpq(1, 10 ** 11)
    sites = [(fmpq(pt[0], D), fmpq(pt[1], D)) for (pt, w) in P['sites']]
    rules = [r for r in P['rules'] if r[2] > 0]
    M = P['budget']
    e1 = json.load(open(E1))

    def interval_of(phi):
        u = math.tan(phi / 2)
        for k, (a, b, t, B) in enumerate(ent):
            if float(a) <= u <= float(b):
                return k
        raise RuntimeError('angle not covered')

    def core_charge(cx, cy, k):
        a, b, t, Bc = ent[k]
        ct, st = trig(t)
        gmax = None
        for uu in (a, b):
            cu, su = trig(uu)
            g = ct * cu + st * su + abs(ct * su - st * cu)
            gmax = g if gmax is None or g > gmax else gmax
        B = (AU - eps) / gmax
        hb = B / 2
        cap = set()
        for i, (x, y) in enumerate(sites):
            dx, dy = x - cx, y - cy
            u = ct * dx + st * dy
            v = -st * dx + ct * dy
            if -hb <= u <= hb and -hb <= v <= hb:
                cap.add(i)
        F = 0
        for (img, tab, w, bud, oi) in rules:
            stt = 0
            for j, s in enumerate(img):
                if s in cap:
                    stt |= 1 << j
            F += w * tab[stt]
        r = AU * min(sum(trig(a)), sum(trig(b))) / 2
        in_env = (r <= cx <= L - r) and (r <= cy <= L - r)
        return F, B, ct, st, in_env, len(cap)

    out = []
    cores = []
    total = 0
    for sq in e1['squares']:
        x, y, c, s = sq['float']
        cx, cy = fq(x) * kappa, fq(y) * kappa
        phi = math.atan2(s, c) % (math.pi / 2)
        # candidate D4 images of the pose whose orientation lies in [0, pi/4]
        imgs = []
        for (p, q, r_, s_, e, f) in pathb.SYM:
            X = p * cx + q * cy + e * L
            Y = r_ * cx + s_ * cy + f * L
            # direction (c,s) transforms by the linear part
            dc, ds = p * c + q * s, r_ * c + s_ * s
            ph = math.atan2(ds, dc) % (math.pi / 2)
            if ph <= math.pi / 4 + 1e-15:
                imgs.append((X, Y, ph, p * s_ - q * r_))   # last entry: det of the linear part
        charges = []
        for (X, Y, ph, det) in imgs:
            k = interval_of(min(ph, math.pi / 4))
            F, B, ct, st, inenv, ncap = core_charge(X, Y, k)
            charges.append((F, k, inenv, ncap))
        F0, k0, inenv0, ncap0 = charges[0]
        X0, Y0, ph0, det0 = imgs[0]
        _, B0, ct0, st0, _, _ = core_charge(X0, Y0, k0)
        # core in the ORIGINAL frame: g^{-1}(core of g P); orientation theta_t if g is a rotation,
        # -theta_t (mod pi/2) if g is a reflection; centre = original parent centre
        cores.append((cx, cy, B0, ct0, st0 if det0 == 1 else -st0))
        total += F0
        out.append(dict(i=sq['i'], phi_deg=round(math.degrees(phi), 6), interval=k0, charge=F0,
                        ratio_to_M_over_17=F0 * 17 / M, in_envelope=inenv0, captured=ncap0,
                        d4_images_checked=len(charges), d4_equal=all(ch[0] == F0 for ch in charges)))
    # exact pairwise disjointness of the cores (separating axis test on closed squares)
    def verts(X, Y, B, ct, st):
        h = B / 2
        return [(X + e1_ * h * ct - e2 * h * st, Y + e1_ * h * st + e2 * h * ct) for e1_, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    disjoint = True
    for i in range(len(cores)):
        for j in range(i + 1, len(cores)):
            Vi = verts(*cores[i]); Vj = verts(*cores[j])
            sep = False
            for (ct, st) in ((cores[i][3], cores[i][4]), (cores[j][3], cores[j][4])):
                for ax in ((ct, st), (-st, ct)):
                    pi_ = [ax[0] * a + ax[1] * b for a, b in Vi]
                    pj_ = [ax[0] * a + ax[1] * b for a, b in Vj]
                    if max(pi_) < min(pj_) or max(pj_) < min(pi_):
                        sep = True
            if not sep:
                disjoint = False
    res = dict(T_U=str(TU), A_U=str(AU), M=M, total_charge=total, total_le_M=(total <= M), slack=M - total,
               ratio_total_over_M=total / M, cores_pairwise_disjoint=disjoint,
               all_in_envelope=all(o['in_envelope'] for o in out), all_d4_equal=all(o['d4_equal'] for o in out),
               squares=out)
    json.dump(res, open(os.path.join(HERE, 'out', 'e1_control.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'squares'}))
    for o in out:
        print(o)


if __name__ == '__main__':
    main()
