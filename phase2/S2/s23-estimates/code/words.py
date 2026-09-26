"""
Word specs for variant (b) (FLOAT construction; the closure rule itself is described in closures23.py).

A word = roles (anchor squares) + links.  Link (A, B): candidate face normals C of the Minkowski difference
D = S_A + S_B (octagon, or square for parallel squares), all faces having offset rho = (1 + om(phiA - phiB))/2.
Open forcing cell (B4 link forcing, disjunctive form; S4 Lemma 2.2): m . Delta < rho for every face normal m of D
that is NOT a candidate, Delta = z_B - z_A.  If the interiors are disjoint and Delta lies in the open cell, some
candidate face separates: n . Delta >= rho for some n in C (octagon lemma).

E1 word  : all contacts of E1 (phase1/shared/e1_exact.json floats) between squares other than the rattler 9,
           candidates = the tight faces (slack <= 1e-9).  Theorem used for the closure at fixed E1 angles:
           the word LP (containment + one candidate separation per link, min over candidate choices) has value
           U (FLOAT check below); packings in a node whose box lies in all cells satisfy the word, hence L >= U.
           [Status of that implication at fixed angles: the LP value is FLOAT here; for a proof one needs the
           exact word-LP value (it equals U iff E1 is optimal for its own contact polyhedron, which follows
           from LOCAL-E1 + convexity).  For S2 it is a (FLOAT) closure rule.]
Burns word: the 11 links L1..L11 of S4 (phase2/S4/s4-burns-scout/code/word.py) on Burns's F2 frame
           (work/probe-local-e1/burns_F2_exact.json), mapped to our Burns anchor by the D4 element found below.
           Theorem: Burns word theorem (B3/B4, BEWIESEN; S4 Prop 2.4: at common angles L >= max(f(b), h(b)) = L_B
           at b = b_B).  Word LP value checked below (FLOAT).
Images: the valid D4 images in our normal form are the 4 rotations about the container centre (they keep every
angle mod 90); roles are matched to squares of the same class at node time.
run: python words.py -> ../results/word_specs.json
"""
import os, sys, json, math, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import highspy
from engine import fold90

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634
LB_BURNS = 4.67764829496513302001086524375556655
BASE = os.path.dirname(HERE)


def om(a):
    return abs(math.cos(a)) + abs(math.sin(a))


def face_normals(phiA, phiB):
    """face normals (unit vectors) of D = S_A + S_B; 4 if parallel (mod 90), else 8."""
    same = abs(fold90(math.degrees(phiA - phiB))) < 1e-9
    angs = [phiA + k * math.pi / 2 for k in range(4)]
    if not same:
        angs += [phiB + k * math.pi / 2 for k in range(4)]
    return [(math.cos(a), math.sin(a)) for a in angs], same


def word_lp(roles, links, fixed_choice=None):
    """min L s.t. r_k <= x_k, y_k <= L - r_k and, per link, n.(z_B - z_A) >= rho for the chosen candidate.
    roles: list of dicts with 'r' (half-width) ; links: dicts with A, B (role idx), cands (list of normals), rho.
    Returns min over all candidate choices."""
    K = len(roles)
    multi = [li for li, l in enumerate(links) if len(l['cands']) > 1]
    best = math.inf; bestch = None
    for bits in itertools.product(*[range(len(links[li]['cands'])) for li in multi]):
        ch = {li: b for li, b in zip(multi, bits)}
        h = highspy.Highs(); h.silent(); h.setOptionValue('threads', 1)
        inf = highspy.kHighsInf
        nv = 2 * K + 1
        cost = np.zeros(nv); cost[-1] = 1.0
        lo = np.array([ro['r'] for ro in roles] * 2 + [0.0]); hi = np.full(nv, inf)
        h.addCols(nv, cost, lo, hi, 0, np.array([], dtype=np.int32), np.array([], dtype=np.int32), np.array([]))
        for k in range(K):
            for c in (0, 1):
                h.addRow(-inf, -roles[k]['r'], 2, np.array([c * K + k, nv - 1], dtype=np.int32), np.array([1.0, -1.0]))
        for li, l in enumerate(links):
            n = l['cands'][ch.get(li, 0)]
            a, b = l['A'], l['B']
            h.addRow(l['rho'], inf, 4, np.array([b, K + b, a, K + a], dtype=np.int32),
                     np.array([n[0], n[1], -n[0], -n[1]]))
        h.run()
        if h.getModelStatus() == highspy.HighsModelStatus.kOptimal:
            v = h.getInfo().objective_function_value
            if v < best:
                best, bestch = v, ch
    return best, bestch


