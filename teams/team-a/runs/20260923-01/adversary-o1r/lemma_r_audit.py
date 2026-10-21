"""Independent exact audit kernel for TEAM-A-R02-O1R (Lemma R), adversary-o1r.

Author: adversary-o1r (non-author of Lemma R, Theorem O1 and CHORD_CORE_THEOREM).
No producer code is imported or copied.  Every decision below is an exact
fractions.Fraction comparison.  Floats appear only in printed summaries and in the
random GENERATION of stress-test samples (never in a decision).

Own transcendental kernel (different from the producer's Machin/partial-sum kernel):
  pi/4 = arctan(1/2) + arctan(1/3)   (Euler; tan of the sum = (5/6)/(1-1/6) = 1 and
         both arctans lie in (0, pi/4), so the sum lies in (0, pi/2), hence = pi/4);
  arctan x (0<x<=1), sin x, cos x (0<=x<=1): alternating series with terms decreasing
  in absolute value, so consecutive partial sums bracket the value.
  w(t) = cos t + sin t is increasing on [0, pi/4] (w' = cos t - sin t >= 0), so an
  enclosure [t_lo, t_hi] of the angle gives w(t) in [w_lo(t_lo), w_hi(t_hi)].

Inputs (read-only, via `git show`, sha256 printed):
  c91f22d4:research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex
  8a8f82d:teams/team-a/runs/20260923-01/adversary-rp4o1/claim.json
  49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
  archive/legacy_workspace/candidate_data.json (working tree)
  relaxation witnesses (working tree): see e1_and_witness_control().

Replay (from the worktree root):
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 \
      teams/team-a/runs/20260923-01/adversary-o1r/lemma_r_audit.py
Writes lemma_r_audit.json next to this file.  Expected last line:
  LEMMA R AUDIT: ALL CHECKS PASS
"""
from fractions import Fraction as Fr
import hashlib, json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
V = Fr(11689, 2500)

CHECKS = []          # (name, bool)


def need(name, cond):
    CHECKS.append((name, bool(cond)))
    return bool(cond)


def git_show(spec):
    out = subprocess.run([GIT, '-C', ROOT, 'show', spec], capture_output=True, check=True).stdout
    return out


# ---------------------------------------------------------------- transcendental kernel
def atan_bracket(x, n):
    """x rational in (0,1]; returns (lo, hi) with lo <= arctan x <= hi (alternating series)."""
    s = Fr(0); p = x; parts = []
    for k in range(n + 2):
        s += (-1) ** k * p / (2 * k + 1)
        parts.append(s)
        p *= x * x
    a, b = parts[-2], parts[-1]
    return (min(a, b), max(a, b))


def pi_bracket():
    a = atan_bracket(Fr(1, 2), 90)
    b = atan_bracket(Fr(1, 3), 60)
    return (4 * (a[0] + b[0]), 4 * (a[1] + b[1]))


PI_LO, PI_HI = pi_bracket()


def sin_bracket(x, n=30):
    assert 0 <= x <= 1
    s = Fr(0); term = x; parts = []
    for k in range(n):
        s += term
        parts.append(s)
        term = -term * x * x / ((2 * k + 2) * (2 * k + 3))
    return (min(parts[-2], parts[-1]), max(parts[-2], parts[-1]))


def cos_bracket(x, n=30):
    assert 0 <= x <= 1
    s = Fr(0); term = Fr(1); parts = []
    for k in range(n):
        s += term
        parts.append(s)
        term = -term * x * x / ((2 * k + 1) * (2 * k + 2))
    return (min(parts[-2], parts[-1]), max(parts[-2], parts[-1]))


def angle_bracket(val, unit):
    v = Fr(val)
    if unit == 'rad':
        return (v, v)
    return (v * PI_LO / 180, v * PI_HI / 180)


def w_bracket(val, unit):
    """Enclosure of w(t) = cos t + sin t, t in [0, pi/4] given as degrees or radians."""
    tlo, thi = angle_bracket(val, unit)
    assert 0 <= tlo <= thi <= Fr(785, 1000)          # < pi/4
    wlo = cos_bracket(tlo)[0] + sin_bracket(tlo)[0]
    whi = cos_bracket(thi)[1] + sin_bracket(thi)[1]
    return (wlo, whi)


def ell(H, w):
    return w - H * (w * w - 1)


