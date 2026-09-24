"""adv_controls.py -- independent negative controls and survivor checks (worker rti-flow-adv).

  python adv_controls.py N    negative controls (exact): E1, E1p at tau = 0 (b = 1), E1R and E1V at V,
                              16 phase pairs {0,1/4,1/2,3/4}^2 each: flow >= 10 required, and the
                              ten axis centres (cores) must lie in E_b.
  python adv_controls.py S    survivors (exact jets on the whole interval (0, tau0]): C4 (b = 64/65 vs
                              actual squares; b = 1 vs 15/16 inner squares) and C8 (b = 1 - k tau).
  python adv_controls.py A    admissibility of C(tau) (seven squares) at sample points (exact).
Own code only (adv_k, adv_fam, adv_geo).
"""
from fractions import Fraction as Fr
import hashlib
import json
import os
import subprocess
import sys
import time

import adv_fam as F
import adv_geo as G
from adv_geo import J, CTX, Split, lt, le
from adv_k import KE, ROOT

HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def ok(c, msg):
    print(('  ok   ' if c else '  FAIL ') + msg, flush=True)
    if not c:
        FAIL.append(msg)


def git_json(commit, path, sha):
    raw = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{path}'], capture_output=True,
                         check=True).stdout
    if hashlib.sha256(raw).hexdigest() != sha:
        raise RuntimeError('hash mismatch ' + path)
    return json.loads(raw.decode('utf-8'))


def centre_free(p, octs, lo, hi):
    x, y = p
    if lt(x, lo) or lt(hi, x) or lt(y, lo) or lt(hi, y):
        return False
    for o in octs:
        inside = all(lt(x * n[0] + y * n[1], d) for (n, d) in o.cons)
        if inside:
            return False
    return True


PH = [Fr(0), Fr(1, 4), Fr(1, 2), Fr(3, 4)]


def negative_one(tag, L, obs, axis_centres, b, phases=PH):
    CTX.delta = None
    L, b = J(L), J(b)
    obsJ = [(J(zx), J(zy), c, s) for (zx, zy, c, s) in obs]
    octs = [G.Oct(zx, zy, c, s, J(1), b) for (zx, zy, c, s) in obsJ]
    free = all(centre_free((J(x), J(y)), octs, b / 2, L - b / 2) for (x, y) in axis_centres)
    ok(free, f'{tag}: all ten axis centres lie in E_b')
    worst = None
    for al in phases:
        for be in phases:
            res = G.analyse(L, obsJ, J(1), b, alpha=al, beta=be)
            worst = res['flow'] if worst is None else min(worst, res['flow'])
            if res['flow'] < 10:
                ok(False, f'{tag}: flow {res["flow"]} < 10 at phase ({al}, {be})')
    ok(worst is not None and worst >= 10, f'{tag}: min flow over {len(phases) ** 2} phase pairs = {worst} >= 10')
    return worst


def negatives():
    out = {}
    B = F.bases()
    for base in ('E1', 'E1p'):
        L, sq = B[base]
        obs = [sq[i] for i in F.T]
        ax = [(sq[i][0], sq[i][1]) for i in F.AX]
        out[base] = negative_one(f'{base} (tau = 0, b = 1)', L, obs, ax, KE.of(1))
    # E1R
    d = git_json('532630f', 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json',
                 '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70')
    L = KE.of(Fr(d['L']))
    sqs = [(KE.of(Fr(q['x'])), KE.of(Fr(q['y'])), KE.of(Fr(q['cos'])), KE.of(Fr(q['sin'])))
           for q in d['squares']]
    tilted = [i for i, q in enumerate(sqs) if not q[3].is_zero()]
    ok(tilted == list(F.T), f'E1R tilted squares {tilted}')
    ok(admissible(L, sqs), 'E1R: 17 squares admissible at V (own SAT check)')
    obs = [sqs[i] for i in tilted]
    ax = [(sqs[i][0], sqs[i][1]) for i in range(17) if i not in tilted]
    out['E1R'] = negative_one('E1R (L = V, b = 1)', L, obs, ax, KE.of(1))
    # E1V
    d = git_json('8788a6b', 'teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json',
                 'e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb')
    L = KE.of(Fr(d['V']))
    sqs = []
    for q in d['squares_E1V']:
        h = Fr(q['half_angle_tangent'])
        c, s = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
        sqs.append((KE.of(Fr(q['cx'])), KE.of(Fr(q['cy'])), KE.of(c), KE.of(s), h))
    near = [i for i, q in enumerate(sqs) if q[4] == Fr(1, 10 ** 7)]
    ok([i for i in range(17) if i not in near] == list(F.T), 'E1V: tilted squares = T')
    ok(admissible(L, [q[:4] for q in sqs]), 'E1V: 17 squares admissible at V (own SAT check)')
    h = Fr(1, 10 ** 7)
    c, s = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
    bV = 1 / (c + s)
    print('   E1V core side b_V =', bV)
    obs = [sqs[i][:4] for i in F.T]
    ax = [(sqs[i][0], sqs[i][1]) for i in near]
    out['E1V'] = negative_one('E1V (L = V, b = b_V)', L, obs, ax, KE.of(bV))
    return out


