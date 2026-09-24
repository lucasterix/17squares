"""controls.py -- negative controls, survivor witness and mutations for the flow bound (worker rti-flow).

Replay (from this directory; Python 3.12 stdlib; never -O):
    python controls.py            -> last line  CONTROLS: PASS
Writes logs/controls.json.

C1  tau = 0 (E1 itself, and E1p), b = 1, actual obstacles: the flow bound is >= 10 for 16 phase
    pairs (alpha, beta) in {0, 1/4, 1/2, 3/4}^2, and each of E1's ten axis centres lies in E_1
    (exact in K).  E1 is an actual packing, so this MUST hold (negative control of the code).
C2  E1R (exact rational packing at V; lp-branch/e1_rational_at_V.json, committed 532630f, sha256
    80517f41...): the 17 squares are admissible (own check), b = 1, 16 phase pairs: flow >= 10; its
    ten axis centres are in E_1.
C3  E1V (struct-extremal/e1v_certificate.json, committed 8788a6b, sha256 e6198777...): the ten
    near-axis squares have half-angle tangent 1/10^7 (tilt 2 arctan 1e-7); core side
    b_V = 1/(cos + sin) (exact rational); 16 phase pairs: flow >= 10; the ten cores lie in E_{b_V}.
C4  Survivors, every family, all tau in (0, TAU0] (exact Jets): ten axis-parallel squares of side b
    centred at E1's axis centres (right column / top row anchored to the moving walls x = L(tau),
    y = L(tau)) lie in [0, L(tau)]^2, have pairwise disjoint interiors, and have interiors disjoint
    from the seven obstacles (separating-axis test on vertex projections, independent of the
    octagon formula), for (i) b = 64/65 (the ER6 core of a tilt-1/64 square), obstacles = the
    actual squares of C(tau); (ii) b = 1, obstacles = the 15/16 inner squares of ER6's rho = 1/128.
    Hence in both settings every centre/flow bound is >= 10 at every phase: the ER6 parameters
    (tilt 1/64, rho = 1/128) cannot see these families.
C5  Mutations at tau = TAU0 (exact K point), family H4, b = 1: deleting any one obstacle, or
    enlarging the container by 1/100, never lowers the flow (monotonicity of the bound).
C6  Phase robustness at tau = TAU0 (exact K point), families H4 and A@E1, b = 1: nine phase pairs
    (alpha, beta) in {0, 1/3, 2/3}^2 all give flow <= 9.
C7  Tilt loss at the single point tau = TAU0 (exact K), phase 0, actual obstacles: the flow bound for
    cores of side b = 1 - k*TAU0, k = 2, 3, 4, 6, 8, 12, 16, 24, 32 (stops at the first value >= 10).
    A statement about the bound at one phase and one tau, recorded to quantify the tilt loss.
C8  Survivor threshold on the whole interval (exact Jets): the least k in {2, 3, 4, 6, 8, 12, 16, 24,
    32, 48, 64, 96, 128} for which ten axis cores of side 1 - k*tau, centred at the E1 axis centres
    (wall-anchored), fit beside C(tau) for every tau in (0, TAU0].
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, HERE)
from families import config, check_cluster, bases, AXIS, T, TAU0  # noqa: E402
from flowgeo import (Jet, Obstacle, Region, flow_bound, sgn, lt, le, half,  # noqa: E402
                     StructureBreak)

FAIL = []
OUT = {}


def ok(c, m):
    if not c:
        FAIL.append(m)
        print('  FAILED:', m, flush=True)
    return c


def centre_free(reg, p):
    """p in E_b (exact): inside [b/2, L - b/2]^2 and outside every open octagon."""
    x, y = p
    if not (le(reg.lo, x) and le(x, reg.hi) and le(reg.lo, y) and le(y, reg.hi)):
        return False
    for fac in reg.facs:
        if all(lt(nx * x + ny * y, d) for (nx, ny, d) in fac):
            return False
    return True


def phases(n):
    return [Fr(i, n) for i in range(n)]


def flows(obs, L, b, ph):
    rv = Region(obs, L, b)
    rh = Region([o.transposed() for o in obs], L, b)
    vals = {}
    for a in ph:
        for bb in ph:
            vals[(str(a), str(bb))] = flow_bound(rv, rh, a * b, bb * b)
    return rv, vals


def git_bytes(commit, path):
    return subprocess.run(['git', 'show', f'{commit}:{path}'], cwd=ROOT, capture_output=True,
                          check=True).stdout


# ----------------------------------------------------------------------------- C1
def c1():
    print('C1: tau = 0 (E1, E1p), b = 1', flush=True)
    res = {}
    for fam, base in (('H4', 'E1'), ('A@E1p', 'E1p')):
        L, obs, _ = config(fam, 'at', tau=Fr(0))
        check_cluster(L, obs)
        rv, vals = flows(obs, L, Fr(1), phases(4))
        L0, sq0 = bases()[base]
        free = [centre_free(rv, (sq0[i][0], sq0[i][1])) for i in AXIS]
        ok(all(free), f'C1 {base}: all ten axis centres in E_1')
        ok(min(vals.values()) >= 10, f'C1 {base}: flow >= 10 at all 16 phases')
        # documentation: exact vertical projections at alpha = 0 (end points, and exact degeneracy)
        proj = []
        for k in range(5):
            Y, _ = rv.projection(Fr(k), Fr(k + 1))
            proj.append([[float(a), float(e), bool(sgn(e - a) == 0)] for (a, e) in Y])
        res[base] = {'flows': sorted(set(vals.values())), 'axis_centres_free': all(free),
                     'vertical_projections_alpha0_[a,b,isolated_point]': proj}
        print(f'  {base}: flows over 16 phases {sorted(set(vals.values()))}; axis centres free {all(free)}',
              flush=True)
    OUT['C1'] = res


# ----------------------------------------------------------------------------- C2, C3
def load_json_git(commit, path, sha):
    raw = git_bytes(commit, path)
    h = hashlib.sha256(raw).hexdigest()
    ok(h == sha, f'{path}@{commit} sha256 {h[:12]} expected {sha[:12]}')
    return json.loads(raw.decode('utf-8'))


def c2():
    print('C2: E1R at V, b = 1', flush=True)
    d = load_json_git('532630f', 'teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json',
                      '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70')
    L = Fr(d['L'])
    sq = [(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin'])) for q in d['squares']]
    for (x, y, c, s) in sq:
        ok(c * c + s * s == 1, 'E1R unit frame')
    allsq = [Obstacle(x, y, c, s, i) for i, (x, y, c, s) in enumerate(sq)]
    check_cluster(L, allsq)
    tilted = [o for o in allsq if o.s != 0]
    axis = [o for o in allsq if o.s == 0 and o.c == 1]
    ok(len(tilted) == 7 and len(axis) == 10, 'E1R: 7 tilted, 10 exactly axis-parallel')
    ok(sorted(o.label for o in tilted) == list(T), 'E1R tilted labels = S')
    rv, vals = flows(tilted, L, Fr(1), phases(4))
    free = [centre_free(rv, (o.zx, o.zy)) for o in axis]
    ok(all(free), 'C2 E1R: axis centres in E_1')
    ok(min(vals.values()) >= 10, 'C2 E1R: flow >= 10 at all 16 phases')
    OUT['C2'] = {'flows': sorted(set(vals.values())), 'axis_centres_free': all(free)}
    print(f'  E1R: flows {sorted(set(vals.values()))}; axis centres free {all(free)}', flush=True)


def c3():
    print('C3: E1V at V, b_V = 1/(cos + sin)', flush=True)
    d = load_json_git('8788a6b', 'teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json',
                      'e6198777246fc43de9e1fbb1d89cb5536de7e23279a77eb88545ec89e81ee6bb')
    L = Fr(d['V'])
    allsq = []
    for q in d['squares_E1V']:
        t = Fr(q['half_angle_tangent'])
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        allsq.append((Obstacle(Fr(q['cx']), Fr(q['cy']), c, s, q['i']), t))
    check_cluster(L, [o for (o, t) in allsq])
    tilted = [o for (o, t) in allsq if abs(t) > Fr(1, 1000)]
    near = [(o, t) for (o, t) in allsq if abs(t) <= Fr(1, 1000)]
    ok(len(tilted) == 7 and len(near) == 10, 'E1V: 7 tilted, 10 near-axis')
    ts = {t for (o, t) in near}
    ok(ts == {Fr(1, 10 ** 7)}, 'E1V near-axis half-angle tangent 1e-7')
    o0 = near[0][0]
    bV = 1 / (o0.c + o0.s)
    rv, vals = flows(tilted, L, bV, phases(4))
    free = [centre_free(rv, (o.zx, o.zy)) for (o, t) in near]
    ok(all(free), 'C3 E1V: ten cores in E_bV')
    ok(min(vals.values()) >= 10, 'C3 E1V: flow >= 10 at all 16 phases')
    OUT['C3'] = {'b_V': str(bV), 'flows': sorted(set(vals.values())), 'cores_free': all(free)}
    print(f'  E1V: b_V = 1 - {float(1 - bV):.3g}; flows {sorted(set(vals.values()))}; cores free {all(free)}',
          flush=True)


# ----------------------------------------------------------------------------- C4
def sat_disjoint_interiors(P, Q):
    """convex polygons P, Q (vertex lists, CCW): interiors disjoint iff some edge normal of P or Q
    separates them weakly (projection intervals overlap in at most one point)."""
    for R in (P, Q):
        m = len(R)
        for k in range(m):
            a, b = R[k], R[(k + 1) % m]
            n = (b[1] - a[1], a[0] - b[0])
            p = [n[0] * v[0] + n[1] * v[1] for v in P]
            q = [n[0] * v[0] + n[1] * v[1] for v in Q]
            try:
                if all(le(x, y) for x in p for y in q) or all(le(y, x) for x in p for y in q):
                    return True
            except StructureBreak:
                continue
    return False


def core_poly(x, y, b):
    h = half(b)
    return [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]


def c4():
    print('C4: survivors: (b = 64/65, a = 1) and (b = 1, a = 15/16), all families, (0, TAU0]', flush=True)
    res = {}
    for (b, a) in ((Fr(64, 65), 1), (Fr(1), Fr(15, 16))):
        res[f'b={b},a={a}'] = c4_one(b, a)
    OUT['C4'] = res


def witness(fam, b, a):
    """ten axis-parallel cores of side b (a number or a Jet in tau) centred at the E1 (E1p) axis centres,
    right column / top row anchored to the moving walls, against the seven squares of C(tau) shrunk to
    side a, on the whole interval (0, TAU0] (exact Jets).  Returns (True, None) if every check holds
    with a sign that is constant on the interval, else (False, first failing check)."""
    L, obs, tau0 = config(fam, 'jet')
    obs = [Obstacle(o.zx, o.zy, o.c, o.s, o.label, a) for o in obs]
    base = 'E1p' if fam == 'A@E1p' else 'E1'
    L0, sq0 = bases()[base]

    def anchor(u):
        # coordinates L0 - 1/2 and L0 - 3/2 follow the moving wall L(tau)
        for k in (Fr(1, 2), Fr(3, 2)):
            if (u - (L0 - k)).is_zero():
                return L - k
        return Jet(u, 0, tau0)
    cores = [(i, anchor(sq0[i][0]), anchor(sq0[i][1])) for i in AXIS]
    try:
        for (i, x, y) in cores:
            for g in (x - half(b), y - half(b), L - x - half(b), L - y - half(b)):
                if sgn(g) < 0:
                    return False, f'core {i} leaves the container'
        for ia in range(10):
            for ic in range(ia + 1, 10):
                (i, xa, ya), (j, xc, yc) = cores[ia], cores[ic]
                if not (sgn(xa - xc - b) >= 0 or sgn(xc - xa - b) >= 0 or
                        sgn(ya - yc - b) >= 0 or sgn(yc - ya - b) >= 0):
                    return False, f'cores {i},{j} overlap'
    except StructureBreak:
        return False, 'sign not constant on the interval'
    for (i, x, y) in cores:
        P = core_poly(x, y, b)
        for o in obs:
            if not sat_core_square(P, o):
                return False, f'core {i} meets square {o.label}'
    return True, None


def sat_core_square(P, o):
    """interiors of the axis-parallel core P (vertex list) and the square o disjoint iff one of the
    four tau-free edge normals (1,0), (0,1), (c,s), (-s,c) separates them weakly (separating-axis
    theorem for two convex polygons; the edge normals of both are among these four).  A sign that
    is not constant on the interval counts as 'not separated along this normal'."""
    Q = o.verts()
    for (nx, ny) in ((1, 0), (0, 1), (o.c, o.s), (-o.s, o.c)):
        p = [nx * v[0] + ny * v[1] for v in P]
        q = [nx * v[0] + ny * v[1] for v in Q]
        try:
            if all(le(x, y) for x in p for y in q) or all(le(y, x) for x in p for y in q):
                return True
        except StructureBreak:
            continue
    return False


def c4_one(b, a):
    res = {}
    for fam in ('H4', 'H3', 'H2', 'H1', 'A@E1', 'A@E1p'):
        good, why = witness(fam, b, a)
        ok(good, f'C4 {fam}: ten cores placed ({why})')
        res[fam] = {'tau0': str(TAU0[fam]), 'ten_cores_placed': bool(good)}
        print(f'  {fam}: b = {b}, obstacle side {a}: ten cores placed on (0, {TAU0[fam]}]: {good}', flush=True)
    return res


def c8():
    """exact survivor threshold: the least k in the list for which ten cores of side b = 1 - k*tau
    (a Jet) centred at the E1 axis centres fit beside C(tau) for EVERY tau in (0, TAU0].  Such a
    witness shows that no centre/strip/flow bound can exclude ten near-axis squares whose cores have
    side 1 - k*tau (i.e. tilt about k*tau) along the family.  Failure of the E1-centred witness at a
    smaller k proves nothing (other placements may exist)."""
    print('C8: survivor threshold b = 1 - k*tau on the whole interval (exact Jets)', flush=True)
    res = {}
    for fam in ('H4', 'H3', 'H2', 'H1', 'A@E1', 'A@E1p'):
        tau0 = TAU0[fam]
        tried = {}
        kstar = None
        for k in (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128):
            good, why = witness(fam, Jet(Fr(1), Fr(-k), tau0), 1)
            tried[k] = why or 'placed'
            if good:
                kstar = k
                break
        res[fam] = {'tau0': str(tau0), 'tried': tried, 'least_k_with_E1_centred_witness': kstar}
        ok(kstar is not None, f'C8 {fam}: some k <= 128 gives an E1-centred survivor witness')
        print(f'  {fam}: least k with an E1-centred witness of side 1 - k tau on (0, {tau0}]: {kstar}; '
              f'{tried}', flush=True)
    OUT['C8'] = res


# ----------------------------------------------------------------------------- C5, C6
def c5():
    print('C5: mutations at tau = TAU0 (H4, b = 1)', flush=True)
    tau0 = TAU0['H4']
    L, obs, _ = config('H4', 'at', tau=tau0)
    rv = Region(obs, L, Fr(1))
    rh = Region([o.transposed() for o in obs], L, Fr(1))
    f0 = flow_bound(rv, rh, Fr(0), Fr(0))
    res = {'base': f0, 'drop': {}}
    for k in range(len(obs)):
        ob2 = obs[:k] + obs[k + 1:]
        r1 = Region(ob2, L, Fr(1))
        r2 = Region([o.transposed() for o in ob2], L, Fr(1))
        f = flow_bound(r1, r2, Fr(0), Fr(0))
        res['drop'][obs[k].label] = f
        ok(f >= f0, f'C5 dropping square {obs[k].label} does not lower the flow')
    L2 = L + Fr(1, 100)
    r1 = Region(obs, L2, Fr(1))
    r2 = Region([o.transposed() for o in obs], L2, Fr(1))
    f = flow_bound(r1, r2, Fr(0), Fr(0))
    res['L_plus_1/100'] = f
    ok(f >= f0, 'C5 enlarging the container does not lower the flow')
    OUT['C5'] = res
    print(f'  base {f0}; drop one obstacle -> {res["drop"]}; L + 1/100 -> {f}', flush=True)


def c6():
    print('C6: phase robustness at tau = TAU0, b = 1', flush=True)
    res = {}
    for fam in ('H4', 'A@E1'):
        L, obs, _ = config(fam, 'at', tau=TAU0[fam])
        rv, vals = flows(obs, L, Fr(1), phases(3))
        ok(max(vals.values()) <= 9, f'C6 {fam}: flow <= 9 at all nine phases')
        res[fam] = sorted(set(vals.values()))
        print(f'  {fam}: flows over 9 phases {res[fam]}', flush=True)
    OUT['C6'] = res


def c7():
    """tilt loss at the single point tau = TAU0 (exact K), phase 0, actual obstacles: the flow bound
    for cores of side b = 1 - k*TAU0.  A value >= 10 means that this bound (at phase 0) cannot
    exclude ten near-axis squares of tilt about k*TAU0; it is a statement about the bound only."""
    print('C7: tilt loss at tau = TAU0 (exact point), phase 0: flow for b = 1 - k*TAU0', flush=True)
    res = {}
    for fam in ('H4', 'H3', 'H2', 'H1', 'A@E1', 'A@E1p'):
        t = TAU0[fam]
        L, obs, _ = config(fam, 'at', tau=t)
        row = {}
        for k in (2, 3, 4, 6, 8, 12, 16, 24, 32):
            b = 1 - k * t
            rv = Region(obs, L, b)
            rh = Region([o.transposed() for o in obs], L, b)
            val, det = flow_bound(rv, rh, Fr(0), Fr(0), detail=True)
            row[k] = [val, sum(det['cap_v']), sum(det['cap_h'])]
            if val >= 10:
                break
        res[fam] = {'tau0': str(t), 'k: [flow, sum_v, sum_h]': row,
                    'first_k_with_flow_ge_10': next((k for k, r in row.items() if r[0] >= 10), None)}
        print(f'  {fam}: ' + ', '.join(f'k={k}: {r[0]} ({r[1]}/{r[2]})' for k, r in row.items()), flush=True)
    OUT['C7'] = res


def main(argv):
    t0 = time.time()
    parts = argv or ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8']
    for p in parts:
        {'C1': c1, 'C2': c2, 'C3': c3, 'C4': c4, 'C5': c5, 'C6': c6, 'C7': c7, 'C8': c8}[p]()
    tag = '' if not argv else '_' + '_'.join(argv)
    with open(os.path.join(HERE, 'logs', f'controls{tag}.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'results': OUT, 'fail': FAIL, 'seconds': round(time.time() - t0, 1)}, f, indent=1)
    print(f'time {time.time() - t0:.1f} s')
    if FAIL:
        print('CONTROLS: FAIL', FAIL)
        sys.exit(1)
    print('CONTROLS: PASS')


if __name__ == '__main__':
    main(sys.argv[1:])
