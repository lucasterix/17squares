"""Exact audit certificate for TEAM-A-R01-RP4O1 (producer commit dc6dba0).

Auditor: adversary-rp4o1 (non-author), run 20260923-01.  Own kernel only
(o1_kernel.py); no producer script is imported.  Every decision is a
fractions.Fraction comparison.

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py
Writes o1_audit_certificate.json next to this file and prints a summary whose
last line must be   AUDIT CERTIFICATE: ALL CHECKS PASS

What is certified (see the structured audit for the proofs):
  C rows (thm:main table, parsed from the upstream tex, sha256 pinned):
    every displayed hypothesis (eq:bounds1)-(eq:zonecond) with the auditor's
    own enclosures of w(delta), w(beta); window W of (eq:phase3) and its
    displayed width; the O1 window W' = (max(L1,L2), min(U1,U2,(V-3S)/2)),
    (O1-extra), E <= 811/12500 (makes (O1-extra) automatic, Lemma R below),
    and the ordering q0 < V-q3 < 1-E, |(V-q3)-p2| < Z for p2 in [P1-,P1+]
    at the two closed ends of W' (non-strict at the ends, strict inside).
  Lemma R (redundancy of O1-extra): exact constants used in its proof.
  F rows (thm:four table): every displayed hypothesis, window width, and
    2c_+ + 3S < V (the producer's 'Q* step redundant' remark).
  Coverage gain table and E1 negative control (both E1 sources).
  An explicit parameter set where W is nonempty but W' is empty
  (only possible with an inflated E; Lemma R shows it is not a limitation).
"""
from fractions import Fraction as Fr
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, HERE)
import o1_kernel as K
from o1_kernel import V, ell, e_fn

C, F = K.parse_tables(ROOT)
ALL_OK = True
FAILS = []


def need(name, cond):
    global ALL_OK
    if not cond:
        ALL_OK = False
        FAILS.append(name)
    return bool(cond)


def s(x):
    return str(x)


def pins(b):
    return {k: (1 + Fr(2 * k - 1, 2) * b, V - 1 - Fr(7 - 2 * k, 2) * b) for k in (1, 2, 3)}