# ----------------------------------------------------------------------------- SAT for squares
def verts(zx, zy, c, s, a):
    hu = (c * a / 2, s * a / 2)
    hv = (-s * a / 2, c * a / 2)
    return [(zx + e1 * hu[0] + e2 * hv[0], zy + e1 * hu[1] + e2 * hv[1])
            for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def separated(P, Q, normals):
    """closed convex polygons P, Q have disjoint interiors iff some normal of their edges separates
    them weakly (separating-axis theorem); a non-constant sign on a piece counts as failure."""
    for n in normals:
        try:
            p = [v[0] * n[0] + v[1] * n[1] for v in P]
            q = [v[0] * n[0] + v[1] * n[1] for v in Q]
            pmax = p[0]
            for x in p[1:]:
                pmax = G.jmax(pmax, x)
            pmin = p[0]
            for x in p[1:]:
                pmin = G.jmin(pmin, x)
            qmax = q[0]
            for x in q[1:]:
                qmax = G.jmax(qmax, x)
            qmin = q[0]
            for x in q[1:]:
                qmin = G.jmin(qmin, x)
            if le(pmax, qmin) or le(qmax, pmin):
                return True
        except Split:
            continue
    return False


def admissible(L, sqs, side=1):
    CTX.delta = None
    L = J(L)
    V = [verts(J(q[0]), J(q[1]), q[2], q[3], side) for q in sqs]
    for i in range(len(sqs)):
        for (x, y) in V[i]:
            if lt(x, J(0)) or lt(y, J(0)) or lt(L, x) or lt(L, y):
                return False
        for j in range(i + 1, len(sqs)):
            ns = [(sqs[i][2], sqs[i][3]), (-sqs[i][3], sqs[i][2]), (sqs[j][2], sqs[j][3]),
                  (-sqs[j][3], sqs[j][2])]
            if not separated(V[i], V[j], ns):
                return False
    return True


# ----------------------------------------------------------------------------- survivors
def witness(fam, b_of, a_side):
    """ten axis cores of side b (jet) at E1's (E1p's) axis centres, coordinates L0 - 1/2, L0 - 3/2
    following the wall L(tau); against the seven squares of C(tau) of side a; whole (0, tau0]."""
    L0, sq0, v, dL, tau0 = F.family(fam)
    CTX.delta = KE.of(tau0)
    CTX.closed = True
    L = J(L0, dL)
    b = b_of
    a = a_side

    def anchor(u):
        for k in (Fr(1, 2), Fr(3, 2)):
            if (u - (L0 - k)).is_zero():
                return L - k
        return J(u)
    cores = [(i, anchor(sq0[i][0]), anchor(sq0[i][1])) for i in F.AX]
    obs = [(i, J(sq0[i][0], v[i][0]), J(sq0[i][1], v[i][1]), sq0[i][2], sq0[i][3]) for i in F.T]
    try:
        for (i, x, y) in cores:
            for g in (x - b / 2, y - b / 2, L - x - b / 2, L - y - b / 2):
                if g.sign() < 0:
                    return False, f'core {i} outside'
        for p in range(10):
            for q in range(p + 1, 10):
                (i, xa, ya), (j, xc, yc) = cores[p], cores[q]
                if not ((xa - xc - b).sign() >= 0 or (xc - xa - b).sign() >= 0 or
                        (ya - yc - b).sign() >= 0 or (yc - ya - b).sign() >= 0):
                    return False, f'cores {i},{j} overlap'
    except Split:
        return False, 'non-constant sign (container/core)'
    one, zero = KE.of(1), KE.of(0)
    for (i, x, y) in cores:
        P = [(x - b / 2, y - b / 2), (x + b / 2, y - b / 2), (x + b / 2, y + b / 2), (x - b / 2, y + b / 2)]
        for (j, zx, zy, c, s) in obs:
            Q = verts(zx, zy, c, s, a)
            if not separated(P, Q, [(one, zero), (zero, one), (c, s), (-s, c)]):
                return False, f'core {i} meets square {j}'
    return True, None


def survivors():
    out = {}
    for fam in F.FAMILIES:
        g1, w1 = witness(fam, J(Fr(64, 65)), J(1))
        ok(g1, f'C4(i) {fam}: ten cores of side 64/65 beside C(tau) on (0, tau0] ({w1})')
        g2, w2 = witness(fam, J(1), J(Fr(15, 16)))
        ok(g2, f'C4(ii) {fam}: ten unit axis squares beside the 15/16 inner squares on (0, tau0] ({w2})')
        kstar, tried = None, {}
        for k in (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128):
            g, w = witness(fam, J(1, -k), J(1))
            tried[k] = w or 'placed'
            if g:
                kstar = k
                break
        print(f'   C8 {fam}: least listed k with the E1-centred witness: {kstar}; {tried}', flush=True)
        out[fam] = {'C4i': g1, 'C4ii': g2, 'C8_kstar': kstar, 'C8_tried': {str(k): v for k, v in tried.items()}}
    return out


def admissibility_samples():
    out = {}
    for fam in F.FAMILIES:
        L0, sq0, v, dL, tau0 = F.family(fam)
        res = []
        for t in (tau0 / 1000, tau0 / 3, tau0 / 2, tau0):
            L, conf = F.config_at(fam, t)
            good = admissible(L, [conf[i] for i in F.T])
            res.append((str(t), good))
            ok(good, f'{fam}: C(tau) admissible in [0, L(tau)]^2 at tau = {t}')
        out[fam] = res
    return out


def main():
    what = sys.argv[1]
    t0 = time.time()
    rec = {}
    if 'N' in what:
        rec['negative'] = negatives()
    if 'S' in what:
        rec['survivors'] = survivors()
    if 'A' in what:
        rec['admissibility'] = admissibility_samples()
    rec['fail'] = FAIL
    os.makedirs(os.path.join(HERE, 'logs'), exist_ok=True)
    with open(os.path.join(HERE, 'logs', f'controls_{what}.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rec, f, indent=1, default=str)
    print(f'time {time.time() - t0:.1f}s')
    print('ADV CONTROLS:', 'PASS' if not FAIL else 'FAIL ' + str(FAIL))


if __name__ == '__main__':
    main()
