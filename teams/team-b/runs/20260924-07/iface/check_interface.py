"""Exact controls for the interface stress certificate ISC-E1V-10.

Team B worker `iface`, queue task B-20260924-011 stage 1 (run 20260924-07).

Replay from the repository root (Python 3 standard library only):

    python teams/team-b/runs/20260924-07/iface/check_interface.py

Exact rational arithmetic throughout (fractions.Fraction).  Every check is an
explicit `raise`, so nothing depends on `assert`; still, never run with -O.
Inputs are pinned by SHA-256 (copied byte-identically from origin/main
7779d0f2: research/master/joint-model-20260924/WITNESS_SIMPLE.json and
research/master/spatial-structure-20260924/inputs/e1v.json).
Writes CHECKS.json next to this file and prints one PASS line.

Mathematical content: see INTERFACE.tex.  Lemma numbers below refer to it.
"""
import json
import hashlib
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    'inputs/WITNESS_SIMPLE.json': '1436aff5aa0165546fa591204e3eb72493163b4f9a5721b28a2d8dadb5811628',
    'inputs/e1v.json': '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70',
}
WALLS = ('left', 'right', 'bottom', 'top')
L_WITNESS_CLAIM = F(2337, 500)


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


# ---------------------------------------------------------------- geometry
def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def rot(u, q):
    for _ in range(q % 4):
        u = J(u)
    return u


def h(n, u):
    """Support value max_{z in Q(u)} n.z of the centred closed unit square with
    frame u, for a unit vector n: (|n.u| + |n.Ju|)/2 (Lemma 1)."""
    return (abs(dot(n, u)) + abs(dot(n, J(u)))) / 2


def gap(n, ci, ui, cj, uj):
    """sigma_n = n.(cj-ci) - h_i(n) - h_j(n); >= 0 iff n weakly separates."""
    return dot(n, sub(cj, ci)) - h(n, ui) - h(n, uj)


def sign(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)


def load(rel):
    raw = (HERE / rel).read_bytes()
    need(hashlib.sha256(raw).hexdigest() == PINS[rel], 'pinned hash of ' + rel)
    d = json.loads(raw)
    C = [(F(s['x']), F(s['y'])) for s in d['squares']]
    U = [(F(s['cos']), F(s['sin'])) for s in d['squares']]
    for u in U:
        need(dot(u, u) == 1, 'unit frame')
    return F(d['L']), C, U, hashlib.sha256(raw).hexdigest()


def vertices(c, u):
    v = J(u)
    return [(c[0] + (s * u[0] + t * v[0]) / 2, c[1] + (s * u[1] + t * v[1]) / 2)
            for s in (-1, 1) for t in (-1, 1)]


def contained(c, u, L):
    return all(0 <= p[0] <= L and 0 <= p[1] <= L for p in vertices(c, u))


def sat_disjoint(ci, ui, cj, uj):
    """Exact separating-axis test for closed squares: True iff interiors are
    disjoint (Lemma 2 plus its converse: a weakly separating line gives
    disjoint interiors)."""
    return max(gap(rot(w, q), ci, ui, cj, uj) for w in (ui, uj) for q in range(4)) >= 0


# ------------------------------------------------------------ certificate
def load_cert(Uref):
    cert = json.loads((HERE / 'CERTIFICATE.json').read_bytes())
    pairs = []
    for p in cert['pairs']:
        i, j, o, q, lam = p['i'], p['j'], p['owner'], p['side'], F(p['lambda'])
        need(o in (i, j) and i < j, 'owner is an endpoint')
        need(lam > 0, 'stress positive')
        pairs.append({'i': i, 'j': j, 'o': o, 'p': j if o == i else i, 'q': q, 'lam': lam,
                      'n': rot(Uref[o], q)})
    walls = []
    for w in cert['walls']:
        mu = F(w['mu'])
        need(mu > 0 and w['wall'] in WALLS, 'wall multiplier')
        walls.append({'i': w['square'], 'wall': w['wall'], 'mu': mu})
    return cert, pairs, walls