def cell_margin(l, D):
    """min over non-candidate faces m of rho - m.D (open cell iff > 0)"""
    return min(l['rho'] - (m[0] * D[0] + m[1] * D[1]) for m in l['noncands'])


def e1_word(profs):
    p = profs['E1']
    a = p['anchor']
    ang = [math.radians(v) for v in p['angles_deg']]
    x, y = a['x'], a['y']
    lab = a['e1_label_of_index']
    n = 17
    roles, idx_of_role = [], []
    skip = {lab.index(9)}                      # rattler 9
    for i in range(n):
        if i in skip:
            continue
        roles.append(dict(index=i, e1_label=lab[i], cls_angle=p['angles_deg'][i], r=om(ang[i]) / 2,
                          pos=(x[i], y[i])))
        idx_of_role.append(i)
    links = []
    for ka in range(len(roles)):
        for kb in range(ka + 1, len(roles)):
            i, j = idx_of_role[ka], idx_of_role[kb]
            normals, same = face_normals(ang[i], ang[j])
            rho = 1.0 if same else 0.5 * (1 + om(ang[i] - ang[j]))
            D = (x[j] - x[i], y[j] - y[i])
            sl = [m[0] * D[0] + m[1] * D[1] - rho for m in normals]
            if max(sl) > 1e-9:
                continue                       # separated with a gap: not a contact
            cands = [normals[k] for k in range(len(normals)) if sl[k] >= -1e-9]
            non = [normals[k] for k in range(len(normals)) if sl[k] < -1e-9]
            links.append(dict(A=ka, B=kb, a_label=lab[i], b_label=lab[j], rho=rho, cands=cands, noncands=non,
                              same=bool(same)))
    for l in links:
        l['margin_at_anchor'] = cell_margin(l, (roles[l['B']]['pos'][0] - roles[l['A']]['pos'][0],
                                                roles[l['B']]['pos'][1] - roles[l['A']]['pos'][1]))
    val, ch = word_lp(roles, links)
    return dict(name='E1_contact_word', roles=roles, links=links, word_lp_min=val, L_anchor=a['L'],
                theorem_bound=U, note='contacts of E1 without rattler 9; candidates = tight faces')