# ------------------------------------------------------------------ C rows
def check_C(name, r):
    wd = K.w_enclosure(*r['delta']); wb = K.w_enclosure(*r['beta'])
    H, a, b, S, E, Z = r['H'], r['a'], r['b'], r['S'], r['E'], r['Z']
    R = V - 4 * H
    h = {}
    h['0<=delta<beta<=pi/4 (w_hi(delta)<w_lo(beta))'] = wd[1] < wb[0]
    h['H<=1'] = H <= 1
    h['5H>V'] = 5 * H > V
    h['a>=b'] = a >= b
    h['a<=1/w(delta)'] = a * wd[1] <= 1
    h['b<=1/w(beta)'] = b * wb[1] <= 1
    h['H>1/2 so ell_H decreasing on [1,oo)'] = 2 * H > 1
    h['S<=ell_H(w(delta)) via ell_H(w_hi)'] = S <= ell(H, wd[1])
    h['E>=0'] = E >= 0
    h['E>=e_H on [1,w_hi(delta)] (convex)'] = E >= e_fn(H, wd[1])
    h['1/2<R<1'] = Fr(1, 2) < R < 1
    h['Z>0'] = Z > 0
    h['2Z<=ell_R(w(beta)) via ell_R(w_hi)'] = 2 * Z <= ell(R, wb[1])
    h['2+a+2b>V'] = 2 + a + 2 * b > V
    h['1/2<S<=1'] = Fr(1, 2) < S <= 1
    h['S>=b'] = S >= b
    h['4S>V-1+E'] = 4 * S > V - 1 + E
    h['2+5b/2+Z>V+E'] = 2 + Fr(5, 2) * b + Z > V + E
    L1 = V - 1 + E - 3 * S; L2 = V - 1 - Fr(5, 2) * b - Z - S
    U1 = S; U2 = 1 + Fr(5, 2) * b + Z - 3 * S; U3 = (V - 3 * S) / 2
    lo = max(L1, L2); hi = min(U1, U2); hi3 = min(U1, U2, U3)
    h['W nonempty'] = lo < hi
    h['W width equals displayed'] = (hi - lo) == r['width_W']
    h['O1-extra max(L1,L2)<(V-3S)/2'] = lo < U3
    h["W' nonempty"] = lo < hi3
    h['E<=811/12500 (Lemma R)'] = E <= Fr(811, 12500)
    # pinnear3 monotonicity (uses S>=b): L2 = max_k(P_k^+ - Z - kS), U2 = min_k(P_k^- + Z - kS)
    P = pins(b)
    h['L2 = max_k (P_k^+ - Z - kS)'] = L2 == max(P[k][1] - Z - k * S for k in (1, 2, 3))
    h['U2 = min_k (P_k^- + Z - kS)'] = U2 == min(P[k][0] + Z - k * S for k in (1, 2, 3))
    h['V - [P1-,P1+] = [P3-,P3+]'] = (V - P[1][1], V - P[1][0]) == P[3]
    # Steps 4-5 at the CLOSED ends of W' (non-strict there => strict inside)
    for tag, c in (('lo', lo), ('hi', hi3)):
        q3 = c + 3 * S
        h[f'[{tag}] q0 <= V-q3'] = c <= V - q3
        h[f'[{tag}] V-q3 <= 1-E'] = V - q3 <= 1 - E
        h[f'[{tag}] |V-q3-P1-|<=Z and |V-q3-P1+|<=Z'] = (abs(V - q3 - P[1][0]) <= Z and abs(V - q3 - P[1][1]) <= Z)
        for k in (1, 2, 3):
            qk = c + k * S
            h[f'[{tag}] |q{k}-P{k}+-|<=Z'] = abs(qk - P[k][0]) <= Z and abs(qk - P[k][1]) <= Z
        h[f'[{tag}] c-S<0'] = c - S <= 0
        h[f'[{tag}] q3>=V-1+E'] = q3 >= V - 1 + E
    cmid = (lo + hi3) / 2
    q3 = cmid + 3 * S
    h['[mid] q0 < V-q3 < 1-E (strict)'] = cmid < V - q3 < 1 - E
    ok = all(h.values())
    for k, v in h.items():
        need(f'{name}: {k}', v)
    return {
        'row': name, 'delta': r['delta'], 'beta_deg': r['beta'][0], 'H': s(H), 'all_hypotheses_and_steps': ok,
        'W': [s(lo), s(hi)], 'W_width': s(hi - lo), "W'": [s(lo), s(hi3)], "W'_width": s(hi3 - lo),
        "W'_binding_upper": ['U1', 'U2', '(V-3S)/2'][[U1, U2, U3].index(hi3)],
        "W'_equals_W": hi3 == hi,
        'margin_(V-3S)/2-max(L1,L2)': s(U3 - lo),
        'margin_811/12500-E': s(Fr(811, 12500) - E),
        'c_mid': s(cmid), 'V-q3_at_c_mid': s(V - q3),
        'failed': [k for k, v in h.items() if not v],
    }


