"""type-level comparison of tree certificates (AC) and the fixed-angle LP on a FIXED relation spec.
modes:
  e1grid   : E1 spec, block angle th (6 block squares), 7's angle phi, frame axis-parallel (pocket-theorem type)
  burnsgrid: Burns spec, block angle b (5 block squares), pocket square 2's angle free
  e1free R N : E1 spec with random E-E face choices, all 17 angles perturbed uniformly in [-R,R] deg, N samples
output: JSON lines to stdout."""
import sys, json, math, random, time
import numpy as np
from g11core import ac_bound, lp_bound, omega_dir
from typefam import type_spec, rels_from_spec, golden_min
from data import load_e1, load_burns, U

LB = 4.677648294965133


def spec_alts(P, tol=1e-9):
    """for each pair: list of (k,m) faces whose gap is within tol of the max (E-E contacts have 2)."""
    P = np.asarray(P, float)
    n = len(P)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            cand = []
            for k in (i, j):
                for m in range(4):
                    a = P[k, 2] + m * math.pi / 2
                    nn = (math.cos(a), math.sin(a))
                    g = nn[0] * (P[j, 0] - P[i, 0]) + nn[1] * (P[j, 1] - P[i, 1]) - 0.5 * (
                        omega_dir(P[i, 2], nn) + omega_dir(P[j, 2], nn))
                    cand.append((g, k, m))
            gmax = max(c[0] for c in cand)
            out.append((i, j, [(k, m) for (g, k, m) in cand if g >= gmax - tol], gmax))
    return out


def lp_ac(angles, spec):
    rels = rels_from_spec(angles, spec)
    wax = np.abs(np.cos(angles)) + np.abs(np.sin(angles))
    lp = lp_bound(wax, rels)
    ac = ac_bound(wax, rels, lp + 1e-6, Llo=max(3.0, lp - 1.0))
    return lp, ac


def f_chain(th):
    return (3 + 2 * math.cos(th) + 3 * math.sin(th)) / (math.cos(th) + math.sin(th))


def e1grid():
    P, L = load_e1()
    spec = type_spec(P)
    ang0 = P[:, 2].copy(); blk = [0, 3, 4, 5, 8, 13]
    th0, ph0 = ang0[3], ang0[7]

    def angles(th, ph):
        a = ang0.copy(); a[blk] = th; a[7] = ph
        return a
    for dth in [-20, -15, -10, -7, -5, -3, -2, -1, -0.5, -0.2, -0.05, 0, 0.05, 0.2, 0.5, 1, 2, 3]:
        th = th0 + math.radians(dth)
        phs = [ph0 + math.radians(d) for d in np.arange(-20, 20.01, 0.5)]
        vals = [lp_ac(angles(th, ph), spec) for ph in phs]
        lps = np.array([v[0] for v in vals]); acs = np.array([v[1] for v in vals])
        k = int(np.nanargmin(lps)); ka = int(np.nanargmin(acs))
        a, b = phs[max(k - 1, 0)], phs[min(k + 1, len(phs) - 1)]
        phl, lpm = golden_min(lambda p: lp_ac(angles(th, p), spec)[0], a, b, 30)
        a, b = phs[max(ka - 1, 0)], phs[min(ka + 1, len(phs) - 1)]
        pha, acm = golden_min(lambda p: lp_ac(angles(th, p), spec)[1], a, b, 30)
        maxgap = float(np.nanmax(lps - acs))
        print(json.dumps({'mode': 'e1grid', 'dth_deg': dth, 'f_minus_U': f_chain(th) - U,
                          'lp_min_minus_U': lpm - U, 'phi_lp_deg': math.degrees(phl - ph0),
                          'ac_min_minus_U': acm - U, 'phi_ac_deg': math.degrees(pha - ph0),
                          'max_lp_minus_ac_on_phi_grid': maxgap}), flush=True)


def burnsgrid():
    P, L = load_burns()
    spec = type_spec(P)
    ang0 = P[:, 2].copy(); blk = [1, 4, 10, 11, 14]
    b0, p0 = ang0[1], ang0[2]

    def angles(b, p):
        a = ang0.copy(); a[blk] = b; a[2] = p
        return a
    for db in [-20, -10, -5, -3, -2, -1, -0.5, -0.2, 0, 0.2, 0.5, 1, 2, 3, 5]:
        b = b0 + math.radians(db)
        phs = [p0 + math.radians(d) for d in np.arange(-20, 20.01, 1.0)]
        vals = [lp_ac(angles(b, ph), spec) for ph in phs]
        lps = np.array([v[0] for v in vals]); acs = np.array([v[1] for v in vals])
        k = int(np.nanargmin(lps)); ka = int(np.nanargmin(acs))
        pl, lpm = golden_min(lambda p: lp_ac(angles(b, p), spec)[0], phs[max(k - 1, 0)], phs[min(k + 1, len(phs) - 1)], 30)
        pa, acm = golden_min(lambda p: lp_ac(angles(b, p), spec)[1], phs[max(ka - 1, 0)], phs[min(ka + 1, len(phs) - 1)], 30)
        print(json.dumps({'mode': 'burnsgrid', 'db_deg': db, 'f_minus_LB': f_chain(b + math.pi / 2) - LB,
                          'lp_min_minus_U': lpm - U, 'lp_min_minus_LB': lpm - LB, 'ac_min_minus_U': acm - U,
                          'max_lp_minus_ac_on_grid': float(np.nanmax(lps - acs))}), flush=True)


def e1free(R, N, seed=1):
    rng = random.Random(seed)
    P, L = load_e1()
    alts = spec_alts(P)
    ang0 = P[:, 2].copy()
    for s in range(N):
        spec = [(i, j, *rng.choice(fl), g) for (i, j, fl, g) in alts]
        ang = ang0 + np.radians(np.array([rng.uniform(-R, R) for _ in range(17)]))
        lp, ac = lp_ac(ang, spec)
        print(json.dumps({'mode': 'e1free', 'R': R, 's': s, 'lp_minus_U': lp - U, 'ac_minus_U': ac - U,
                          'lp_minus_ac': lp - ac}), flush=True)


if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'e1grid':
        e1grid()
    elif m == 'burnsgrid':
        burnsgrid()
    elif m == 'e1free':
        e1free(float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1)
