"""
S2.3 profiles (FLOAT; fixed angle profiles for the stage-0 cell tree).

Normal form (as in S2.1, profiles.json): every angle folded to (-45, 45]; the whole profile is fixed up to the
global mirror a -> -a.  Profiles E1, Burns, S007, T4, Trump11 are taken verbatim from S2.1's profiles.json
(sources there).  New here:

  cross_pert  (perturbed cross pattern, replaces the exact 16x0 + 1x45 cross, which F15 already excludes at L <= V):
      construction  = 12 frame squares (ring of the 4x4 grid) + s(5) pattern in the inner region [1, L-1]^2
                      (4 corner squares of the inner region + 1 centre square), as for L = 4 + 1/sqrt2;
      angles (deg)  = frame ring, counter-clockwise from the bottom-left corner: +2, -2, +2, -2, ... (6 x +2, 6 x -2);
                      s(5) corner squares (BL, BR, TR, TL): +1, -1, +1, -1;  s(5) centre square: 44 (= 45 - 1);
      multiset      = {+2: 6, -2: 6, +1: 2, -1: 2, 44: 1}  (5 classes; not mirror-symmetric mod 90 because of 44).
      anchor        = LP polish (S2.1 polish_L: min L with the face assignment of maximal slack) of the construction
                      started at side 4.9; this is a LOCAL optimum, i.e. an UPPER bound on the profile optimum.

Anchors (positions) are recomputed here in the engine's index order (profile order), because S2.1's profiles.json
stores only labels: E1 from phase1/shared/e1_exact.json (float fields), the others by S2.1's anchor() procedure.
run: python profiles23.py -> ../results/profiles23.json
"""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, polish_L, verify_packing, fold90

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634
E1_AXIS = [1, 2, 6, 9, 10, 11, 12, 14, 15, 16]
E1_BLOCK = [0, 3, 4, 5, 8, 13]
E1_SEVEN = [7]


def e1_anchor(prof_angles):
    d = json.load(open(WS + '/phase1/shared/e1_exact.json'))
    c = {}
    for s in d['squares']:
        f = s['float']
        c[int(s['i'])] = (f[0], f[1])
    order = E1_AXIS + E1_BLOCK + E1_SEVEN          # profile index -> E1 label
    X = [c[k][0] for k in order]
    Y = [c[k][1] for k in order]
    return dict(x=X, y=Y, L=U, e1_label_of_index=order, source='phase1/shared/e1_exact.json (float fields)')


def basins_anchor(name, prof_angles, s21):
    """reproduce S2.1's anchor: basins_all.json[k] with the recorded labels/mirror, LP-polished; then permute
    squares into profile order (class members in increasing source order)."""
    a = s21[name]['anchor']
    k = int(a['source'].split('[')[1].rstrip(']'))
    d = json.load(open(WS + '/work/probe-structure/basins_all.json'))
    sq = d[k]['sq']
    xs = [s[0] for s in sq]; ys = [s[1] for s in sq]
    if a['mirror']:
        xs, ys = ys, xs
    lab = a['labels']
    pr = Profile(lab, a['L_anchor'] + 0.01, name)
    Lp, xp = polish_L(pr, np.array(xs + ys))
    n = len(lab)
    # permutation into profile order
    prof = list(prof_angles)
    used = [False] * n
    perm = []
    for ang in prof:
        for j in range(n):
            if not used[j] and abs(fold90(lab[j] - ang)) < 1e-9:
                used[j] = True; perm.append(j); break
    assert len(perm) == n, name
    X = [float(xp[j]) for j in perm]; Y = [float(xp[n + j]) for j in perm]
    return dict(x=X, y=Y, L=float(Lp), source_index_of_profile_index=perm, source=a['source'], mirror=a['mirror'])


def cross_pert():
    V = 4 + 1 / math.sqrt(2)
    Ls = 4.9
    # frame ring of the 4x4 grid (counter-clockwise from bottom-left), positions for side Ls
    g = [0.5, 1.5, Ls - 1.5, Ls - 0.5]
    ring = [(g[0], g[0]), (g[1], g[0]), (g[2], g[0]), (g[3], g[0]), (g[3], g[1]), (g[3], g[2]), (g[3], g[3]),
            (g[2], g[3]), (g[1], g[3]), (g[0], g[3]), (g[0], g[2]), (g[0], g[1])]
    ring_ang = [2.0 if k % 2 == 0 else -2.0 for k in range(12)]
    lo, hi = 1.0, Ls - 1.0
    core = [(lo + 0.5, lo + 0.5), (hi - 0.5, lo + 0.5), (hi - 0.5, hi - 0.5), (lo + 0.5, hi - 0.5)]
    core_ang = [1.0, -1.0, 1.0, -1.0]
    centre = [(Ls / 2, Ls / 2)]
    centre_ang = [44.0]
    pos = ring + core + centre
    ang = ring_ang + core_ang + centre_ang
    # profile order: sort by class (class order of first appearance in this list), stable
    classes = []
    for a in ang:
        if a not in classes:
            classes.append(a)
    idx = sorted(range(17), key=lambda i: (classes.index(ang[i]), i))
    prof_angles = [ang[i] for i in idx]
    X = [pos[i][0] for i in idx]; Y = [pos[i][1] for i in idx]
    pr = Profile(prof_angles, Ls, 'cross_pert')
    Lp, xp = polish_L(pr, np.array(X + Y), iters=60)
    ov, cont = verify_packing(Profile(prof_angles, Lp + 1e-12, 'cross_pert'), xp)
    roles = [('ring%d' % k) for k in range(12)] + ['core_BL', 'core_BR', 'core_TR', 'core_TL', 'centre']
    return prof_angles, dict(x=[float(v) for v in xp[:17]], y=[float(v) for v in xp[17:]], L=float(Lp),
                             overlap=float(ov), container=float(cont),
                             role_of_index=[roles[i] for i in idx], construction_side_start=Ls, V=V)


def main():
    s21 = json.load(open(os.path.join(HERE, 'profiles.json')))
    out = {}
    for name in ('E1', 'Burns', 'S007', 'T4', 'Trump11', 'cross'):
        out[name] = dict(angles_deg=s21[name]['angles_deg'], source=s21[name]['source'], L_ref=s21[name]['L_ref'])
    out['E1']['anchor'] = e1_anchor(s21['E1']['angles_deg'])
    for name in ('Burns', 'S007', 'T4'):
        out[name]['anchor'] = basins_anchor(name, s21[name]['angles_deg'], s21)
    pa, anc = cross_pert()
    out['cross_pert'] = dict(angles_deg=pa, source='construction (profiles23.py docstring)', L_ref=anc['L'], anchor=anc)
    # checks: every anchor is a packing at its L (float)
    for name in ('E1', 'Burns', 'S007', 'T4', 'cross_pert'):
        a = out[name]['anchor']
        pr = Profile(out[name]['angles_deg'], a['L'] + 1e-12, name)
        ov, cont = verify_packing(pr, np.array(a['x'] + a['y']))
        a['check_overlap'] = float(ov); a['check_container'] = float(cont)
        print(name, 'L=%.12f' % a['L'], 'overlap %.2e container %.2e' % (ov, cont), 'classes',
              pr.summary()['classes'], 'refl_sym', pr.refl_sym, 'kstar', pr.kstar, flush=True)
    out['_meta'] = dict(U=U, normal_form='angles folded to (-45,45]; profile up to global mirror a->-a',
                        s21_profiles_json='phase2/S2/s2-engine/profiles.json (copied verbatim to code/profiles.json)')
    json.dump(out, open(os.path.join(HERE, '..', 'results', 'profiles23.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