# ------------------------------------------------------------------ F rows
def check_F(name, r):
    wd = K.w_enclosure(*r['delta']); wb = K.w_enclosure(*r['beta'])
    H, S, a, b, SA, E, ZH, ZR = (r[k] for k in ('H', 'S', 'a', 'b', 'SA', 'E', 'ZH', 'ZR'))
    R = V - 4 * H
    h = {}
    h['w_hi(delta)<w_lo(beta)'] = wd[1] < wb[0]
    h['H<=1'] = H <= 1; h['5H>V'] = 5 * H > V; h['1/2<R<H'] = Fr(1, 2) < R < H
    h['a>=b'] = a >= b; h['a<=1/w(delta)'] = a * wd[1] <= 1; h['b<=1/w(beta)'] = b * wb[1] <= 1
    h['2+a+2b>V'] = 2 + a + 2 * b > V
    h['0<S<=1'] = 0 < S <= 1
    h['S<=ell_H(w(delta))'] = S <= ell(H, wd[1])
    h['S<=ell_R(w(beta))'] = S <= ell(R, wb[1])
    h['S_A^-<=ell_H(w(delta))'] = SA <= ell(H, wd[1])
    h['2Z_H<=ell_H(w(beta))'] = 2 * ZH <= ell(H, wb[1])
    h['2Z_R<=ell_R(w(beta))'] = 2 * ZR <= ell(R, wb[1])
    h['E>=max(0,e_H,e_R)'] = E >= max(Fr(0), e_fn(H, wd[1]), e_fn(R, wb[1]))
    P = pins(b); Zk = {1: ZH, 2: ZH, 3: ZR}
    cm = max([V - 1 + E - 3 * S] + [P[k][1] - Zk[k] - k * S for k in (1, 2, 3)])
    cp = min([S] + [P[k][0] + Zk[k] - k * S for k in (1, 2, 3)])
    h['W nonempty'] = cm < cp
    h['W width equals displayed'] = (cp - cm) == r['width_W']
    h['2c_+ + 3S < V'] = 2 * cp + 3 * S < V
    ok = all(h.values())
    for k, v in h.items():
        need(f'{name}: {k}', v)
    return {'row': name, 'delta': r['delta'], 'beta_deg': r['beta'][0], 'all_ok': ok,
            'c_minus': s(cm), 'c_plus': s(cp), 'V-(2c_++3S)': s(V - 2 * cp - 3 * S),
            'failed': [k for k, v in h.items() if not v]}


# ------------------------------------------------------------------ Lemma R constants
def lemma_R():
    """Lemma R (auditor, PROVED; this function certifies its rational constants).

    Statement.  Let real delta, beta, H, a, b, S, Z, E satisfy (eq:bounds1)-
    (eq:zonecond) of thm:main.  Put E' = max(0, e_H(w(delta))).  Then
    (i)  the same parameters with E replaced by E' satisfy (eq:bounds1)-(eq:zonecond);
    (ii) E' < 81/20000 <= 811/12500 = (5-V)/5;
    (iii) with E', max(L1', L2) < min(U1, U2, (V-3S)/2), i.e. (O1-extra) holds.
    Hence Theorem O1's conclusion (no packing at L <= V with all tilts <= beta and
    at most four tilts > delta) follows from thm:main's hypotheses ALONE.

    Proof.  (i) E occurs only as a lower-bounded quantity in (eq:bounds2) and on
    the harder side of (eq:covercond), (eq:zonecond); E' <= E.
    (ii) Let w = w(delta) in [1, sqrt2].  S <= ell_H(w) and (eq:covercond) give
    4(w - H(w^2-1)) > V - 1 + e_H(w), i.e. 5w - V > (9/2)H(w^2-1)
    >= (9V/10)(w^2-1) (5H > V, w^2 >= 1).  So g(w) = (9V/10)(w^2-1) - 5w + V < 0.
    g'(w) = (9V/5)w - 5 > 0 on w >= 1 and g(109/100) > 0, so w < 109/100.
    e_H(w) = (w-1)(H(w+1)/2 - 1) <= (w-1)^2/2 < (9/100)^2/2 = 81/20000 (H <= 1).
    (iii) L1' < (V-3S)/2 iff 3S > V-2+2E'; (eq:covercond) gives
    3S > 3(V-1+E')/4 >= V-2+2E' because 5E' <= 5-V.  L2 < (V-3S)/2 iff
    S < 2+5b+2Z-V; (eq:chaincond) and a <= 1/w(delta) <= 1 give b > (V-3)/2, so
    2+5b+2Z-V > (3V-11)/2 = 7567/5000 > 1 >= S.  max(L1',L2) < min(U1,U2) is
    thm:main's own nonemptiness argument (uses S in (1/2,1], E' >= 0,
    (eq:covercond), (eq:zonecond)).  QED."""
    out = {}
    g = lambda w: Fr(9, 10) * V * (w * w - 1) - 5 * w + V
    out['g(w)=(9V/10)(w^2-1)-5w+V ; g(1)<0'] = g(Fr(1)) < 0
    out["g'(w)=(9V/5)w-5 > 0 for w>=1"] = Fr(9, 5) * V - 5 > 0
    out['g(109/100) > 0'] = g(Fr(109, 100)) > 0
    out['(9/100)^2/2 = 81/20000 < 811/12500'] = Fr(81, 20000) < Fr(811, 12500)
    out['5-V>0'] = 5 - V > 0
    out['(3V-11)/2 > 1'] = (3 * V - 11) / 2 > 1
    out['V-4>1/2'] = V - 4 > Fr(1, 2)
    for k, v in out.items():
        need('LemmaR: ' + k, v)
    return {k: v for k, v in out.items()} | {'g(109/100)': s(g(Fr(109, 100)))}