def e_fn(H, w):
    return 1 - w + H * (w * w - 1) / 2


# ---------------------------------------------------------------- parse the C tables
def dec(s):
    s = s.strip()
    if s.startswith('.'):
        s = '0' + s
    return Fr(s)


def parse_C(tex):
    rows = {}
    for m in re.finditer(r'^\s*(C\d+)&([^&]+)&([^&]+)&([^&]+)&([0-9.]+)\s*(?:\\\\)?\s*$', tex, re.M):
        name, d, b, H, wid = m.groups()
        if 'rad' in d:
            delta = (Fr(d.replace(r'\text{ rad}', '').strip()), 'rad')
        else:
            delta = (dec(d), 'deg')
        rows[name] = {'delta': delta, 'beta': (dec(b), 'deg'), 'H': dec(H), 'width': dec(wid)}
    for m in re.finditer(r'^\s*(C\d+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+) & ([0-9.]+)\\\\', tex, re.M):
        name = m.group(1)
        a, b, S, E, Z = (dec(g) for g in m.groups()[1:])
        rows[name].update({'a': a, 'b': b, 'S': S, 'E': E, 'Z': Z})
    return rows


# ---------------------------------------------------------------- the algebraic objects
def windows(b, S, Z, E):
    L1 = V - 1 + E - 3 * S
    L2 = V - 1 - Fr(5, 2) * b - Z - S
    U1 = S
    U2 = 1 + Fr(5, 2) * b + Z - 3 * S
    U3 = (V - 3 * S) / 2
    return L1, L2, U1, U2, U3


def thm_main_hyps(wd, wb, H, a, b, S, Z, E):
    """thm:main hypotheses with EXACT values wd = w(delta), wb = w(beta) (used by the
    stress test, where wd, wb are free rationals in [1, sqrt2])."""
    R = V - 4 * H
    return (1 <= wd < wb and wb * wb <= 2 and H > 0 and a > 0 and b > 0 and S > 0 and Z > 0 and E >= 0
            and H <= 1 and 5 * H > V and a >= b and a * wd <= 1 and b * wb <= 1
            and S <= ell(H, wd) and E >= max(Fr(0), e_fn(H, wd))
            and 2 * Z <= ell(R, wb)
            and 2 + a + 2 * b > V and Fr(1, 2) < S <= 1 and S >= b
            and 4 * S > V - 1 + E and 2 + Fr(5, 2) * b + Z > V + E)


def lemma_R_conclusions(wd, wb, H, a, b, S, Z, E):
    """Returns dict of the Lemma R conclusions evaluated exactly."""
    Ep = max(Fr(0), e_fn(H, wd))
    L1p, L2, U1, U2, U3 = windows(b, S, Z, Ep)
    return {
        '(i) hyps hold with E\'': thm_main_hyps(wd, wb, H, a, b, S, Z, Ep),
        "(i) E'<=E": Ep <= E,
        '(ii) w(delta)<109/100': wd < Fr(109, 100),
        "(ii) E'<81/20000": Ep < Fr(81, 20000),
        '(iii) b>(V-3)/2': b > (V - 3) / 2,
        "(iii) L1'<U3": L1p < U3, '(iii) L2<U3': L2 < U3,
        "(iii) max(L1',L2)<min(U1,U2,U3)": max(L1p, L2) < min(U1, U2, U3),
    }