def force_balance(pairs, walls, nsq):
    """Exact check of the reference equilibrium (Definition 3)."""
    Fx = [F(0)] * nsq
    Fy = [F(0)] * nsq
    for k in pairs:
        n = k['n']
        Fx[k['j']] += k['lam'] * n[0]
        Fy[k['j']] += k['lam'] * n[1]
        Fx[k['i']] -= k['lam'] * n[0]
        Fy[k['i']] -= k['lam'] * n[1]
    M = F(0)
    for w in walls:
        if w['wall'] == 'left':
            Fx[w['i']] += w['mu']
        elif w['wall'] == 'right':
            Fx[w['i']] -= w['mu']
            M += w['mu']
        elif w['wall'] == 'bottom':
            Fy[w['i']] += w['mu']
        else:
            Fy[w['i']] -= w['mu']
            M += w['mu']
    need(all(x == 0 for x in Fx) and all(y == 0 for y in Fy), 'force balance')
    need(M == 1, 'normalisation M = 1')
    return M


def wall_dir(name):
    return (F(1), F(0)) if name in ('left', 'right') else (F(0), F(1))


def phi(pairs, walls, U):
    """Phi(frames): sum lam (1/2 + h_p(n)) + sum mu h_i(wall direction)."""
    tot = F(0)
    for k in pairs:
        n = rot(U[k['o']], k['q'])
        need(h(n, U[k['o']]) == F(1, 2), 'designated normal is a side normal')
        tot += k['lam'] * (F(1, 2) + h(n, U[k['p']]))
    for w in walls:
        tot += w['mu'] * h(wall_dir(w['wall']), U[w['i']])
    return tot


def wall_slack(w, C, U, L):
    c, hh = C[w['i']], h(wall_dir(w['wall']), U[w['i']])
    return {'left': c[0] - hh, 'right': L - c[0] - hh,
            'bottom': c[1] - hh, 'top': L - c[1] - hh}[w['wall']]


def identity(pairs, walls, C, U, L, Phi):
    """Lemma 4 identity at the reference frames, checked exactly."""
    sig = [gap(k['n'], C[k['i']], U[k['i']], C[k['j']], U[k['j']]) for k in pairs]
    ws = [wall_slack(w, C, U, L) for w in walls]
    rhs = sum(k['lam'] * s for k, s in zip(pairs, sig)) + sum(w['mu'] * s for w, s in zip(walls, ws))
    need(L - Phi == rhs, 'stress identity')
    return sig, ws


def branch_forced_fixed(pairs, C, U):
    """At fixed frames: every candidate normal not equal to the designated one
    has strictly negative gap (Lemma 5 hypothesis).  Returns min margin."""
    worst = None
    for k in pairs:
        i, j = k['i'], k['j']
        seen = set()
        for o in (i, j):
            for q in range(4):
                n = rot(U[o], q)
                if n == k['n'] or n in seen:
                    continue
                seen.add(n)
                g = gap(n, C[i], U[i], C[j], U[j])
                need(g < 0, 'branch forcing at fixed frames, pair %d-%d' % (i, j))
                worst = g if worst is None or g > worst else worst
    return worst


def components(C):
    nsq = len(C)
    G = [set() for _ in range(nsq)]
    for i, j in combinations(range(nsq), 2):
        d = sub(C[i], C[j])
        if dot(d, d) < F(5, 4):
            G[i].add(j)
            G[j].add(i)
    comp, left = {}, set(range(nsq))
    idx = 0
    while left:
        s = min(left)
        stack = [s]
        left.remove(s)
        while stack:
            a = stack.pop()
            comp[a] = idx
            for b in G[a] & left:
                left.remove(b)
                stack.append(b)
        idx += 1
    return comp


# ----------------------------------------------------- box loss (Lemma 6)
def smooth_term(n_ref, u_ref):
    """For 2h_u(n) as a function of the relative angle e: returns (f0, f1) of
    f(e) = s1 cos(phi*+e) + s2 sin(phi*+e) <= 2h, or None if phi* is a
    multiple of pi/2 (then only the global bound h >= 1/2 is used)."""
    c, s = dot(n_ref, u_ref), dot(n_ref, J(u_ref))
    if c == 0 or s == 0:
        return None
    s1, s2 = sign(c), sign(s)
    return abs(c) + abs(s), -s1 * s + s2 * c


def twin_side(k, U):
    for q in range(4):
        if rot(U[k['p']], q) == k['n']:
            return q
    return None