# ------------------------------------------------------------------ inflated-E example
def inflated_E_example():
    """delta=0, beta=1 deg, H=1, a=1, S=1, b=49/50, Z=49/100, E=1/5:
    thm:main hypotheses hold, W nonempty, W' empty.  With E=0 (allowed, e_H(1)=0) W' is nonempty."""
    wb = K.w_enclosure('1', 'deg'); wd = (Fr(1), Fr(1))
    H = Fr(1); a = Fr(1); S = Fr(1); b = Fr(49, 50); Z = Fr(49, 100)
    R = V - 4 * H
    res = {}
    for E in (Fr(1, 5), Fr(0)):
        h = {'b<=1/w(beta)': b * wb[1] <= 1, '2Z<=ell_R(w(beta))': 2 * Z <= ell(R, wb[1]),
             'S<=ell_H(1)=1': S <= ell(H, wd[1]), 'E>=max(0,e_H(1))': E >= 0,
             '2+a+2b>V': 2 + a + 2 * b > V, '1/2<S<=1': Fr(1, 2) < S <= 1, 'S>=b': S >= b,
             '4S>V-1+E': 4 * S > V - 1 + E, '2+5b/2+Z>V+E': 2 + Fr(5, 2) * b + Z > V + E,
             'H<=1,5H>V,a>=b,a<=1/w(0)': H <= 1 and 5 * H > V and a >= b and a <= 1}
        L1 = V - 1 + E - 3 * S; L2 = V - 1 - Fr(5, 2) * b - Z - S
        U1 = S; U2 = 1 + Fr(5, 2) * b + Z - 3 * S; U3 = (V - 3 * S) / 2
        res[f'E={E}'] = {'thm_main_hypotheses': all(h.values()), 'W_nonempty': max(L1, L2) < min(U1, U2),
                         "W'_nonempty": max(L1, L2) < min(U1, U2, U3)}
    need('inflated-E: E=1/5 hyps hold, W nonempty, W\' empty',
         res['E=1/5']['thm_main_hypotheses'] and res['E=1/5']['W_nonempty'] and not res['E=1/5']["W'_nonempty"])
    need('inflated-E: E=0 W\' nonempty', res['E=0']['thm_main_hypotheses'] and res['E=0']["W'_nonempty"])
    return res


# ------------------------------------------------------------------ coverage table
def coverage(Cres, Fres):
    rows = []
    fb = {}
    for r in F.values():
        fb.setdefault(r['delta'], []).append(Fr(r['beta'][0]))
    for name, r in C.items():
        f = max(fb.get(r['delta'], [Fr(0)]))
        rows.append({'row': name, 'delta': r['delta'], 'beta_O1': r['beta'][0],
                     'beta_thm_four_same_delta': (str(f) if f else None),
                     'gain_deg': (str(Fr(r['beta'][0]) - f) if f else 'new delta')})
    return rows