# ---------------------------------------------------------------- item 2/3/4 constants
def lemma_R_constants():
    out = {}
    g = lambda w: Fr(9, 10) * V * (w * w - 1) - 5 * w + V
    out['g(1) = V-5 < 0'] = g(Fr(1)) < 0
    out["g'(w) = (9V/5)w - 5 >= 9V/5 - 5 > 0 for w >= 1"] = Fr(9, 5) * V - 5 > 0
    out['g(109/100) > 0'] = g(Fr(109, 100)) > 0
    # tight root w* of g in [1, oo): bracket it
    lo, hi = Fr(1), Fr(109, 100)
    for _ in range(60):
        mid = (lo + hi) / 2
        if g(mid) < 0:
            lo = mid
        else:
            hi = mid
    out['root w* of g bracketed (g(lo)<0<=g(hi))'] = g(lo) < 0 <= g(hi)
    out['(5-V)/5 == 811/12500'] = (5 - V) / 5 == Fr(811, 12500)
    out['81/20000 <= 811/12500'] = Fr(81, 20000) <= Fr(811, 12500)
    out['(9/100)^2/2 == 81/20000'] = Fr(9, 100) ** 2 / 2 == Fr(81, 20000)
    out['(V-3)/2 == 4189/5000'] = (V - 3) / 2 == Fr(4189, 5000)
    out['(3V-11)/2 == 7567/5000 > 1'] = (3 * V - 11) / 2 == Fr(7567, 5000) and Fr(7567, 5000) > 1
    out['V/5 > 1/2 (so H > 1/2)'] = V / 5 > Fr(1, 2)
    out['1/2 < V-4 and V/5 < 1 (so 1/2 < R < 1)'] = Fr(1, 2) < V - 4 and V / 5 < 1
    out['4 - V < 0'] = 4 - V < 0
    # beta=pi/4 vacuity: b <= 1/sqrt2 contradicts b > 4189/5000 because 2*(4189/5000)^2 > 1
    out['beta=pi/4 vacuous: 2*(4189/5000)^2 > 1'] = 2 * Fr(4189, 5000) ** 2 > 1
    # general beta bound: w(beta) <= 1/b < 5000/4189
    out['w(beta) < 5000/4189 = 2/(V-3)'] = Fr(5000, 4189) == 2 / (V - 3)
    # degree translation (for the report): w(5.2 deg) upper < ... ; locate the delta cap
    wlo, whi = w_bracket(Fr(52, 10), 'deg')
    out['w(5.2 deg) > root bracket hi (so delta < 5.2 deg)'] = wlo > hi
    wlo2, whi2 = w_bracket(Fr(51, 10), 'deg')
    out['w(5.1 deg) < root bracket lo (bound not stronger than 5.1 deg)'] = whi2 < lo
    b_lo, b_hi = w_bracket(Fr(126, 10), 'deg')
    out['w(12.6 deg) > 5000/4189 (so beta < 12.6 deg)'] = b_lo > Fr(5000, 4189)
    b_lo2, b_hi2 = w_bracket(Fr(125, 10), 'deg')
    out['w(12.5 deg) < 5000/4189'] = b_hi2 < Fr(5000, 4189)
    return out, {'g(109/100)': str(g(Fr(109, 100))), 'w*_bracket_float': [float(lo), float(hi)]}


# ---------------------------------------------------------------- item 6: the C rows
def check_C_row(name, r):
    wd = w_bracket(*r['delta']); wb = w_bracket(*r['beta'])
    H, a, b, S, E, Z = (r[k] for k in ('H', 'a', 'b', 'S', 'E', 'Z'))
    R = V - 4 * H
    h = {}
    h['delta<beta (wd_hi < wb_lo)'] = wd[1] < wb[0]
    h['H<=1'] = H <= 1
    h['5H>V'] = 5 * H > V
    h['a>=b'] = a >= b
    h['a<=1/w(delta) (a*wd_hi<=1)'] = a * wd[1] <= 1
    h['b<=1/w(beta) (b*wb_hi<=1)'] = b * wb[1] <= 1
    h['S<=ell_H(w(delta)) (ell_H decreasing, test at wd_hi)'] = S <= ell(H, wd[1])
    h['E>=max(0,e_H(w(delta))) (convex e_H: both enclosure ends)'] = (E >= 0 and E >= e_fn(H, wd[0])
                                                                     and E >= e_fn(H, wd[1]))
    h['2Z<=ell_R(w(beta)) (R in (1/2,1), test at wb_hi)'] = Fr(1, 2) < R < 1 and 2 * Z <= ell(R, wb[1])
    h['2+a+2b>V'] = 2 + a + 2 * b > V
    h['1/2<S<=1'] = Fr(1, 2) < S <= 1
    h['S>=b'] = S >= b
    h['4S>V-1+E'] = 4 * S > V - 1 + E
    h['2+5b/2+Z>V+E'] = 2 + Fr(5, 2) * b + Z > V + E
    L1, L2, U1, U2, U3 = windows(b, S, Z, E)
    lo, hi, hi3 = max(L1, L2), min(U1, U2), min(U1, U2, U3)
    h['W nonempty'] = lo < hi
    h['W width == displayed'] = hi - lo == r['width']
    h["W' == W (U3 >= min(U1,U2), O1-extra never binds)"] = U3 >= hi
    h['O1-extra with table E: max(L1,L2) < (V-3S)/2'] = lo < U3
    h['table E <= 811/12500'] = E <= Fr(811, 12500)
    # Lemma R quantities with the reduced E' (upper enclosure of max(0,e_H(w(delta))))
    Ep_hi = max(Fr(0), e_fn(H, wd[0]), e_fn(H, wd[1]))
    h["E'_hi <= table E"] = Ep_hi <= E
    h['w(delta) < 109/100'] = wd[1] < Fr(109, 100)
    h["E'_hi < 81/20000"] = Ep_hi < Fr(81, 20000)
    h['b > (V-3)/2'] = b > (V - 3) / 2
    h['w(beta) < 5000/4189'] = wb[1] < Fr(5000, 4189)
    ok = all(h.values())
    for k, v in h.items():
        need(f'{name}: {k}', v)
    return {'row': name, 'delta': [str(r['delta'][0]), r['delta'][1]], 'beta_deg': str(r['beta'][0]),
            'H': str(H), 'all_ok': ok, 'W': [str(lo), str(hi)], 'W_width': str(hi - lo),
            'binding_upper_of_W': ['U1', 'U2'][[U1, U2].index(hi)],
            'binding_lower_of_W': ['L1', 'L2'][[L1, L2].index(lo)],
            'margin_U3_minus_minU1U2': str(U3 - hi),
            'margin_U3_minus_minU1U2_float': float(U3 - hi),
            'failed': [k for k, v in h.items() if not v]}