def box_loss(pairs, walls, C0, U, eta, rho, nsq):
    """Rigorous Delta(eta, rho) of Lemma 6 for frames u_i = R(eps_i) u_i*,
    |eps_i| <= eta, centres |c_i - c0_i|_inf <= rho.  Uses sqrt2 <= 3/2."""
    g = [F(0)] * nsq
    second, rhoterm, twin = F(0), F(0), F(0)
    for k in pairs:
        o, p, lam, n = k['o'], k['p'], k['lam'], k['n']
        d0 = sub(C0[k['j']], C0[k['i']])
        a, t = dot(n, d0), dot(J(n), d0)
        st = smooth_term(n, U[p])
        if st is None:
            need(twin_side(k, U) is not None, 'same-frame pair has a twin normal')
            twin += lam * (2 * eta * eta * (abs(a) + 3 * rho) + 2 * eta * (abs(t) + 3 * rho))
        else:
            f0, f1 = st
            need(f0 == 2 * h(n, U[p]), 'smooth term value')
            g[o] += lam * f1 / 2
            g[p] -= lam * f1 / 2
            second += lam * F(3, 2) * eta * eta          # (lam/2)*(3/4)*(2 eta)^2
        g[o] -= lam * t                                   # linear part of -(n-n*).d0
        second += lam * (abs(a) * eta * eta / 2 + abs(t) * eta ** 3 / 6)
        rhoterm += lam * 3 * rho * eta
    for w in walls:
        dvec = wall_dir(w['wall'])
        st = smooth_term(dvec, U[w['i']])
        if st is not None:
            f0, f1 = st
            g[w['i']] -= w['mu'] * f1 / 2                 # e = -eps_i
            second += w['mu'] * F(3, 8) * eta * eta       # (mu/2)*(3/4)*eta^2
    linear = eta * sum(abs(x) for x in g)
    return {'linear': linear, 'second_order': second, 'rho_eta': rhoterm, 'twin': twin,
            'Delta': linear + second + rhoterm + twin, 'gradient': g}


def branch_forced_box(pairs, C0, U, eta, rho):
    """Uniform branch forcing on the box: every candidate normal other than the
    designated one and its twin has negative gap for all admissible poses.
    Returns the largest (least negative) certified upper bound."""
    worst = None
    for k in pairs:
        i, j = k['i'], k['j']
        d0 = sub(C0[j], C0[i])
        tq = twin_side(k, U)
        for o in (i, j):
            other = j if o == i else i
            for q in range(4):
                if (o, q) == (k['o'], k['q']) or (o == k['p'] and q == tq):
                    continue
                n = rot(U[o], q)
                st = smooth_term(n, U[other])
                hl = F(1, 2)
                if st is not None:
                    f0, f1 = st
                    hl = max(hl, (f0 - 2 * abs(f1) * eta - 3 * eta * eta) / 2)
                ub = dot(n, d0) + eta * (abs(d0[0]) + abs(d0[1])) + 3 * rho - F(1, 2) - hl
                need(ub < 0, 'uniform branch forcing pair %d-%d normal (%d,%d)' % (i, j, o, q))
                worst = ub if worst is None or ub > worst else worst
    return worst


