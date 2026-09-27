"""LOCAL radii for the h-word basins (path 1: python-flint arb, M2 frame, own link table K1..K7).

For every catalogued level with a tight h-word (runs/hword_ident.json) take its representative configuration P0
(exact binary64 values from data/atlas_configs.jsonl, D4 image as identified), the eight h-word squares
X, A1, A2, A3, Y, B, Z, W and signed representatives phi0 (block squares nearest to the hub b, frame squares nearest 0).
Claim checked here (exact interval arithmetic, outward rounded by arb):
  every configuration of the eight squares with |z_q - z0_q|_inf <= rp and |phi_q - phi0_q| <= ra (degrees)
  satisfies (T1) hub phi_B in I, (T2) |phi_A2-phi_A3|, |phi_A1-phi_A2|, |phi_B-phi_A1| <= w,
  (T3) |phi_q| <= w for q in {X, Y, Z, W}, (T4) Delta_j in F_j for the seven links K1..K7 (octagon cells).
Then the certified open h-word type (window w, hub range I) gives L >= U + 1e-5 for every packing containing them.
Usage: local_radii.py <w_deg_str> <I_lo> <I_hi> <ra_deg_str> [rp_str]  (without rp: bisect the largest rp, float rounding
down to 1e-3, then verify exactly at that rp and report).  Exit code 0 iff every basin verified.
"""
import sys, json, math
from fractions import Fraction as Fr
import numpy as np
from flint import arb, fmpq

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
sys.path.insert(0, ME + '/code')
from hword_ident import d4  # float D4 image (only used to fix the frame; the exact check uses the resulting binary64 values)

PI = arb.pi()


def A(x):
    """exact arb from a float or Fraction"""
    if isinstance(x, Fr):
        return arb(fmpq(x.numerator, x.denominator))
    f = Fr(float(x))
    return arb(fmpq(f.numerator, f.denominator))


def ball(c, r):
    """arb interval [c - r, c + r] (c, r arb; r >= 0)"""
    lo, hi = c - r, c + r
    return arb.union(lo, hi)


def om(t):
    return abs(t.cos()) + abs(t.sin())


def load_basins():
    H = json.load(open(ME + '/runs/hword_ident.json'))
    reps = {}
    for line in open(ME + '/data/atlas_configs.jsonl'):
        d = json.loads(line)
        reps[d['ids'][0]] = d
    out = []
    for Lk, h in sorted(H.items(), key=lambda kv: float(kv[0])):
        d = reps[h['variant']]
        P = d4(np.array(d['P'], float), d['L'], h['d4'][0], h['d4'][1])
        out.append((Lk, h, P))
    return out


def reps_k(P, idn):
    """k such that phi_q = theta_q + k pi/2 is the signed representative (block near hub b, frame near 0)"""
    b = idn['b_deg']; K = {}
    for role in ('A1', 'A2', 'A3', 'B'):
        K[role] = round((b - math.degrees(P[idn[role], 2])) / 90.0)
    for role in ('X', 'Y', 'Z', 'W'):
        K[role] = round((0.0 - math.degrees(P[idn[role], 2])) / 90.0)
    return K


def reps_deg(P, idn):
    """float representatives in degrees (reporting only)"""
    return {r: math.degrees(P[idn[r], 2]) + 90.0 * k for r, k in reps_k(P, idn).items()}


LINKS = [('K1', 'X', 'A1', 'nA', 'frame'), ('K2', 'A1', 'A2', 'pp', 'u'), ('K3', 'A2', 'A3', 'pp', 'u'),
         ('K4', 'A3', 'Y', 'nA', 'u'), ('K5', 'B', 'A1', 'pp', 'v'), ('K6', 'Z', 'B', 'nB', 'v'), ('K7', 'Z', 'W', 'pp', 'frame')]