# ---------------------------------------------------------------- item 5: edges
def edge_cases():
    out = {}
    # (a) author's inflated-E example with own kernel: delta=0, beta=1 deg
    wb = w_bracket(Fr(1), 'deg')
    H, a, S, b, Z = Fr(1), Fr(1), Fr(1), Fr(49, 50), Fr(49, 100)
    R = V - 4 * H
    for E in (Fr(1, 5), Fr(0)):
        hyp = (H <= 1 and 5 * H > V and a >= b and a <= 1 and b * wb[1] <= 1
               and S <= ell(H, Fr(1)) and E >= max(Fr(0), e_fn(H, Fr(1)))
               and Fr(1, 2) < R < 1 and 2 * Z <= ell(R, wb[1])
               and 2 + a + 2 * b > V and Fr(1, 2) < S <= 1 and S >= b
               and 4 * S > V - 1 + E and 2 + Fr(5, 2) * b + Z > V + E)
        L1, L2, U1, U2, U3 = windows(b, S, Z, E)
        out[f'inflated example E={E}'] = {
            'thm_main_hyps': hyp, 'W_nonempty': max(L1, L2) < min(U1, U2),
            "W'_nonempty": max(L1, L2) < min(U1, U2, U3), 'W_eq_Wprime': U3 >= min(U1, U2),
            'W': [str(max(L1, L2)), str(min(U1, U2))], "W'": [str(max(L1, L2)), str(min(U1, U2, U3))]}
    need('edge: E=1/5 example satisfies thm:main, W nonempty, W\' empty',
         out['inflated example E=1/5']['thm_main_hyps'] and out['inflated example E=1/5']['W_nonempty']
         and not out['inflated example E=1/5']["W'_nonempty"])
    need("edge: same example with E'=0 satisfies thm:main and W' nonempty",
         out['inflated example E=0']['thm_main_hyps'] and out['inflated example E=0']["W'_nonempty"])
    # W' strictly smaller than W even with E = E' (so 'W'=W' is a C-row fact only)
    need("edge: with E'=0 in the same example W' is a proper subinterval of W (U3 < min(U1,U2))",
         not out['inflated example E=0']['W_eq_Wprime'])
    # (b) delta = 0: w(delta)=1, e_H(1)=0 for every H, so E'=0
    need('edge: e_H(1)=0 for H in {V/5+1/1000, 1}', e_fn(V / 5 + Fr(1, 1000), Fr(1)) == 0 and e_fn(Fr(1), Fr(1)) == 0)
    # (c) E = 0: then E' = max(0,e_H) <= E = 0, so E' = 0 = E (trivial reduction)
    # (d) beta = pi/4: vacuous (see constants); also the hypothesis set is empty for w(beta)>=5000/4189
    return out


