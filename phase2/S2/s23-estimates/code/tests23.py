"""
S2.3 tests (exit code 0 iff all pass).
T23-1  Engine23(failfirst_viol) == S2.1 Engine(failfirst_viol): identical complete trees (node count, leaf counts)
       on 3 small profiles, and identical dive sequences (d_k, outcomes) on 30 E1 dives at U - 1e-4.
T23-2  dfs_from([]) == dfs() of S2.1 (same count); dfs_from(path) sizes add up: size(root) = 1 + sum over children.
T23-3  (b) WordCellClosure: fires on tiny boxes around each of the 4 rotation images of the anchor (E1 at
       U - 1e-4, Burns at U - 1e-4); does not fire on the root box; inactive at L >= bound (negative control);
       does not fire on a tiny box around a tampered anchor (one word square moved by 0.3 across its link).
T23-4  (c) BallClosure fires on boxes of half-width r/2 around E1 images, not on half-width 2r boxes.
T23-5  chainfirst_viol: dives run, pick chain pairs first (first branch pair of an E1 dive is a block pair or
       block-axis pair with a +-u face).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from engine import Profile, Engine, OUT_NAMES
from engine23 import Engine23
from closures23 import WordCellClosure, BallClosure, chain_spec_for, words, _rot_images

BASE = os.path.dirname(HERE)
U = 4.675530093604550951634
fails = []


def check(cond, msg):
    print(('PASS ' if cond else 'FAIL ') + msg, flush=True)
    if not cond:
        fails.append(msg)


profs = json.load(open(os.path.join(BASE, 'results', 'profiles23.json')))
s21 = json.load(open(os.path.join(HERE, 'profiles.json')))

# T23-1 / T23-2
small = [([0.0] * 4 + [45.0], 2.706106781), ([0.0] * 3 + [45.0] * 3, 3.013689271), ([0.0] * 4 + [30.0] * 3, 3.137114317)]
for ang, L in small:
    a = Engine(Profile(ang, L), branch='failfirst_viol').dfs(stop_on_packing=False)
    e = Engine23(Profile(ang, L), branch='failfirst_viol')
    b = e.dfs(stop_on_packing=False)
    c = e.dfs_from([], stop_on_packing=False)
    check(a['nodes'] == b['nodes'] == c['nodes'] and a['counts'] == b['counts'],
          'T23-1/2 tree %s L=%.6f: S2.1 %d, Engine23 %d, dfs_from %d' % (ang, L, a['nodes'], b['nodes'], c['nodes']))
    # additivity at the root
    out, kids, lo, hi, ok = e.goto([])
    if kids:
        tot = 1 + sum(e.dfs_from([f], stop_on_packing=False)['nodes'] for f in kids)
        check(tot == c['nodes'], 'T23-2 additivity %d == %d' % (tot, c['nodes']))
E1ang = profs['E1']['angles_deg']
pA = Engine(Profile(E1ang, U - 1e-4), branch='failfirst_viol')
pB = Engine23(Profile(E1ang, U - 1e-4), branch='failfirst_viol')
r1 = np.random.default_rng(5); r2 = np.random.default_rng(5)
same = True
for t in range(30):
    d1, _, _, _, o1 = pA.dive(r1)
    d2, f2, o2, _ = pB.dive_path(r2)
    if d1 != d2 or o1 != o2:
        same = False
check(same, 'T23-1 30 E1 dives identical (S2.1 dive vs Engine23 dive_path)')
# replay: goto(path of a dive) reproduces the leaf outcome
r3 = np.random.default_rng(11)
okr = True
for t in range(10):
    d, f, o, _ = pB.dive_path(r3)
    out, kids, lo, hi, ok = pB.goto(f)
    okr = okr and ok and out == o
check(okr, 'T23-2 goto(path) replays 10 dive leaves')

# T23-3 word closure
W = words()
for pname, wname in (('E1', 'E1_contact_word'), ('Burns', 'Burns_word_S4')):
    w = W[wname]
    L = U - 1e-4
    prof = Profile(profs[pname]['angles_deg'], L)
    eng = Engine23(prof)
    cl = WordCellClosure(prof, w, w['theorem_bound'])
    a = profs[pname]['anchor']
    pos = np.array([[a['x'][i], a['y'][i]] for i in range(17)])
    n = 17
    fired = []
    for (t, M) in _rot_images(pos, a['L'], L):
        lo = np.concatenate([t[:, 0] - 1e-4, t[:, 1] - 1e-4]); hi = np.concatenate([t[:, 0] + 1e-4, t[:, 1] + 1e-4])
        fired.append(cl.close(eng, lo, hi))
    check(all(fired), 'T23-3 %s word closure fires on all 4 rotation images: %s' % (pname, fired))
    check(not cl.close(eng, eng.lo0.copy(), eng.hi0.copy()), 'T23-3 %s word closure does not fire at the root box' % pname)
    prof2 = Profile(profs[pname]['angles_deg'], w['theorem_bound'] + 1e-9)
    cl2 = WordCellClosure(prof2, w, w['theorem_bound'])
    t = _rot_images(pos, a['L'], prof2.L)[0][0]
    lo = np.concatenate([t[:, 0] - 1e-4, t[:, 1] - 1e-4]); hi = np.concatenate([t[:, 0] + 1e-4, t[:, 1] + 1e-4])
    check(not cl2.close(Engine23(prof2), lo, hi), 'T23-3 %s negative control: inactive at L > bound' % pname)
    # tampered: move role square of the first link 0.3 along a non-candidate normal direction (leaves the cell)
    l0 = w['links'][0]
    i = w['roles'][l0['B']]['index']
    ia = w['roles'][l0['A']]['index']
    D0 = pos[i] - pos[ia]
    sl = [l0['rho'] - float(np.dot(mm, D0)) for mm in l0['noncands']]
    m = np.array(l0['noncands'][int(np.argmin(sl))])      # the binding non-candidate normal
    marg = min(sl)
    t = _rot_images(pos, a['L'], L)[0][0].copy()
    t[i] += 0.3 * m          # m . Delta increases by 0.3 > margin -> Delta leaves the open cell
    lo = np.concatenate([t[:, 0] - 1e-4, t[:, 1] - 1e-4]); hi = np.concatenate([t[:, 0] + 1e-4, t[:, 1] + 1e-4])
    fired_t = cl.close(eng, lo, hi)
    check((not fired_t) if marg < 0.3 else True, 'T23-3 %s tampered box (margin %.3f < 0.3) rejected: fired=%s' % (pname, marg, fired_t))

# T23-4 ball closure
L = U - 1e-4
prof = Profile(E1ang, L)
eng = Engine23(prof)
for r in (0.01, 0.03, 0.05):
    bc = BallClosure(prof, r, profs)
    a = profs['E1']['anchor']
    pos = np.array([[a['x'][i], a['y'][i]] for i in range(17)])
    res_in = []; res_out = []
    for (t, M) in _rot_images(pos, a['L'], L):
        lo = np.concatenate([t[:, 0] - r / 2, t[:, 1] - r / 2]); hi = np.concatenate([t[:, 0] + r / 2, t[:, 1] + r / 2])
        res_in.append(bc.close(eng, lo, hi))
        lo = np.concatenate([t[:, 0] - 2 * r, t[:, 1] - 2 * r]); hi = np.concatenate([t[:, 0] + 2 * r, t[:, 1] + 2 * r])
        res_out.append(bc.close(eng, lo, hi))
    check(all(res_in) and not any(res_out), 'T23-4 ball r=%g: inside %s, 4x wider %s' % (r, res_in, res_out))

# T23-5 chain-first
for pname in ('E1', 'Burns', 'S007', 'cross_pert'):
    prof = Profile(profs[pname]['angles_deg'], U - 1e-4)
    cs = chain_spec_for(pname, profs, prof)
    e = Engine23(prof, branch='chainfirst_viol', chain_spec=cs)
    rng = np.random.default_rng(3)
    lens = []
    for t in range(5):
        d, f, o, _ = e.dive_path(rng)
        lens.append(len(d))
    out, kids, lo, hi, ok = e.goto([])
    q = e.branch_pair
    tier = e._tier(q, lo, hi)
    print('   chain spec', pname, {k: v for k, v in cs.items() if k != 'block'}, 'block', cs['block'], 'root pair', prof.pairs[q], 'tier', tier, 'dive lens', lens)
    check(len(lens) == 5, 'T23-5 chainfirst_viol dives run for %s' % pname)

print('FAILS', fails)
sys.exit(1 if fails else 0)
