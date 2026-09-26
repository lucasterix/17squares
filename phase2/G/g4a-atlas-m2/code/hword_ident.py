"""Identify a TIGHT h-word (Definition hword, M2 frame) in every atlas level (FLOAT), in any of the 8 D4 images, and
compute its seven open-cell margins (octagon cells of the links K1-K7, transverse and candidate conditions).
A level is 'covered by Cor. open' if: a tight h-word exists, its hub angle (block angle, reduced to (0,90)) is in
[39.5, 80] deg, all block squares are exactly parallel and frame squares exactly axis-parallel at the basin (window 0), and
all seven cell margins are > 0 (the basin lies in the interior of the certified open type).
Writes runs/hword_ident.json."""
import sys, json, math, itertools
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from cclib import normalize, signed_tilt_deg

ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2'
U = 4.675530093604550951634
TOL = 2e-7


def om(x):
    return abs(math.cos(x)) + abs(math.sin(x))


def d4(P, L, k, m):
    """apply rotation by k*90 deg (about the centre) then optional mirror x -> L - x; angles transformed."""
    Q = np.array(P, float)
    for _ in range(k):
        x, y, t = Q[:, 0].copy(), Q[:, 1].copy(), Q[:, 2].copy()
        Q[:, 0], Q[:, 1], Q[:, 2] = L - y, x, t + math.pi / 2
    if m:
        Q[:, 0] = L - Q[:, 0]; Q[:, 2] = -Q[:, 2]
    return Q


def F(b):
    c, s = math.cos(b), math.sin(b)
    return (2 + 3 * c + 2 * s + 2 * c * s + s * s) / (1 + c * s)


def find(P, L):
    n = len(P)
    tilt = [signed_tilt_deg(t) for t in P[:, 2]]
    ax = [i for i in range(n) if abs(tilt[i]) < 1e-6]
    groups = {}
    for i in range(n):
        if abs(tilt[i]) >= 1e-6:
            b = math.radians(tilt[i] % 90.0)
            key = round(tilt[i] % 90.0, 6)
            groups.setdefault(key, []).append(i)
    out = []
    for key, G in groups.items():
        if len(G) < 4:
            continue
        b = math.radians(key)
        c, s = math.cos(b), math.sin(b)
        u = np.array([c, s]); v = np.array([-s, c])
        z = P[:, :2]
        if abs(F(b) - L) > 1e-6:
            continue
        # Y: axis square with b_Y(u) = L(c+s)
        for Y in ax:
            if abs(u @ z[Y] + (c + s) / 2 - L * (c + s)) > TOL:
                continue
            for A3 in G:
                if abs(u @ z[Y] - (c + s) / 2 - (u @ z[A3] + 0.5)) > TOL:
                    continue
                for A2 in G:
                    if A2 == A3 or abs(u @ z[A3] - 0.5 - (u @ z[A2] + 0.5)) > TOL:
                        continue
                    for A1 in G:
                        if A1 in (A2, A3) or abs(u @ z[A2] - 0.5 - (u @ z[A1] + 0.5)) > TOL:
                            continue
                        for X in ax:
                            if abs(z[X][0] - 0.5) > TOL or abs(z[A1][0] - (c + s) / 2 - 1.0) > TOL:
                                continue
                            for B in G:
                                if B in (A1, A2, A3) or abs(v @ z[A1] - 0.5 - (v @ z[B] + 0.5)) > TOL:
                                    continue
                                for Z in ax:
                                    if Z in (X, Y) or abs(z[Z][1] - 0.5) > TOL:
                                        continue
                                    if abs(v @ z[B] - 0.5 - (v @ z[Z] + (c + s) / 2)) > TOL:
                                        continue
                                    for W in ax:
                                        if W in (X, Y, Z) or abs(z[W][0] - (L - 0.5)) > TOL or abs(z[W][0] - z[Z][0] - 1.0) > TOL:
                                            continue
                                        out.append(dict(b_deg=key, X=X, A1=A1, A2=A2, A3=A3, Y=Y, B=B, Z=Z, W=W))
    return out


def cell_margins(P, idn):
    """octagon-cell margins of the seven links (min over transverse |m.D|<rho and candidate n.D>-rho conditions)."""
    th = P[:, 2]; z = P[:, :2]
    b = math.radians(idn['b_deg'])
    links = [('K1', idn['X'], idn['A1'], 'nA', 0.0), ('K2', idn['A1'], idn['A2'], 'pp', b), ('K3', idn['A2'], idn['A3'], 'pp', b),
             ('K4', idn['A3'], idn['Y'], 'nA', b), ('K5', idn['B'], idn['A1'], 'pp', b + math.pi / 2),
             ('K6', idn['Z'], idn['B'], 'nB', b + math.pi / 2), ('K7', idn['Z'], idn['W'], 'pp', 0.0)]
    res = {}
    for (name, A, Bq, kind, nom) in links:
        pA, pB = th[A], th[Bq]
        rho = 0.5 * (1 + om(pA - pB))
        nn = lambda p, d: p + round((d - p) / (math.pi / 2)) * math.pi / 2
        nA, nB = nn(pA, nom), nn(pB, nom); tA, tB = nn(pA, nom + math.pi / 2), nn(pB, nom + math.pi / 2)
        D = z[Bq] - z[A]
        dot = lambda a: math.cos(a) * D[0] + math.sin(a) * D[1]
        if kind == 'pp':
            cand, trans = [nA, nB], [tA, tB]
        elif kind == 'nA':
            cand, trans = [nA], [tA, nB, tB]
        else:
            cand, trans = [nB], [tB, nA, tA]
        m_t = min(rho - abs(dot(a)) for a in trans)
        m_c = min(dot(a) + rho for a in cand)
        res[name] = min(m_t, m_c)
    return res


if __name__ == '__main__':
    reps = {}
    for line in open(ME + '/data/atlas_configs.jsonl'):
        d = json.loads(line)
        reps.setdefault('%.6f' % d['L'], []).append(d)
    out = {}
    for Lk in sorted(reps, key=float):
        found = None
        for d in reps[Lk]:
            P0 = np.array(d['P'], float); L = d['L']
            for k in range(4):
                for m in (False, True):
                    P = d4(P0, L, k, m)
                    ids = find(P, L)
                    if ids:
                        scored = sorted(((min(cell_margins(P, i_).values()), k_) for k_, i_ in enumerate(ids)), reverse=True)
                        idn = ids[scored[0][1]]
                        cm = cell_margins(P, idn)
                        found = dict(variant=d['ids'][0], d4=[k, m], ident=idn, n_ident=len(ids), cell_margins=cm,
                                     min_margin=float(min(cm.values())), hub_deg=idn['b_deg'],
                                     covered=bool(39.5 <= idn['b_deg'] <= 80.0 and min(cm.values()) > 0))
                        break
                if found: break
            if found: break
        if found:
            out[Lk] = found
            print('%s  h-word  hub %.4f deg  roles X,A1,A2,A3,Y,B,Z,W = %s  min cell margin %.4f  covered=%s' % (
                Lk, found['hub_deg'], [found['ident'][r] for r in ('X', 'A1', 'A2', 'A3', 'Y', 'B', 'Z', 'W')], found['min_margin'], found['covered']))
    json.dump(out, open(ME + '/runs/hword_ident.json', 'w'), indent=1)
    print('levels with a tight h-word:', len(out), ' covered:', sum(1 for v in out.values() if v['covered']))