# ---------------------------------------------------------------- stress test (counterexample attempt)
def stress_test(n_samples=100000, seed=20260923):
    """COMPUTED sampling (not a proof): exact-rational random parameter sets that satisfy
    thm:main's hypotheses (wd = w(delta), wb = w(beta) as free rationals, 1 <= wd < wb <= sqrt2;
    every value in [1, sqrt2] is w(t) for some t in [0, pi/4]).  Biased to boundaries.
    Each accepted sample is tested against every Lemma R conclusion."""
    rng = random.Random(seed)

    def u():
        x = rng.random()
        m = rng.random()
        if m < 0.2:
            x = x * 1e-4          # near 0
        elif m < 0.4:
            x = 1 - x * 1e-4      # near 1
        return Fr(x).limit_denominator(10 ** 9)

    acc = 0; viol = []; max_wd = Fr(1); max_Ep = Fr(0); min_marg = None; m1 = None; m2 = None
    for _ in range(n_samples):
        wd = 1 + u() * Fr(1, 10) if rng.random() < 0.5 else Fr(107, 100) + u() * Fr(155, 10000)
        wb = wd + (Fr(1194, 1000) - wd) * u() + Fr(1, 10 ** 12)
        if wb * wb > 2 or not wd < wb:
            continue
        H = V / 5 + (1 - V / 5) * u()
        if H == V / 5:
            continue
        amax = 1 / wd
        bmax = 1 / wb
        a = amax - u() * Fr(1, 20)
        blo = (V - 2 - a) / 2
        if blo >= min(a, bmax):
            continue
        b = blo + (min(a, bmax) - blo) * (1 - u() * Fr(999, 1000)) if rng.random() < 0.5 else blo + (min(a, bmax) - blo) * u()
        if b <= blo:
            continue
        Smax = min(Fr(1), ell(H, wd))
        Slo = max(Fr(1, 2), b)
        if Slo > Smax:
            continue
        S = Slo + (Smax - Slo) * u()
        if S == Fr(1, 2):
            continue
        R = V - 4 * H
        Zmax = ell(R, wb) / 2
        Z = Zmax * (1 - u() * Fr(1, 2))
        if Z <= 0:
            continue
        E0 = max(Fr(0), e_fn(H, wd))
        E = E0 + u() * Fr(3, 10) if rng.random() < 0.6 else E0
        if not thm_main_hyps(wd, wb, H, a, b, S, Z, E):
            continue
        acc += 1
        c = lemma_R_conclusions(wd, wb, H, a, b, S, Z, E)
        if not all(c.values()):
            viol.append({'wd': str(wd), 'wb': str(wb), 'H': str(H), 'a': str(a), 'b': str(b), 'S': str(S),
                         'Z': str(Z), 'E': str(E), 'failed': [k for k, v in c.items() if not v]})
        max_wd = max(max_wd, wd)
        Ep = max(Fr(0), e_fn(H, wd))
        max_Ep = max(max_Ep, Ep)
        L1p, L2, U1, U2, U3 = windows(b, S, Z, Ep)
        marg = min(U1, U2, U3) - max(L1p, L2)
        min_marg = marg if min_marg is None else min(min_marg, marg)
        m1 = U3 - L1p if m1 is None else min(m1, U3 - L1p)
        m2 = U3 - L2 if m2 is None else min(m2, U3 - L2)
    need('stress: some samples accepted', acc > 1000)
    need('stress: no violation of any Lemma R conclusion', not viol)
    return {'label': 'COMPUTED (sampling; not a proof)', 'seed': seed, 'drawn': n_samples, 'accepted': acc,
            'violations': viol[:5], 'n_violations': len(viol), 'max_wd_seen': float(max_wd),
            "max_E'_seen": float(max_Ep), "min_W'_width_seen": float(min_marg) if min_marg is not None else None,
            "min_(U3-L1')_seen": float(m1), 'min_(U3-L2)_seen': float(m2),
            'analytic_lower_bounds': {"U3-L1' > ((5-V)-5E')/8 > (811/2500-81/4000)/8": float((Fr(811, 2500) - Fr(81, 4000)) / 8),
                                      'U3-L2 > ((3V-11)/2 - 1)/2 = 2567/10000': float(Fr(2567, 10000))}}


