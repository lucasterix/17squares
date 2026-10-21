"""sc1-audit Task 5: negative controls for SC1 (exact rationals).

SC1 (as audited): in the fifteen-near-axis class (>= 15 squares of unsigned tilt <= 1/64, packing in [0,L]^2, L <= V),
the two remaining squares satisfy F = f1 + f2 <= D.  It must not exclude:
  * E1 (actual packing at U < V; archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals);
  * Team B's exact rational packing at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json);
  * the relaxation witnesses PAIR-WITNESS, N1, the s' witness and NCORE_r1 (run-01 core-row-geometry/cands/*.json).
For actual packings we count squares with unsigned tilt <= 1/64: tilt t in [0,pi/4] has sin t = min(|c|,|s|)/sqrt(c^2+s^2)
(quarter turns permute |c|,|s|), and sin(1/64) < 1/64, so min(|c|,|s|) > (1/64) * sqrt(c^2+s^2) certifies tilt > 1/64 (we
use the squared form to stay rational).  For witnesses we compute F exactly and compare with D.
Replay: /opt/homebrew/bin/python3 controls_e1_witnesses.py   (run from this directory; uses git show read-only)
"""
import json, os, subprocess
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4 * s; gam = V - 4; D = s + d
res = {}


def tilt_gt_164(c, sn):
    """True iff unsigned tilt > 1/64 certified; False iff tilt <= 1/64 certified (tilt 0 or sin t <= sin(1/64) bound)."""
    c, sn = abs(Fr(c)), abs(Fr(sn)); m = min(c, sn); nrm2 = c * c + sn * sn
    if m == 0:
        return False
    # sin t = m/sqrt(nrm2).  sin(1/64) in (1/64 - 1/(6*64^3), 1/64).
    lo = Fr(1, 64) - Fr(1, 6 * 64 ** 3)
    if m * m > Fr(1, 64 ** 2) * nrm2:
        return True
    if m * m <= lo * lo * nrm2:
        return False
    raise ValueError('undecided tilt')


def w_of(c, sn):
    c, sn = Fr(c), Fr(sn)
    assert c * c + sn * sn == 1, 'frame must be an exact unit vector'
    return abs(c) + abs(sn)


def f_of(w, g=gam):
    return w - g * (w * w - 1)


def packing_count(name, squares):
    tilted = [i for i, q in enumerate(squares) if tilt_gt_164(q['cos'], q['sin'])]
    near = len(squares) - len(tilted)
    res[name] = {'squares': len(squares), 'near_axis_(tilt<=1/64)': near, 'tilted_(>1/64)': len(tilted),
                 'in_fifteen_core_class': near >= 15}
    print('%s: %d squares, %d with tilt <= 1/64, %d with tilt > 1/64 -> %s' %
          (name, len(squares), near, len(tilted), 'IN class (SC1 applies!)' if near >= 15 else 'OUTSIDE the fifteen-core class; SC1 cannot exclude it'))


# ---- E1 at U (decimals as exact rationals)
e1 = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
LU = Fr(e1['L'])
res['E1_L_below_V'] = LU < V
print('E1: L =', float(LU), '< V:', LU < V)
packing_count('E1_at_U', [{'cos': Fr(q['cos']), 'sin': Fr(q['sin'])} for q in e1['squares']])
# ---- Team B exact rational packing at V
raw = subprocess.run([GIT, '-C', ROOT, 'show', '49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json'],
                     capture_output=True, text=True, check=True).stdout
tb = json.loads(raw)
print('Team B packing: L =', tb['L'], '== V:', Fr(tb['L']) == V)
packing_count('TeamB_E1_rational_at_V', [{'cos': Fr(q['cos']), 'sin': Fr(q['sin'])} for q in tb['squares']])

# ---- relaxation witnesses (pairs of remaining squares)
CAND = os.path.join(ROOT, 'teams/team-a/runs/20260922-01/core-row-geometry/cands')
for fn, label in (('PAIRW_p.json', 'PAIR-WITNESS'), ('N1_nop.json', 'N1'), ('ALT_nop.json', "s'-witness"),
                  ('NCORE_r1.json', 'NCORE_r1')):
    o = json.load(open(os.path.join(CAND, fn)))
    ss = Fr(o['scale_s']); dd = V - 4 * ss; DD = ss + dd
    ws = [w_of(*map(Fr, o[q]['u'])) for q in ('Q1', 'Q2')]
    F = sum(f_of(w) for w in ws)
    res[label] = {'scale_s': str(ss), 'F': str(F), 'F_float': float(F), 'D_official': str(D), 'D_at_scale': str(DD),
                  'F<=D_official': F <= D, 'F<=D_at_its_scale': F <= DD}
    print('%s (s=%s): F = %.9f ; D = %.9f ; D(s) = %.9f -> F <= D: %s, F <= D(s): %s' %
          (label, ss, float(F), float(D), float(DD), F <= D, F <= DD))

# ---- eps near-miss (adversarial): a 45-degree diamond centred at (V/2, V/2) -- the configuration the run-01 float search
# found near-feasible (violations ~eps) in the R_core relaxation with F > D.  SC1's eq:box needs its fat interval
# A = (V/2 - f/2, V/2 + f/2) inside [ks,(k+1)s+d] for one k.  Report the exact violation for k = 1, 2.
fr = (Fr(4059, 5741), Fr(4060, 5741))
w = w_of(*fr); fdia = f_of(w)
lo, hi = V / 2 - fdia / 2, V / 2 + fdia / 2
viol = {k: max(k * s - lo, hi - ((k + 1) * s + d), 0) for k in range(4)}
res['eps_near_miss_centred_diamond'] = {'frame': ['4059/5741', '4060/5741'], 'f': str(fdia), 'f_minus_d': str(fdia - d),
                                        'eq_box_violation_by_k': {str(k): str(v) for k, v in viol.items()},
                                        'excluded_by_eq_box_for_every_k': all(v > 0 for v in viol.values())}
print('centred diamond: f - d = %.3e ; eq:box violation for k=0..3: %s -> excluded by eq:box for every k: %s' %
      (float(fdia - d), [float(v) for v in viol.values()], all(v > 0 for v in viol.values())))

ok = (not res['E1_at_U']['in_fifteen_core_class'] and not res['TeamB_E1_rational_at_V']['in_fifteen_core_class']
      and all(res[l]['F<=D_official'] for l in ('PAIR-WITNESS', 'N1', 'NCORE_r1')) and res["s'-witness"]['F<=D_at_its_scale']
      and res['E1_L_below_V'])
res['controls_pass'] = ok
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
json.dump(res, open(os.path.join(HERE, 'out', 'controls_e1_witnesses.json'), 'w'), indent=1, default=str)
print('NEGATIVE CONTROLS:', 'PASS (SC1 excludes none of them)' if ok else 'FAIL')