def check(P, idn, w, I, ra, rp, exact=True):
    """returns (ok, min slack over all conditions [float of the arb lower bound], per-condition dict)"""
    K = reps_k(P, idn)
    D2R = PI / 180
    ra_a = A(ra) * D2R
    phi = {role: ball(A(P[idn[role], 2]) + K[role] * PI / 2, ra_a) for role in K}
    z = {role: (ball(A(P[idn[role], 0]), A(rp)), ball(A(P[idn[role], 1]), A(rp))) for role in K}
    w_a = A(w) * D2R
    sl = {}
    # (T1)
    sl['T1'] = min_lower([phi['B'] - A(I[0]) * D2R, A(I[1]) * D2R - phi['B']])
    # (T2) relative angles across the block tree
    sl['T2'] = min_lower([w_a - abs(phi['A2'] - phi['A3']), w_a - abs(phi['A1'] - phi['A2']), w_a - abs(phi['B'] - phi['A1'])])
    # (T3) frame tilts
    sl['T3'] = min_lower([w_a - abs(phi[q]) for q in ('X', 'Y', 'Z', 'W')])
    # (T4) cells.  Axes of a square with representative phi: u(phi + k pi/2); nominal directions pick k.
    b0 = A(idn['b_deg']) * D2R
    for (name, Ar, Br, kind, nomk) in LINKS:
        pA, pB = phi[Ar], phi[Br]
        rho = (1 + om(pA - pB)) / 2
        Dx, Dy = z[Br][0] - z[Ar][0], z[Br][1] - z[Ar][1]

        def ax(p, role, nom_deg_float):
            """axis of square `role` nearest to the nominal direction (k chosen from the float centre)"""
            c = math.degrees(float(p.mid()))  # float only selects k
            k = round((nom_deg_float - c) / 90.0)
            return p + k * PI / 2
        nom = {'frame': 0.0, 'u': idn['b_deg'], 'v': idn['b_deg'] + 90.0}[nomk]
        nA, nB = ax(pA, Ar, nom), ax(pB, Br, nom)
        tA, tB = ax(pA, Ar, nom + 90.0), ax(pB, Br, nom + 90.0)
        if kind == 'pp':
            cand, trans = [nA, nB], [tA, tB]
        elif kind == 'nA':
            cand, trans = [nA], [tA, nB, tB]
        else:
            cand, trans = [nB], [tB, nA, tA]
        dot = lambda t: t.cos() * Dx + t.sin() * Dy
        sl[name] = min_lower([rho - abs(dot(t)) for t in trans] + [dot(t) + rho for t in cand])
    ok = all(v[0] for v in sl.values())
    return ok, min(v[1] for v in sl.values()), {k: v[1] for k, v in sl.items()}


def min_lower(xs):
    """(all certified > 0, float of the smallest exact lower endpoint)"""
    return (all(x > 0 for x in xs), min(float(x.lower()) for x in xs))


if __name__ == '__main__':
    w = Fr(sys.argv[1]); I = (Fr(sys.argv[2]), Fr(sys.argv[3])); ra = Fr(sys.argv[4])
    rp_fixed = Fr(sys.argv[5]) if len(sys.argv) > 5 else None
    res = []; allok = True
    for Lk, h, P in load_basins():
        idn = h['ident']
        if rp_fixed is None:
            lo, hi = 0.0, 0.5
            for _ in range(40):
                mid = (lo + hi) / 2
                if check(P, idn, w, I, ra, Fr(mid))[0]:
                    lo = mid
                else:
                    hi = mid
            rp = Fr(math.floor(lo * 1000), 1000)
        else:
            rp = rp_fixed
        ok, m, sl = check(P, idn, w, I, ra, rp)
        # negative control: 1.5x the radius (and +0.005) must fail
        okn, mn, _ = check(P, idn, w, I, ra, rp * Fr(3, 2) + Fr(5, 1000))
        allok = allok and ok and (not okn)
        rdeg = reps_deg(P, idn)
        res.append(dict(level=Lk, variant=h['variant'], hub_deg=h['hub_deg'], rp=str(rp), ra_deg=str(ra), ok=ok, min_slack=m,
                        slack={k: v for k, v in sl.items()}, nc_ok=(not okn), nc_min_slack=mn,
                        rel_dev_deg=max(abs(rdeg['A2'] - rdeg['A3']), abs(rdeg['A1'] - rdeg['A2']), abs(rdeg['B'] - rdeg['A1'])),
                        frame_tilt_deg=max(abs(rdeg[q]) for q in ('X', 'Y', 'Z', 'W'))))
        print('%s %-6s hub %.4f  rp %s  ra %s deg  %s  min slack %.3e (binding %s)  NC(1.5rp+0.005) %s' % (
            Lk, h['variant'], h['hub_deg'], rp, ra, 'VERIFIED' if ok else 'FAIL', m, min(sl, key=sl.get),
            'rejected' if not okn else 'ACCEPTED(!)'), flush=True)
    tag = 'w%s_ra%s' % (str(w).replace('/', '_'), str(ra).replace('/', '_'))
    json.dump(dict(w=str(w), I=[str(I[0]), str(I[1])], ra=str(ra), results=res, all_ok=allok),
              open(ME + '/runs/local_radii_%s.json' % tag, 'w'), indent=1)
    print('ALL', 'VERIFIED' if allok else 'NOT VERIFIED', len(res), 'basins')
    sys.exit(0 if allok else 1)