def extremal_probe():
    """Deterministic exact probe of the supremum of w(delta) allowed by thm:main:
    choose H just above V/5, S = ell_H(wd), E = E' = max(0,e_H(wd)); the covering condition
    4S > V-1+E is then the only binding constraint on wd.  Shows wd can approach the root
    w* of g (so 109/100 is a valid, slightly loose cap) and that E' stays < 81/20000."""
    out = {}
    H = V / 5 + Fr(1, 10 ** 9)
    wd = Fr(1)
    step = Fr(1, 10)
    for _ in range(80):     # bisection on the largest wd with 4 ell_H(wd) > V-1+max(0,e_H(wd))
        cand = wd + step
        if 4 * ell(H, cand) > V - 1 + max(Fr(0), e_fn(H, cand)):
            wd = cand
        step /= 2
    out['sup_wd_approx'] = float(wd)
    out['e_H at that wd'] = float(max(Fr(0), e_fn(H, wd)))
    need('extremal: wd < 109/100 at the covering boundary', wd < Fr(109, 100))
    need("extremal: E' < 81/20000 at the covering boundary", max(Fr(0), e_fn(H, wd)) < Fr(81, 20000))
    return out


# ---------------------------------------------------------------- item 7: E1 and witnesses; claim text
def e1_and_witness_control():
    out = {}
    thr = Fr(5000, 4189) ** 2        # any tilt with w^2 >= thr lies outside EVERY Lemma R domain
    thr828 = w_bracket(Fr(828, 100), 'deg')[1] ** 2
    srcs = {}
    p = os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')
    raw = open(p, 'rb').read()
    d = json.loads(raw)
    srcs['archive candidate_data.json (L=U, 60-digit decimals as exact rationals)'] = (
        [(Fr(q['cos']), Fr(q['sin'])) for q in d['squares']], hashlib.sha256(raw).hexdigest())
    raw2 = git_show('49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json')
    d2 = json.loads(raw2)
    srcs['Team B e1_rational_at_V.json @49d4f23 (L=V)'] = (
        [(Fr(q['cos']), Fr(q['sin'])) for q in d2['squares']], hashlib.sha256(raw2).hexdigest())
    for k, (sq, sha) in srcs.items():
        w2 = [((abs(c) + abs(s)) ** 2) / (c * c + s * s) for c, s in sq]
        n_out = sum(1 for x in w2 if x >= thr)
        out[k] = {'sha256': sha, 'n': len(sq), 'tilts_with_w>=5000/4189 (outside every Lemma R domain)': n_out,
                  'tilts_certainly_>8.28deg': sum(1 for x in w2 if x > thr828),
                  'max_w_float': max(float(x) ** 0.5 for x in w2)}
        need(f'E1 control [{k}]: 17 squares and >=1 tilt outside every Lemma R domain', len(sq) == 17 and n_out >= 1)
    # relaxation witnesses (directions read from the files themselves)
    wit = {}
    pw = json.load(open(os.path.join(ROOT, 'archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json')))
    wit['PAIR-WITNESS single'] = [tuple(Fr(x) for x in pw['single']['u'])]
    wit['PAIR-WITNESS reflected'] = [tuple(Fr(x) for x in pw['reflected']['u'])]
    nc = json.load(open(os.path.join(ROOT, 'teams/team-a/runs/20260922-01/core-row-geometry/cands/NCORE_r1.json')))
    wit['NCORE_r1'] = [tuple(Fr(x) for x in nc['Q1']['u']), tuple(Fr(x) for x in nc['Q2']['u'])]
    src = open(os.path.join(ROOT, 'teams/team-a/runs/20260922-01/joint-budget-relaxation/regressions.py')).read()
    q = re.findall(r'\(Fr\((\d+), (\d+)\), Fr\((-?\d+), (\d+)\)\)\)', src)
    dirs = [(Fr(int(a), int(b)), Fr(int(c), int(d))) for a, b, c, d in q]
    wit["s' witness + N1 (regressions.py direction tuples)"] = dirs
    for k, sq in wit.items():
        w2 = [((abs(c) + abs(s)) ** 2) / (c * c + s * s) for c, s in sq]
        n_out = sum(1 for x in w2 if x >= thr)
        out[k] = {'directions': [[str(c), str(s)] for c, s in sq], 'n_outside_every_domain': n_out}
        need(f'witness control [{k}]: some exceptional tilt outside every Lemma R domain', n_out >= 1)
    return out