def burns_word(profs):
    sys.path.insert(0, WS + '/phase2/S4/s4-burns-scout/code')
    import word as W                               # S4's word definition (read-only import)
    d = json.load(open(WS + '/work/probe-local-e1/burns_F2_exact.json'))
    from fractions import Fraction as Fr
    LF2 = float(Fr(d['L']))
    Z, A = {}, {}
    for i, q in enumerate(d['squares']):
        x, y, c, s = (float(Fr(q[k])) for k in ('x', 'y', 'cos', 'sin'))
        Z[i] = (x, y); A[i] = math.atan2(s, c)
    p = profs['Burns']
    an = p['anchor']
    L0 = an['L']
    ang = [math.radians(v) for v in p['angles_deg']]
    X, Y = an['x'], an['y']
    ctr = LF2 / 2
    # D4 elements: linear part G (2x2 orthogonal), acting about the centre
    Gs = []
    for k in range(4):
        R = np.linalg.matrix_power(np.array([[0.0, -1.0], [1.0, 0.0]]), k)
        Gs.append(('rot%d' % (90 * k), R))
        Gs.append(('rot%d_refl' % (90 * k), R @ np.array([[-1.0, 0.0], [0.0, 1.0]])))
    found = None
    for gname, G in Gs:
        det = np.linalg.det(G)
        mp_ = {}
        ok = True
        used = set()
        for q in W.SQ:
            z = G @ (np.array(Z[q]) - ctr) + L0 / 2
            # angle of the image: rotation adds k*90 (same mod 90); reflection maps a -> -a
            aq = A[q] if det > 0 else -A[q]
            best = None
            for i in range(17):
                if i in used:
                    continue
                if abs(fold90(math.degrees(ang[i] - aq))) > 1e-5:
                    continue
                dd = math.hypot(X[i] - z[0], Y[i] - z[1])
                if dd < 0.05 and (best is None or dd < best[0]):
                    best = (dd, i)
            if best is None:
                ok = False
                break
            mp_[q] = best[1]; used.add(best[1])
        if ok:
            found = (gname, G, mp_)
            break
    assert found is not None, 'no D4 map from F2 to the Burns anchor'
    gname, G, mp_ = found
    roles = []
    role_of_sq = {}
    for q in W.SQ:
        i = mp_[q]
        role_of_sq[q] = len(roles)
        roles.append(dict(index=i, f2_label=q, cls_angle=p['angles_deg'][i], r=om(ang[i]) / 2, pos=(X[i], Y[i])))
    # links in F2 frame -> our frame
    angF2 = {q: A[q] for q in W.SQ}
    links = []
    for (name, a_, b_, kind, nom) in W.LINKS:
        nomr = math.radians(nom)
        pA, pB = angF2[a_], angF2[b_]
        nA = W.nearest_normal(pA, nomr); nB = W.nearest_normal(pB, nomr)
        if kind == 'pp':
            cand_ang = [nA, nB]
        elif kind == 'nA':
            cand_ang = [nA]
        else:
            cand_ang = [nB]
        normals, same = face_normals(pA, pB)
        rho = 1.0 if same else 0.5 * (1 + om(pA - pB))
        cands, non = [], []
        cvecs = [(math.cos(t), math.sin(t)) for t in cand_ang]
        for m in normals:
            if any(abs(m[0] - c[0]) < 1e-9 and abs(m[1] - c[1]) < 1e-9 for c in cvecs):
                cands.append(m)
            else:
                non.append(m)
        # dedupe candidates (parallel pairs: nA == nB)
        cu = []
        for c in cands:
            if not any(abs(c[0] - e[0]) < 1e-12 and abs(c[1] - e[1]) < 1e-12 for e in cu):
                cu.append(c)
        tr = lambda v: tuple(float(t) for t in (G @ np.array(v)))
        links.append(dict(name=name, A=role_of_sq[a_], B=role_of_sq[b_], a_label=a_, b_label=b_, rho=rho,
                          cands=[tr(c) for c in cu], noncands=[tr(m) for m in non], same=bool(same), kind=kind))
    for l in links:
        ra, rb = roles[l['A']], roles[l['B']]
        l['margin_at_anchor'] = cell_margin(l, (rb['pos'][0] - ra['pos'][0], rb['pos'][1] - ra['pos'][1]))
    val, ch = word_lp(roles, links)
    return dict(name='Burns_word_S4', roles=roles, links=links, word_lp_min=val, L_anchor=L0,
                theorem_bound=LB_BURNS, d4_map_F2_to_ours=gname, note='S4 links L1..L11 (word.py), cells per S4 Lemma 2.2')


def main():
    profs = json.load(open(os.path.join(BASE, 'results', 'profiles23.json')))
    out = {}
    for w in (e1_word(profs), burns_word(profs)):
        print(w['name'], 'roles', len(w['roles']), 'links', len(w['links']), 'word LP min %.13f' % w['word_lp_min'],
              'bound %.13f' % w['theorem_bound'], 'min cell margin at anchor %.4f' % min(l['margin_at_anchor'] for l in w['links']),
              'multi-candidate links', sum(len(l['cands']) > 1 for l in w['links']))
        out[w['name']] = w
    json.dump(out, open(os.path.join(BASE, 'results', 'word_specs.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
