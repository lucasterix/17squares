"""s1j_prop.py -- exact joint Stage-1 token-centre propagation (Team A run 20260924-18, consumer-design-v2).

Fractions only; own code; imports only v2_geom.py from this directory.

MODEL S1J (a sound relaxation of an si12 packing, at any L <= V).  Unknowns: the centres p_tok of the fourteen
tokens (k,l) not in H.  Constraints, all NECESSARY for an admissible packing of the class:
  (F)  p_tok in X_k x X_l (Fix, C14-FOUND; the V-boxes contain the L-boxes for every L <= V);
  (D1) |p - p'| >= 1 for two tokens (disjoint interiors of two unit squares: inscribed disks);
  (DT) |p_tok - z_T| >= R_T for every exceptional square T given by a centre box Z_T and a tilt box, where
       R_T = (1 + W_T)/2 and W_T is a rational LOWER bound of w(t - 1/64) over the T tilt box (Lemma E of the
       report: two unit squares with disjoint interiors and orientation distance delta have centre distance
       >= (1 + w(delta))/2; a token of tilt <= 1/64 and a T of unsigned tilt t in [t_lo, pi/4 - 1/64] have
       delta >= t - 1/64, and w is increasing on [0, pi/4]).
The token tilts, T2, the typing rows, XR and full square geometry are NOT used (dropping constraints is sound).

ALGORITHM (arc consistency on dyadic cell covers; sound).  cover[tok] is a list of closed boxes whose union
contains every feasible p_tok.  A cell is deleted if (DT) fails on all of it (max distance from the cell to Z_T
< R_T), or if for some neighbour token no cell of the neighbour's cover has max distance >= 1 to it.  A feasible
assignment keeps each of its cells (the cell containing p_tok is supported by the cell containing p_tok').
An empty cover therefore REFUTES the model (for the given T data).  Otherwise the result is NOT REFUTED
(inconclusive; no feasibility claim).  Boundary cells are split each level up to a depth cap.

Usage: python3 s1j_prop.py CASE DEPTH      CASE in {witness, witness_noT0, witness_noT1, nbhdN, control_si20}
       (nbhdN: T centre boxes z_i +- 1/N and the whole tilt boxes I_7, I_8)
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

import v2_geom as g

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.abspath(os.path.join(HERE, "..", ".."))


def w_lower(m_lo):
    """Rational lower bound of w(t - 1/64), t = 2 atan(m_lo): w(t-e) = (c+a)cos e - (c-a) sin e with
    cos e >= 1 - e^2/2, sin e <= e (c > a > 0 needs t < pi/4)."""
    c, a = g.frame(m_lo, 1)
    assert c > a > 0
    e = g.EPS
    return (c + a) * (1 - e * e / 2) - (c - a) * e


def r2_lower(m_lo):
    R = (1 + w_lower(m_lo)) / 2
    return R * R


def maxd2(b1, b2):
    (x0, x1), (y0, y1) = b1
    (u0, u1), (v0, v1) = b2
    dx = max(abs(x1 - u0), abs(u1 - x0))
    dy = max(abs(y1 - v0), abs(v1 - y0))
    return dx * dx + dy * dy


def mind2(b1, b2):
    (x0, x1), (y0, y1) = b1
    (u0, u1), (v0, v1) = b2
    dx = max(Fr(0), u0 - x1, x0 - u1)
    dy = max(Fr(0), v0 - y1, y0 - v1)
    return dx * dx + dy * dy


def split(b):
    (x0, x1), (y0, y1) = b
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return [((x0, xm), (y0, ym)), ((xm, x1), (y0, ym)), ((x0, xm), (ym, y1)), ((xm, x1), (ym, y1))]


def fix_box(tok, holes, L):
    k, l = tok
    return (g.centre_range(k, L), g.centre_range(l, L))


def propagate(holes, Ts, L, depth, log=None):
    """Ts: list of (name, centre box, R^2 lower bound).  Returns ('REFUTED', level, token) or ('NOT REFUTED', ...)."""
    toks = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    box = {t: fix_box(t, holes, L) for t in toks}
    nb = {t: [u for u in toks if u != t and mind2(box[t], box[u]) < 1] for t in toks}
    cover = {t: [box[t]] for t in toks}
    stats = []
    for level in range(depth + 1):
        if level > 0:
            for t in toks:
                new = []
                for c in cover[t]:
                    bnd = any(mind2(c, zb) < r2 for (_, zb, r2) in Ts) or \
                        any(not any(mind2(c, c2) >= 1 for c2 in cover[u]) for u in nb[t])
                    new.extend(split(c) if bnd else [c])
                cover[t] = new
        # T constraints
        for t in toks:
            cover[t] = [c for c in cover[t] if all(maxd2(c, zb) >= r2 for (_, zb, r2) in Ts)]
        changed = True
        while changed:
            changed = False
            for t in toks:
                keep = [c for c in cover[t] if all(any(maxd2(c, c2) >= 1 for c2 in cover[u]) for u in nb[t])]
                if len(keep) != len(cover[t]):
                    changed = True
                    cover[t] = keep
                if not keep:
                    stats.append((level, {u: len(cover[u]) for u in toks}))
                    if log:
                        log("level %d: cover of token %s EMPTY" % (level, t))
                    return ('REFUTED', level, t, stats)
        stats.append((level, {u: len(cover[u]) for u in toks}))
        if log:
            log("level %d: cells %s" % (level, sum(len(cover[u]) for u in toks)))
    return ('NOT REFUTED', depth, None, stats)


def witness_Ts(drop=()):
    Ts = []
    for i in range(2):
        if i in drop:
            continue
        z = g.W_Z[i]
        Ts.append(("T%d" % i, ((z[0], z[0]), (z[1], z[1])), r2_lower(g.W_M[i])))
    return Ts


def load_si20(fpath):
    w = json.load(open(fpath))
    Ts = []
    for i in range(2):
        m = abs(Fr(w['m'][i]))
        z = (Fr(w['T'][i][0]), Fr(w['T'][i][1]))
        Ts.append((m, z))
    if 'A' in w:
        toks = {(int(k[0]), int(k[1])): (Fr(v[0]), Fr(v[1])) for k, v in w['A'].items()}
    else:
        toks = {(int(k[0]), int(k[1])): (Fr(v[0]), Fr(v[1])) for k, v in w['cores'].items()}
    return Ts, toks


def main():
    case, depth = sys.argv[1], int(sys.argv[2])
    log = lambda s: print(s, flush=True)
    if case in ('witness', 'witness_noT0', 'witness_noT1'):
        drop = {'witness': (), 'witness_noT0': (0,), 'witness_noT1': (1,)}[case]
        for i in range(2):
            lo, hi = g.I(g.W_BOX[i])
            assert lo <= g.W_M[i] <= hi
        res = propagate(g.H_SI12, witness_Ts(drop), g.V, depth, log)
        print("S1J %s depth<=%d: %s at level %s token %s" % (case, depth, res[0], res[1], res[2]))
    elif case in ('pstar16', 'pstar18'):
        # named points: the XR discovery maximisers (float poses, rationalised; tilts at the box tops).
        # pstar16: run-16 out/disc_XR_7_8.log; pstar18: this run's out/disc_s1j_xr_box_7_8.log (S1J+XR model).
        if case == 'pstar16':
            ms = [g.I(7)[1], g.I(8)[1]]
            zs = [(Fr(1482496, 10 ** 6), Fr(3188498, 10 ** 6)), (Fr(2318315, 10 ** 6), Fr(2355896, 10 ** 6))]
        else:
            ms = [Fr(3868664, 10 ** 7), Fr(3927258, 10 ** 7)]
            zs = [(Fr(1396230, 10 ** 6), Fr(3269281, 10 ** 6)), (Fr(2105683, 10 ** 6), Fr(2553364, 10 ** 6))]
        Ts = [("T%d" % i, ((zs[i][0], zs[i][0]), (zs[i][1], zs[i][1])), r2_lower(ms[i])) for i in range(2)]
        res = propagate(g.H_SI12, Ts, g.V, depth, log)
        print("S1J %s depth<=%d: %s at level %s token %s" % (case, depth, res[0], res[1], res[2]))
    elif case.startswith('nbhd'):
        # uniform version: T_i centre in z_i +- delta (closed box), tilt m_i anywhere in the WHOLE box I_7 / I_8
        # (R lower bound from the lower endpoint m_lo; w(t-1/64) is increasing in t on the box).
        delta = Fr(1, int(case[4:]))
        Ts = []
        for i in range(2):
            lo, hi = g.I(g.W_BOX[i])
            z = g.W_Z[i]
            Ts.append(("T%d" % i, ((z[0] - delta, z[0] + delta), (z[1] - delta, z[1] + delta)), r2_lower(lo)))
        res = propagate(g.H_SI12, Ts, g.V, depth, log)
        print("S1J %s (delta=%s, tilts: whole I_7 x I_8) depth<=%d: %s at level %s token %s" %
              (case, delta, depth, res[0], res[1], res[2]))
    elif case == 'control_si20':
        files = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
                       glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
        assert len(files) == 9, len(files)
        bad = 0
        for f in files:
            Ts_raw, toks = load_si20(f)
            holes = frozenset(t for t in [(k, l) for k in range(4) for l in range(4)] if t not in toks)
            assert len(holes) == 2
            Ts = []
            for (m, z) in Ts_raw:
                if m <= Fr(1, 127) or m >= Fr(41421, 100000):
                    continue  # (DT) as coded needs 1/64 < t < pi/4 - 1/64; drop otherwise (sound)
                c, a = g.frame(m, 1)
                if not (c > a):
                    continue
                Ts.append(("T", ((z[0], z[0]), (z[1], z[1])), r2_lower(m)))
            # sanity: the actual token centres satisfy every S1J constraint
            for t, p in toks.items():
                bx = fix_box(t, holes, g.V)
                assert bx[0][0] <= p[0] <= bx[0][1] and bx[1][0] <= p[1] <= bx[1][1], (f, t)
                for (_, zb, r2) in Ts:
                    assert (p[0] - zb[0][0]) ** 2 + (p[1] - zb[1][0]) ** 2 >= r2, (f, t)
                for u, q in toks.items():
                    if u != t:
                        assert (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= 1
            res = propagate(holes, Ts, g.V, depth)
            print("CONTROL %s holes=%s T-constraints=%d: %s" % (os.path.basename(f), sorted(holes), len(Ts), res[0]))
            bad += res[0] == 'REFUTED'
        print("CONTROL si20: %d of 9 wrongly refuted" % bad)
    else:
        raise SystemExit("unknown case")


if __name__ == '__main__':
    main()