def claim_text_check():
    raw = git_show('8a8f82d:teams/team-a/runs/20260923-01/adversary-rp4o1/claim.json')
    c = json.loads(raw)
    deps = ' '.join(c['dependencies'])
    out = {'sha256': hashlib.sha256(raw).hexdigest(), 'status': c['status'],
           'producer_commit': c['producer_commit']}
    out['names O1 (TEAM-A-R01-RP4O1)'] = 'TEAM-A-R01-RP4O1' in deps
    out['names lem:chain and lem:chord'] = 'lem:chain' in deps and 'lem:chord' in deps
    out['says NOT master-accepted'] = 'NOT master-accepted' in deps
    out['status candidate'] = c['status'] == 'candidate'
    out['remaining_gap mentions E1 outside'] = 'E1' in c['remaining_gap']
    out['producer_commit filled'] = c['producer_commit'] is not None
    for k in ('names O1 (TEAM-A-R01-RP4O1)', 'names lem:chain and lem:chord', 'says NOT master-accepted',
              'status candidate', 'remaining_gap mentions E1 outside'):
        need('claim.json: ' + k, out[k])
    return out


if __name__ == '__main__':
    need('pi bracket valid and tight', PI_LO < PI_HI and PI_HI - PI_LO < Fr(1, 10 ** 50)
         and Fr(314159, 100000) < PI_LO and PI_HI < Fr(314160, 100000))
    tex = git_show('c91f22d4:research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex').decode()
    tex_sha = hashlib.sha256(tex.encode()).hexdigest()
    C = parse_C(tex)
    need('parsed twelve C rows with all constants', len(C) == 12 and all(len(r) == 9 for r in C.values()))
    consts, cinfo = lemma_R_constants()
    for k, v in consts.items():
        need('LemmaR constants: ' + k, v)
    Cres = [check_C_row(n, r) for n, r in C.items()]
    EDGE = edge_cases()
    EXT = extremal_probe()
    ST = stress_test()
    CTRL = e1_and_witness_control()
    CLM = claim_text_check()
    for r in Cres:
        print(r['row'], 'ok' if r['all_ok'] else 'FAIL', 'delta', r['delta'], 'beta', r['beta_deg'],
              'W binding', r['binding_lower_of_W'], r['binding_upper_of_W'],
              "U3-min(U1,U2) = %.4f" % r['margin_U3_minus_minU1U2_float'])
    print('Lemma R constants:', all(consts.values()), cinfo)
    print('extremal probe:', EXT)
    print('stress test: accepted', ST['accepted'], 'violations', ST['n_violations'],
          'max wd %.5f' % ST['max_wd_seen'], "max E' %.6f" % ST["max_E'_seen"],
          "min W' width %.5f" % ST["min_W'_width_seen"], "min U3-L1' %.5f" % ST["min_(U3-L1')_seen"],
          'min U3-L2 %.5f' % ST['min_(U3-L2)_seen'])
    for k, v in CTRL.items():
        print('control', k, {kk: vv for kk, vv in v.items() if kk not in ('directions', 'sha256')})
    print('claim.json:', {k: v for k, v in CLM.items() if k != 'sha256'})
    fails = [n for n, ok in CHECKS if not ok]
    res = {'object': 'TEAM-A-R02-O1R (Lemma R) @ 8a8f82d', 'auditor': 'adversary-o1r',
           'upstream_tex': 'c91f22d4:research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex',
           'upstream_tex_sha256': tex_sha, 'pi_kernel': 'Euler arctan(1/2)+arctan(1/3)',
           'n_checks': len(CHECKS), 'failures': fails, 'all_pass': not fails,
           'lemma_R_constants': {k: v for k, v in consts.items()} | cinfo,
           'C_rows': Cres, 'edge_cases': EDGE, 'extremal_probe': EXT, 'stress_test': ST,
           'controls': CTRL, 'claim_json': CLM}
    json.dump(res, open(os.path.join(HERE, 'lemma_r_audit.json'), 'w'), indent=1)
    print('checks:', len(CHECKS), 'failures:', fails[:10])
    print('LEMMA R AUDIT: ALL CHECKS PASS' if not fails else 'LEMMA R AUDIT: FAILURES PRESENT')
