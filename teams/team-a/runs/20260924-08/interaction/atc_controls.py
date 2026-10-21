"""atc_controls.py -- controls for Lemma ATC (anchored token chords): E1 at V and the nine actual
16-square cross-pair packings must satisfy every consequence; mutations must be detected.

Own code (worker `interaction`, Team A run 20260924-08).  Exact Fractions.  Grids of lines/phases are
finite samples: for controls a clean pass is a CONSISTENCY check of the implementation (the lemma is proved
analytically), not a proof.

Checks
  (P) packing check: pairwise separating-axis test with exact rational rotations (touching allowed) and
      containment of every vertex in [0, V].
  (A) ATC(a) with ACTUAL anchors: for every near-axis square (|sin| <= sin(1/64) test: tilt 0 or small m)
      and every line meeting its open core, the closed core chord is the anchor; greedy feasibility of the
      one-line packing of the anchored unit chords, all other squares' chords as obstacles.
  (R) ATC(a) T-only range form (Fix ranges of si 20) for the cross-pair packings.
  (S) Lemma TS2 (rigid sandwich) with actual anchors for E1 and with ranges for cross pairs.
  (Pr) probe form for E1: at sampled generic phases the tokens' probe cells and anchors (probe points).
  (M) mutations: (M1) si12 coupled witness with token chord length s instead of 1 (core-level) -- must NOT be
      cut on its certificate line; (M2) the same witness with T0 raised by 1/50 -- the certificate line must
      become feasible; (M3) E1 with square 5 moved down by 1/100 must fail the packing check (P).

Usage:  /opt/homebrew/bin/python3 atc_controls.py   -> ATC CONTROLS PASS / FAIL
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tslib import V, S, Sq, chord, token_ranges, TAN_EPS_UB  # noqa: E402
import apl_cert  # noqa: E402
from ts_witnesses import RUNS, load_T, tokens_for  # noqa: E402

E1V = os.path.join(HERE, "inputs", "e1_rational_at_V.49d4f23.json")
CROSS = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
               glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
SIN_EPS_LB = Fr(1, 64) - Fr(1, 64) ** 3 / 6      # sin(1/64) >= eps - eps^3/6


def sat_separated(P, Q):
    """Exact: some edge normal of P or Q separates the two closed squares (touching allowed)."""
    for R in (P, Q):
        for n in ((R.c, R.sn), (-R.sn, R.c)):
            pa = [v[0] * n[0] + v[1] * n[1] for v in P.vertices()]
            qa = [v[0] * n[0] + v[1] * n[1] for v in Q.vertices()]
            if max(pa) <= min(qa) or max(qa) <= min(pa):
                return True
    return False


def packing_ok(sqs):
    for q in sqs:
        for (x, y) in q.vertices():
            if not (0 <= x <= V and 0 <= y <= V):
                return False, ("outside", q.name)
    for i in range(len(sqs)):
        for j in range(i + 1, len(sqs)):
            if not sat_separated(sqs[i], sqs[j]):
                return False, ("overlap", sqs[i].name, sqs[j].name)
    return True, None


def near_axis(q):
    """Unsigned tilt <= 1/64 (sufficient test used here: |sin| or |cos| below a certified lower bound of
    sin(1/64); all near-axis squares in the controls have tilt 0 or tiny m)."""
    return min(abs(q.sn), abs(q.c)) < SIN_EPS_LB


def actual_token_list(sqs):
    """Anchors from the ACTUAL open cores: ranges collapse to the actual corner (p, q)."""
    out = []
    for q in sqs:
        if near_axis(q):
            p0, q0 = q.x - S / 2, q.y - S / 2
            out.append((q.name, (p0, p0), (q0, q0)))
    return out


def apl_scan(tokens, Ts, n):
    bad = 0
    for axis in ('v', 'h'):
        for r in range(1, n):
            t0 = V * Fr(r, n)
            if apl_cert.find_certificate(tokens, Ts, axis, t0) is not None:
                bad += 1
    return bad


def ts2_scan_actual(sqs, n=24):
    """TS2 with actual anchors; returns (#active, #violations, min margin)."""
    from tslib import strips_for_token
    toks = actual_token_list(sqs)
    act = viol = 0
    mn = None
    for (lab, px, qy) in toks:
        others = [q for q in sqs if q.name != lab]
        for (axis, (lo, hi), thr) in strips_for_token(px, qy):
            lines = [lo + (hi - lo) * Fr(r, n) for r in range(1, n)]
            below_thr, above_thr = thr
            chs = {q.name: [chord(q, axis, t) for t in lines] for q in others}
            for A in others:
                for B in others:
                    if A.name == B.name:
                        continue
                    best = None
                    for a, t in enumerate(lines):
                        cA = chs[A.name][a]
                        if cA is None or not cA[0] < below_thr:
                            continue
                        for b, tp in enumerate(lines):
                            cB = chs[B.name][b]
                            if cB is None or not cB[1] > above_thr:
                                continue
                            mg = cB[0] - cA[1] - 1 + abs(t - tp) * TAN_EPS_UB
                            if best is None or mg < best:
                                best = mg
                    if best is not None:
                        act += 1
                        viol += best < 0
                        mn = best if mn is None or best < mn else mn
    return act, viol, mn


def probe_form(sqs, na=12):
    """ATC(a) probe form: at generic phases (a,b) in I^2, tokens = near-axis squares; the token's probe on
    the vertical probe line x = a + ks is (a+ks, b+ls) inside its core; anchor = the probe point."""
    D = V - 4 * S
    toks = [q for q in sqs if near_axis(q)]
    bad = 0
    tested = 0
    for i in range(1, na):
        for j in range(1, na):
            a = D + (S - D) * Fr(2 * i - 1, 2 * na) + Fr(1, 10 ** 7)
            b = D + (S - D) * Fr(2 * j - 1, 2 * na) + Fr(3, 10 ** 7)
            for axis in ('v', 'h'):
                for k in range(4):
                    t0 = (a if axis == 'v' else b) + k * S
                    anchors = []
                    for q in toks:
                        p0, q0 = q.x - S / 2, q.y - S / 2
                        lo_line, lo_other = (p0, q0) if axis == 'v' else (q0, p0)
                        if lo_line < t0 < lo_line + S:
                            # probe on this line inside the core: b+ls (resp. a+ls) in (q0, q0+s)
                            ph = b if axis == 'v' else a
                            pts = [ph + l * S for l in range(4) if lo_other < ph + l * S < lo_other + S]
                            assert len(pts) == 1, "token core must contain exactly one probe"
                            anchors.append((pts[0], pts[0], q.name))
                    others = [c for c in (chord(q, axis, t0) for q in sqs if not near_axis(q)) if c is not None]
                    tested += 1
                    if not greedy_points(sorted(anchors), others):
                        bad += 1
    return tested, bad


def greedy_points(anchors, chords):
    prev = Fr(0)
    for (g, h, lab) in anchors:
        start = max(prev, h - 1)
        ch = True
        while ch:
            ch = False
            for (a, b) in chords:
                if start < b and start + 1 > a:
                    start = b
                    ch = True
        if start > g or start + 1 > V:
            return False
        prev = start + 1
    return True


def load_cross(f):
    w = json.load(open(f))
    sqs = []
    for i, (x, y) in enumerate(w['T']):
        sqs.append(Sq.from_m(Fr(x), Fr(y), Fr(w['m'][i]), w['signs'][i], "T%d" % i))
    if 'cores' in w:
        for lab, (x, y) in sorted(w['cores'].items()):
            sqs.append(Sq(Fr(x), Fr(y), 1, 0, "A" + lab))
    else:
        for lab, v in sorted(w['A'].items()):
            m = Fr(v[2])
            sqs.append(Sq.from_m(Fr(v[0]), Fr(v[1]), abs(m), 1 if m >= 0 else -1, "A" + lab))
    return sqs


def main():
    fails = []
    # ---------------- E1 at V
    d = json.load(open(E1V))
    e1 = [Sq(Fr(e['x']), Fr(e['y']), Fr(e['cos']), Fr(e['sin']), "E%d" % i) for i, e in enumerate(d['squares'])]
    ok, why = packing_ok(e1)
    print("E1@V packing check:", ok, why or "")
    if not ok:
        fails.append("E1 packing")
    ntok = sum(1 for q in e1 if near_axis(q))
    print("E1@V near-axis squares:", ntok, "(k = %d)" % (17 - ntok))
    toksA = actual_token_list(e1)
    Ts = [q for q in e1 if not near_axis(q)]
    bad = apl_scan(toksA, Ts, 300)
    print("E1@V ATC(a) actual anchors: violated grid lines", bad, "of 598")
    if bad:
        fails.append("E1 APL")
    act, viol, mn = ts2_scan_actual(e1)
    print("E1@V TS2 actual anchors: active instances %d, violations %d, min margin %.6f" % (act, viol, float(mn)))
    if viol:
        fails.append("E1 TS2")
    tested, badp = probe_form(e1)
    print("E1@V ATC(a) probe form: %d probe lines tested, %d infeasible" % (tested, badp))
    if badp:
        fails.append("E1 probe")
    # ---------------- cross-pair controls
    toks20 = tokens_for(20, False)
    for f in CROSS:
        sqs = load_cross(f)
        ok, why = packing_ok(sqs)
        Tsq = [q for q in sqs if q.name.startswith("T")]
        badR = apl_scan(toks20, Tsq, 300)
        # actual-anchor form: tokens = ALL near-axis squares (a control 'T' with m = 1/128 has tilt
        # 2 atan(1/128) < 1/64 and is then a token); obstacles = the remaining squares
        badA = apl_scan(actual_token_list(sqs), [q for q in sqs if not near_axis(q)], 300)
        act, viol, mn = ts2_scan_actual(sqs, n=16)
        print("cross %-28s packing %s  ATC(a) range viol %d  actual viol %d  TS2 active %d viol %d" % (
            os.path.basename(f), ok, badR, badA, act, viol))
        if not ok or badR or badA or viol:
            fails.append(os.path.basename(f))
    # ---------------- mutations
    w = json.load(open(os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness",
                                    "wit_12_c_0102-0102_mm.json")))
    Ts12 = load_T(w)
    toks12 = tokens_for(12, False)
    cert = json.load(open(os.path.join(HERE, "out", "apl_certs.json")))[0]['certificate']
    axis, t0 = cert['axis'], Fr(cert['t0'])
    assert apl_cert.find_certificate(toks12, Ts12, axis, t0) is not None
    # M1: core-level chords (length s): shrink the unit requirement by scaling the problem
    chords = [c for c in (chord(T, axis, t0) for T in Ts12) if c is not None]
    G = apl_cert.guaranteed(toks12, axis, t0)
    prev = Fr(0)
    okM1 = True
    for (g, h, lab) in G:
        start = max(prev, h - S)
        ch = True
        while ch:
            ch = False
            for (a, b) in chords:
                if start < b and start + S > a:
                    start = b
                    ch = True
        if start > g or start + S > V:
            okM1 = False
            break
        prev = start + S
    print("M1 core-level (length s) on the certificate line feasible (must be True):", okM1)
    if not okM1:
        fails.append("M1")
    T0 = Ts12[0]
    Ts12m = [Sq(T0.x, T0.y + Fr(1, 50), T0.c, T0.sn, "T0'"), Ts12[1]]
    okM2 = apl_cert.find_certificate(toks12, Ts12m, axis, t0) is None
    print("M2 T0 raised by 1/50: certificate line feasible (must be True):", okM2)
    if not okM2:
        fails.append("M2")
    e1m = list(e1)
    q5 = e1m[5]
    e1m[5] = Sq(q5.x, q5.y - Fr(1, 100), q5.c, q5.sn, "E5'")
    okM3 = not packing_ok(e1m)[0]
    print("M3 E1 with E5 moved down by 1/100 fails the packing check (must be True):", okM3)
    if not okM3:
        fails.append("M3")
    print("ATC CONTROLS PASS" if not fails else "ATC CONTROLS FAIL %s" % fails)


if __name__ == "__main__":
    main()
