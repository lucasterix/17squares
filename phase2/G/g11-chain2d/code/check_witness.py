"""independent checker for the ceiling witnesses (gmpy2 mpq, vertex-based separation; no code shared with witness.py).
Checks for each certificate file:
  (a) every orientation (c,s) is an exact unit vector; every class direction is an exact unit vector;
  (b) P is a genuine packing: every pair separated by a face normal (vertex test), all vertices in [0,L_P]^2;
  (c) R equals the set of ALL pairs (i,j,d) with d in D and max_{Q_i} d.x <= min_{Q_j} d.x in P (vertex test);
  (d) the witness family W satisfies every relation of R (vertex test) and lies in [0,L_W]^2;
  (e) L_W < U_lo, where [U_lo,U_hi] is the exact isolating interval of U from e1_exact.json.
Negative controls per file: moved witness square, dropped relation, L_W := U_hi, non-unit angle -> must be rejected.
Exit 0 iff all certificates pass and all negative controls fire."""
import sys, json, glob, copy
import gmpy2
from gmpy2 import mpq

BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
E1 = json.load(open(BASE + '/phase1/shared/e1_exact.json'))
ULO = mpq(E1['U_isolating_interval'][0]); UHI = mpq(E1['U_isolating_interval'][1])


def q(s):
    return mpq(s)


def verts(z, cs):
    x, y = z; c, s = cs
    out = []
    for a in (mpq(1, 2), mpq(-1, 2)):
        for b in (mpq(1, 2), mpq(-1, 2)):
            out.append((x + a * c - b * s, y + a * s + b * c))
    return out


def sep(Vi, Vj, d):
    """True iff max over Vi of d.x <= min over Vj of d.x"""
    return max(d[0] * p[0] + d[1] * p[1] for p in Vi) <= min(d[0] * p[0] + d[1] * p[1] for p in Vj)


def check(cert):
    n = 17
    CS = [(q(c), q(s)) for c, s in cert['CS']]
    if any(c * c + s * s != 1 for c, s in CS):
        return 'non-unit orientation'
    D = [(q(a), q(b)) for a, b in cert['D']]
    if any(a * a + b * b != 1 for a, b in D):
        return 'non-unit direction'
    P = [(q(x), q(y)) for x, y in cert['P']]; LP = q(cert['L_P'])
    VP = [verts(P[i], CS[i]) for i in range(n)]
    for i in range(n):
        for p in VP[i]:
            if not (0 <= p[0] <= LP and 0 <= p[1] <= LP):
                return f'P square {i} not in container'
    for i in range(n):
        for j in range(i + 1, n):
            normals = []
            for k in (i, j):
                c, s = CS[k]
                normals += [(c, s), (-s, c), (-c, -s), (s, -c)]
            if not any(sep(VP[i], VP[j], d) for d in normals):
                return f'P pair {i},{j} overlaps'
    # (b') E1's separation type: the E1 face of every pair separates it; and the 19 pocket relations R_E1 hold
    for (i, j, k, m) in cert['spec_E1']:
        ck, sk = CS[k]
        nrm = [(ck, sk), (-sk, ck), (-ck, -sk), (sk, -ck)][m]
        if not sep(VP[i], VP[j], nrm):
            return f'E1 spec face fails for pair {i},{j}'
    ub = CS[3]; u = ub; v = (-ub[1], ub[0]); e1 = CS[7]; e2 = (-CS[7][1], CS[7][0]); ex = (mpq(1), mpq(0)); ey = (mpq(0), mpq(1))
    if not all(CS[k] == ub for k in (0, 3, 4, 5, 8, 13)) or not all(CS[k] == (1, 0) for k in (1, 2, 6, 10, 11, 12, 14, 15, 16)):
        return 'angle pattern (A_E1) fails'
    if not (e1[1] * ub[0] - e1[0] * ub[1] <= 0 and e1[0] >= 0 and e1[1] >= 0):
        return 'phi <= theta fails'
    RE1 = [(2, 6, ey), (6, 3, u), (3, 8, u), (8, 0, u), (0, 14, u), (12, 11, ex), (12, 13, v), (13, 3, v), (11, 16, ey),
           (16, 4, v), (4, 8, v), (16, 5, ey), (5, 0, v), (3, 15, v), (0, 10, v), (15, 7, e1), (7, 10, e1), (8, 7, v), (7, 1, e2)]
    for (i, j, nrm) in RE1:
        if not sep(VP[i], VP[j], nrm):
            return f'pocket relation {(i, j)} fails'
    Rset = set(tuple(r) for r in cert['R'])
    Rtrue = set((i, j, d) for i in range(n) for j in range(i + 1, n) for d in range(len(D)) if sep(VP[i], VP[j], D[d]))
    if Rset != Rtrue:
        return f'relation set mismatch ({len(Rset ^ Rtrue)} differences)'
    W = [(q(x), q(y)) for x, y in cert['W']]; LW = q(cert['L_witness'])
    VW = [verts(W[i], CS[i]) for i in range(n)]
    for i in range(n):
        for p in VW[i]:
            if not (0 <= p[0] <= LW and 0 <= p[1] <= LW):
                return f'W square {i} not in container'
    for (i, j, d) in Rset:
        if not sep(VW[i], VW[j], D[d]):
            return f'W violates relation {(i, j, d)}'
    if not (LW < ULO):
        return 'L_W not below U_lo'
    if not (ULO < UHI and abs(float(ULO) - 4.675530093604551) < 1e-14 and UHI - ULO < mpq(1, 10**30)):
        return 'U interval inconsistent'
    return 'OK'


files = sorted(glob.glob(sys.argv[1] + '/witness_*.json'))
allok = True
for fn in files:
    cert = json.load(open(fn))
    r = check(cert)
    LP = float(mpq(cert['L_P'])); LW = float(mpq(cert['L_witness']))
    print(f'{fn.split("/")[-1]}: {r}   L_P-U={LP - 4.675530093604551:.3e}  U-L_W={4.675530093604551 - LW:.3e}  #R={len(cert["R"])}')
    allok &= (r == 'OK')
    # negative controls
    ncs = []
    c1 = copy.deepcopy(cert); x, y = c1['W'][7]; c1['W'][7] = [str(mpq(x) + mpq(1, 1000)), y]
    c1b = copy.deepcopy(cert); x, y = c1b['W'][7]; c1b['W'][7] = [str(mpq(x) - mpq(1, 1000)), y]
    ncs.append(('move W7 +-1e-3', check(c1) != 'OK' or check(c1b) != 'OK'))
    c2 = copy.deepcopy(cert); c2['R'] = c2['R'][:-1]
    ncs.append(('drop relation', check(c2) != 'OK'))
    c3 = copy.deepcopy(cert); c3['L_witness'] = cert['U_hi']
    ncs.append(('L_W := U_hi', check(c3) != 'OK'))
    c4 = copy.deepcopy(cert); c, s = c4['CS'][3]; c4['CS'][3] = [str(mpq(c) + mpq(1, 10**9)), s]
    ncs.append(('non-unit angle', check(c4) != 'OK'))
    print('   negative controls:', ncs)
    allok &= all(v for _, v in ncs)
print('ALL_OK', allok, 'files', len(files))
sys.exit(0 if (allok and files) else 1)