# ------------------------------------------------------------------ E1 control
def e1_control():
    out = {}
    wb_hi = K.w_enclosure('8.28', 'deg')[1]
    wb_lo = K.w_enclosure('7.46', 'deg')[0]
    wd = K.w_enclosure('1/64', 'rad')
    srcs = {}
    d = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    srcs['archive E1 (60-digit decimals as exact rationals), L=U'] = [(Fr(q['cos']), Fr(q['sin'])) for q in d['squares']]
    tb = os.path.join(HERE, '_e1_rational_at_V.json')
    if os.path.exists(tb):
        import hashlib
        # provenance: git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
        need('Team B E1 copy sha256', hashlib.sha256(open(tb, 'rb').read()).hexdigest()
             == '80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70')
        d2 = json.load(open(tb))
        srcs['Team B e1_rational_at_V.json @49d4f23, L=V'] = [(Fr(q['cos']), Fr(q['sin'])) for q in d2['squares']]
    for k, sq in srcs.items():
        # ratio (|c|+|s|)^2/(c^2+s^2) = w(t)^2 for the unsigned tilt t of direction (c,s)
        rat = [((abs(c) + abs(s_)) ** 2) / (c * c + s_ * s_) for c, s_ in sq]
        above_828 = sum(1 for x in rat if x > wb_hi ** 2)
        above_746 = sum(1 for x in rat if x > wb_lo ** 2)
        le_d = sum(1 for x in rat if x <= wd[0] ** 2)
        gt_d = sum(1 for x in rat if x > wd[1] ** 2)
        out[k] = {'n_squares': len(sq), 'tilts_certainly_>8.28deg': above_828,
                  'tilts_certainly_>7.46deg': above_746, 'tilts_certainly_<=1/64rad': le_d,
                  'tilts_certainly_>1/64rad': gt_d}
        need(f'E1 control {k}: some tilt > 8.28 deg (outside every O1 domain)', above_828 >= 1)
    # known relaxation witnesses (directions transcribed from the files named)
    wit = {
        'PAIR-WITNESS (phase_witness_certificate.json)': [(Fr(21, 29), Fr(20, 29)), (Fr(21, 29), Fr(-20, 29))],
        "s' witness (joint-budget-relaxation/regressions.py)": [(Fr(45, 53), Fr(28, 53)), (Fr(4059, 5741), Fr(4060, 5741))],
        'N1 (joint-budget-relaxation/regressions.py)': [(Fr(45, 53), Fr(28, 53)), (Fr(697, 985), Fr(696, 985))],
        'NCORE_r1 (core-row-geometry/cands/NCORE_r1.json)': [(Fr(4059, 5741), Fr(4060, 5741)), (Fr(840, 841), Fr(-41, 841))],
    }
    for k, sq in wit.items():
        rat = [((abs(c) + abs(s_)) ** 2) / (c * c + s_ * s_) for c, s_ in sq]
        n_above = sum(1 for x in rat if x > wb_hi ** 2)
        out[k] = {'exceptional_tilts_certainly_>8.28deg': n_above, 'of': len(sq)}
        need(f'witness {k}: some tilt > 8.28 deg (outside every O1 domain)', n_above >= 1)
    return out


if __name__ == '__main__':
    Cres = [check_C(n, r) for n, r in C.items()]
    Fres = [check_F(n, r) for n, r in F.items()]
    LR = lemma_R()
    IE = inflated_E_example()
    COV = coverage(Cres, Fres)
    E1 = e1_control()
    for r in Cres:
        print(r['row'], 'ok' if r['all_hypotheses_and_steps'] else 'FAIL', 'delta', r['delta'][0], r['delta'][1],
              'beta', r['beta_deg'], "W' width", f"{float(Fr(r['''W'_width'''])):.4e}",
              "binding", r["W'_binding_upper"], "W'==W", r["W'_equals_W"])
    for r in Fres:
        print(r['row'], 'ok' if r['all_ok'] else 'FAIL', 'V-(2c_++3S) =', f"{float(Fr(r['V-(2c_++3S)'])):.4f}")
    print('Lemma R constants:', all(v for k, v in LR.items() if isinstance(v, bool)))
    print('inflated-E example:', IE)
    print('E1 control:', E1)
    res = {'object': 'TEAM-A-R01-RP4O1 @ dc6dba0 (O1_reflected_wall_count.md)',
           'upstream_tex_sha256': K.TEX_SHA256,
           'pi_enclosure': [str(K.PI_LO)[:20] + '...', 'width < 1e-55'],
           'C_rows': Cres, 'F_rows': Fres, 'lemma_R': LR, 'inflated_E_example': IE,
           'coverage_vs_thm_four': COV, 'E1_control': E1, 'failures': FAILS, 'all_pass': ALL_OK}
    json.dump(res, open(os.path.join(HERE, 'o1_audit_certificate.json'), 'w'), indent=1)
    print('failures:', FAILS[:10])
    print('AUDIT CERTIFICATE: ALL CHECKS PASS' if ALL_OK else 'AUDIT CERTIFICATE: FAILURES PRESENT')