# ----------------------------------------------------------- main checks
def main():
    Lw, Cw, Uw, hw = load('inputs/WITNESS_SIMPLE.json')
    Le, Ce, Ue, he = load('inputs/e1v.json')
    nsq = len(Cw)
    need(nsq == 17 and len(Ce) == 17, 'seventeen squares')
    need(Uw == Ue, 'witness and E1V share the reference frames exactly')
    need(Lw == L_WITNESS_CLAIM, 'witness container 2337/500')
    U = Ue
    cert, pairs, walls = load_cert(U)
    force_balance(pairs, walls, nsq)
    Phi = phi(pairs, walls, U)
    used = sorted({k['i'] for k in pairs} | {k['j'] for k in pairs} | {w['i'] for w in walls})
    out = {'arithmetic': 'exact Fractions; author controls only, not an independent audit',
           'inputs': {'inputs/WITNESS_SIMPLE.json': hw, 'inputs/e1v.json': he},
           'certificate': 'CERTIFICATE.json',
           'certificate_sha256': hashlib.sha256((HERE / 'CERTIFICATE.json').read_bytes()).hexdigest(),
           'squares_used': used, 'stressed_pairs': [[k['i'], k['j']] for k in pairs],
           'Phi_star': str(Phi), 'Phi_star_float': float(Phi)}

    # components: the certificate crosses short-neighbour components
    comp = components(Cw)
    need(comp == components(Ce), 'same short-neighbour components for witness and E1V')
    cross = [[k['i'], k['j']] for k in pairs if comp[k['i']] != comp[k['j']]]
    need(cross == [[1, 7], [3, 15], [4, 16], [7, 15], [12, 13]], 'cross-component stressed pairs')
    out['cross_component_stressed_pairs'] = cross
    out['components_touched'] = sorted({comp[i] for i in used})
    need(len(out['components_touched']) == 4, 'four components involved')

    # Theorem A (fixed reference frames): witness and E1V both lie in D(theta*)
    res = {}
    for name, C, L in (('witness', Cw, Lw), ('E1V', Ce, Le)):
        sig, ws = identity(pairs, walls, C, U, L, Phi)
        margin = branch_forced_fixed(pairs, C, U)
        res[name] = {'L': str(L), 'L_minus_Phi': str(L - Phi), 'L_minus_Phi_float': float(L - Phi),
                     'sigma': {'%d-%d' % (k['i'], k['j']): float(s) for k, s in zip(pairs, sig)},
                     'wall_slacks': [float(s) for s in ws],
                     'branch_forcing_worst_other_gap_float': float(margin)}
    # witness: excluded by Theorem A (it lies in D and has L < Phi)
    need(Lw < Phi, 'witness below the certified bound')
    wsig = [gap(k['n'], Cw[k['i']], U[k['i']], Cw[k['j']], U[k['j']]) for k in pairs]
    neg = [[k['i'], k['j']] for k, s in zip(pairs, wsig) if s < 0]
    need(all(comp[a] != comp[b] for a, b in neg), 'every negative stressed gap crosses components')
    intra_ok = all(s >= 0 for k, s in zip(pairs, wsig) if comp[k['i']] == comp[k['j']])
    need(intra_ok, 'witness intra-component stressed gaps nonnegative')
    need(all(wall_slack(w, Cw, U, Lw) >= 0 for w in walls), 'witness walls nonnegative')
    cross_sum = sum(k['lam'] * s for k, s in zip(pairs, wsig) if comp[k['i']] != comp[k['j']])
    need(cross_sum <= Lw - Phi, 'interface budget: cross part carries the deficit')
    res['witness']['negative_stressed_pairs'] = neg
    res['witness']['weighted_cross_component_gap_sum'] = str(cross_sum)
    res['witness']['weighted_cross_component_gap_sum_float'] = float(cross_sum)
    # E1V: legal, retained: all sigma >= 0 and V >= Phi
    esig = [gap(k['n'], Ce[k['i']], U[k['i']], Ce[k['j']], U[k['j']]) for k in pairs]
    need(all(s >= 0 for s in esig) and all(wall_slack(w, Ce, U, Le) >= 0 for w in walls), 'E1V slacks')
    need(Le >= Phi, 'E1V retained')
    for a, b in combinations(range(nsq), 2):
        need(sat_disjoint(Ce[a], U[a], Ce[b], U[b]), 'E1V pair %d-%d disjoint' % (a, b))
    need(all(contained(c, u, Le) for c, u in zip(Ce, U)), 'E1V contained')
    ov = [[a, b] for a, b in combinations(range(nsq), 2) if not sat_disjoint(Cw[a], U[a], Cw[b], U[b])]
    need(len(ov) == 10 and all(comp[a] != comp[b] for a, b in ov), 'witness has ten cross overlaps')
    res['witness']['full_sat_overlaps'] = ov
    out['theorem_A_fixed_frames'] = res

    # Theorem B (frame box eta, centre box rho around the witness centres)
    boxes = []
    for eta, rho, ref in ((F(1, 2000), F(1, 100), 'witness'), (F(1, 1000), F(1, 200), 'witness'),
                          (F(1, 2000), F(1, 100), 'E1V')):
        C0 = Cw if ref == 'witness' else Ce
        bl = box_loss(pairs, walls, C0, U, eta, rho, nsq)
        bf = branch_forced_box(pairs, C0, U, eta, rho)
        bound = Phi - bl['Delta']
        row = {'reference_centres': ref, 'eta_rad': str(eta), 'rho_sup': str(rho),
               'Delta': str(bl['Delta']), 'Delta_float': float(bl['Delta']),
               'parts_float': {x: float(bl[x]) for x in ('linear', 'second_order', 'rho_eta', 'twin')},
               'bound': str(bound), 'bound_float': float(bound),
               'branch_forcing_worst_upper_bound_float': float(bf)}
        if ref == 'witness':
            need(bound > L_WITNESS_CLAIM, 'box bound exceeds 2337/500')
            row['excludes_L_at_most_2337_over_500'] = True
        else:
            need(Le >= bound, 'E1V consistent with its own box bound')
            row['E1V_in_box_and_V_ge_bound'] = True
        boxes.append(row)
    out['theorem_B_boxes'] = boxes

    # Collectivity control (Proposition 5.4): at the reference frames, for each
    # of the 45 pairs among the ten squares there is a point of the witness box
    # (rho = 1/200) at L = 2337/500 with all wall conditions of the ten squares
    # and that pair's interiors disjoint.  Hence no single-pair condition can
    # exclude the box; the exclusion is collective.
    step = F(1, 500)
    repaired = {}
    for k in pairs:
        if comp[k['i']] == comp[k['j']]:
            continue
        mover = k['j'] if k['j'] in (7, 13) else k['i']
        need(mover in (3, 4, 7, 13) and not any(w['i'] == mover for w in walls), 'mover is interior, no wall stress')
        sgn = 1 if mover == k['j'] else -1
        C2 = list(Cw)
        C2[mover] = (Cw[mover][0] + sgn * step * k['n'][0], Cw[mover][1] + sgn * step * k['n'][1])
        need(abs(C2[mover][0] - Cw[mover][0]) <= F(1, 200) and abs(C2[mover][1] - Cw[mover][1]) <= F(1, 200), 'in box')
        need(sat_disjoint(C2[k['i']], U[k['i']], C2[k['j']], U[k['j']]), 'repaired pair disjoint')
        need(all(contained(C2[i], U[i], Lw) for i in used), 'ten squares contained after repair')
        repaired['%d-%d' % (k['i'], k['j'])] = mover
    need(len(repaired) == 5, 'five repaired cross pairs')
    for a, b in combinations(used, 2):
        key = '%d-%d' % (a, b)
        need(key in repaired or sat_disjoint(Cw[a], U[a], Cw[b], U[b]), 'pair %s satisfiable in the box' % key)
    out['collectivity_control'] = {'step': str(step), 'repaired_cross_pairs_mover': repaired,
                                   'every_one_of_45_pairs_individually_satisfiable_in_box': True}
    out['gradient_float_witness_box'] = [float(x) for x in box_loss(pairs, walls, Cw, U, F(1, 2000), F(1, 100), nsq)['gradient']]

    # Contact / degenerate legal control with exact equality (Section 5 of INTERFACE.tex)
    ua, ub = (F(1), F(0)), (F(3, 5), F(4, 5))
    ca, cb, Lc = (F(1, 2), F(1, 2)), (F(17, 10), F(7, 10)), F(12, 5)
    need(sat_disjoint(ca, ua, cb, ub) and contained(ca, ua, Lc) and contained(cb, ub, Lc), 'contact control legal')
    Uc, Cc = [ua, ub], [ca, cb]
    cpairs = [{'i': 0, 'j': 1, 'o': 0, 'p': 1, 'q': 0, 'lam': F(1), 'n': (F(1), F(0))}]
    cwalls = [{'i': 0, 'wall': 'left', 'mu': F(1)}, {'i': 1, 'wall': 'right', 'mu': F(1)}]
    force_balance(cpairs, cwalls, 2)
    Phic = phi(cpairs, cwalls, Uc)
    sigc, wsc = identity(cpairs, cwalls, Cc, Uc, Lc, Phic)
    need(Phic == Lc and all(s == 0 for s in sigc) and all(s == 0 for s in wsc), 'equality case with contacts')
    branch_forced_fixed(cpairs, Cc, Uc)
    touching = [p for p in vertices(cb, ub) if p[0] == 1 and 0 <= p[1] <= 1]
    need(len(touching) == 1, 'corner-to-side contact')
    need(min(p[1] for p in vertices(cb, ub)) == 0, 'bottom wall contact of the tilted square')
    out['contact_control'] = {'L': str(Lc), 'Phi': str(Phic), 'sigma': [str(s) for s in sigc],
                              'touching_vertex': [str(x) for x in touching[0]], 'equality': True}

    # Accepted-scope comparison controls: witness passes all 136 distance-angle
    # inequalities (ORIENTATION-PATH/JOINT-CEILING form), common frames per component
    for a, b in combinations(range(nsq), 2):
        d = sub(Cw[a], Cw[b])
        wv = abs(dot(U[a], U[b])) + abs(dot(J(U[a]), U[b]))
        need(dot(d, d) >= ((1 + wv) / 2) ** 2, 'distance-angle %d-%d' % (a, b))
    out['witness_passes_136_distance_angle'] = True
    out['witness_all_squares_contained'] = all(contained(c, u, Lw) for c, u in zip(Cw, U))
    need(out['witness_all_squares_contained'], 'witness containment')

    # Exact counterexample to strengthening S1 (drop the frame hypothesis for
    # square 7): an actual interior-disjoint ten-square configuration in the
    # witness centre box with L' < 2337/500 (Section 6 of INTERFACE.tex).
    cx = json.loads((HERE / 'COUNTEREXAMPLE_S1.json').read_bytes())
    Lx = F(cx['L'])
    idx = [s['index'] for s in cx['squares']]
    need(idx == used, 'counterexample uses exactly the ten certificate squares')
    Cx = {s['index']: (F(s['x']), F(s['y'])) for s in cx['squares']}
    Ux = {s['index']: (F(s['cos']), F(s['sin'])) for s in cx['squares']}
    t = F(1, 250)
    r7 = ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))
    u7 = U[7]
    need(Ux[7] == (r7[0] * u7[0] - r7[1] * u7[1], r7[1] * u7[0] + r7[0] * u7[1]), 'square 7 rotated by 2 atan(1/250)')
    need(all(Ux[i] == U[i] for i in used if i != 7), 'other nine frames equal the reference frames')
    # 2 atan(1/250) lies in [2(t - t^3/3), 2t] = [0.00799998.., 0.008]
    eps_lo, eps_hi = 2 * (t - t ** 3 / 3), 2 * t
    need(eps_lo > F(1, 1000), 'rotation exceeds the Theorem-B frame box eta=1/1000')
    need(Lx <= L_WITNESS_CLAIM and Lx < Phi, 'counterexample container')
    for a, b in combinations(used, 2):
        need(sat_disjoint(Cx[a], Ux[a], Cx[b], Ux[b]), 'counterexample pair %d-%d disjoint' % (a, b))
    need(all(contained(Cx[i], Ux[i], Lx) for i in used), 'counterexample contained')
    need(all(abs(Cx[i][0] - Cw[i][0]) <= F(1, 100) and abs(Cx[i][1] - Cw[i][1]) <= F(1, 100) for i in used),
         'counterexample centres within 1/100 of the witness centres')
    xsig = {}
    for k in pairs:
        n = rot(Ux[k['o']], k['q'])
        xsig['%d-%d' % (k['i'], k['j'])] = gap(n, Cx[k['i']], Ux[k['i']], Cx[k['j']], Ux[k['j']])
    need(all(s >= 0 for s in xsig.values()), 'designated stressed gaps nonnegative in the counterexample')
    # consistency with Theorem B on the larger box eta=1/125 (contains the counterexample)
    try:
        bf = branch_forced_box(pairs, Cw, U, F(1, 125), F(1, 100))
    except RuntimeError:
        bf = None
    cons = None
    if bf is not None:
        bnd = Phi - box_loss(pairs, walls, Cw, U, F(1, 125), F(1, 100), nsq)['Delta']
        need(Lx >= bnd, 'counterexample consistent with Theorem B at eta=1/125')
        cons = float(bnd)
    out['counterexample_S1'] = {'L': cx['L'], 'L_float': float(Lx), 'rotated_square': 7,
                                'rotation_rad_bounds': [str(eps_lo), str(eps_hi)],
                                'all_45_pairs_disjoint': True, 'contained': True,
                                'centres_within_1_over_100_of_witness': True,
                                'designated_gaps_float': {k: float(v) for k, v in xsig.items()},
                                'theoremB_bound_eta_1_125_rho_1_100': cons}

    (HERE / 'CHECKS.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('PASS: ISC-E1V-10 certificate exact (force balance, Phi*=%.14f); witness excluded on D(theta*) and on '
          'frame/centre boxes; E1V retained; exact contact equality control; 5 cross-component stressed pairs'
          % float(Phi))


if __name__ == '__main__':
    main()
