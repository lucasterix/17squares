"""xa_controls.py -- auditor's own controls for Lemma ATC, ATC(a), TS2 and the TP box refutation.

Own code (non-author); only xa_* modules are imported.  Exact Fractions.  Grid samples here are CONSISTENCY
checks of implementations (every actual packing satisfies Lemma ATC by proof), not proofs.

 (E1) E1 at V (Team B exact rational packing, bytes pinned to 49d4f23): exact packing check, exact tilt
      classification (k = #tilts > 1/64), ATC(a) with ACTUAL anchors on a line grid (obstacles = all squares
      that are not near-axis), TS2 with actual anchors on a line grid (count of applicable instances, minimum
      margin; must be >= 0).
 (X)  The nine actual 16-square cross-pair packings (si 20, T in 0101 and 0202): exact packing check; the 14
      A squares must satisfy Fix for a bijection onto the occupied si-20 cells; ATC(a) T-only range form (Fix
      ranges) on a line grid must never be violated; each T centre lies in its own typing box (auditor's W14)
      and its point box is refuted on NONE of the 328 TP lines; the actual pair is compatible.
 (M)  Mutation: on the worker's si-12 certificate line, core-level chords (length s instead of 1) are
      feasible, i.e. the unit chord is the operative datum.
Usage: /opt/homebrew/bin/python3 xa_controls.py  -> XA CONTROLS PASS / FAIL
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xa_geom import V, S, D, EPS, Square, chord, separated, inside_container  # noqa: E402
import xa_tp  # noqa: E402
from xa_w14 import typing_box  # noqa: E402
from xa_cuts import anchor_on, const_tokens, decide_line, free_components, WORKER, RUNS  # noqa: E402

SIN_EPS_LO = EPS - EPS ** 3 / 6       # sin(1/64) >= this
SIN_EPS_HI = EPS                      # sin(1/64) <= this


def tilt_class(q):
    """'near' if unsigned tilt < 1/64, 'tilted' if > 1/64 (exact, via sin t = min(|c|,|a|)), else raise."""
    m = min(abs(q.c), abs(q.a))
    if m < SIN_EPS_LO:
        return 'near'
    if m > SIN_EPS_HI:
        return 'tilted'
    raise ValueError("tilt undecided at the 1/64 threshold")


def packing_ok(sqs):
    if not all(inside_container(q) for q in sqs):
        return False
    return all(separated(sqs[i], sqs[j]) for i in range(len(sqs)) for j in range(i + 1, len(sqs)))


def actual_tokens(sqs):
    """Anchors from the ACTUAL cores: range boxes collapse to the actual core corner."""
    out = {}
    for q in sqs:
        if tilt_class(q) == 'near':
            p0, q0 = q.x - S / 2, q.y - S / 2
            out[q.name] = ((p0, p0), (q0, q0))
    return out


def ts2_actual(sqs, n=40):
    """TS2 with actual anchors: count (token, T, T') instances applicable on the grid; min margin."""
    toks = actual_tokens(sqs)
    act, mn = 0, None
    for lab, box in toks.items():
        (p0, _), (q0, _) = box
        others = [q for q in sqs if q.name != lab]
        for axis in ('v', 'h'):
            lo, hi = (p0, p0 + S) if axis == 'v' else (q0, q0 + S)
            below, above = ((q0 + S, q0) if axis == 'v' else (p0 + S, p0))
            lines = [lo + (hi - lo) * Fr(r, n) for r in range(1, n)]
            ch = {q.name: [chord(q, axis, t) for t in lines] for q in others}
            for A in others:
                for B in others:
                    if A is B:
                        continue
                    best = None
                    for i, t in enumerate(lines):
                        cA = ch[A.name][i]
                        if cA is None or not cA[0] < below:
                            continue
                        for j, tp in enumerate(lines):
                            cB = ch[B.name][j]
                            if cB is None or not cB[1] > above:
                                continue
                            mg = cB[0] - cA[1] - 1 + abs(t - tp) / 63
                            best = mg if best is None or mg < best else best
                    if best is not None:
                        act += 1
                        mn = best if mn is None or best < mn else mn
    return act, mn


def grid_violations(tokens, obstacles, n):
    bad = 0
    for axis in ('v', 'h'):
        for r in range(1, n):
            if decide_line(tokens, obstacles, axis, V * Fr(r, n)) is not None:
                bad += 1
    return bad


def load_cross(f):
    w = json.load(open(f))
    T = [Square.from_half_tan(Fr(x), Fr(y), Fr(w['m'][i]), w['signs'][i], "T%d" % i)
         for i, (x, y) in enumerate(w['T'])]
    A = []
    if 'cores' in w:
        for lab, (x, y) in sorted(w['cores'].items()):
            A.append(Square(Fr(x), Fr(y), 1, 0, "A" + lab))
    else:
        for lab, v in sorted(w['A'].items()):
            m = Fr(v[2])
            A.append(Square.from_half_tan(Fr(v[0]), Fr(v[1]), abs(m), 1 if m >= 0 else -1, "A" + lab))
    return w, T, A


def main():
    fails = []
    # ---------------- E1 at V
    e = json.load(open(os.path.join(WORKER, "inputs", "e1_rational_at_V.49d4f23.json")))
    assert Fr(e['L']) == V
    e1 = [Square(Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin']), "E%d" % i) for i, q in enumerate(e['squares'])]
    ok = packing_ok(e1)
    cls = [tilt_class(q) for q in e1]
    k = cls.count('tilted')
    print("E1@V: 17 squares, exact packing %s, k = #tilts > 1/64 = %d" % (ok, k))
    if not ok or len(e1) != 17 or k != 7:
        fails.append("E1 basic")
    toks = actual_tokens(e1)
    obst = [q for q in e1 if tilt_class(q) == 'tilted']
    bad = grid_violations(toks, obst, 499)
    print("E1@V ATC(a) actual anchors, 996 lines: violations %d (must be 0)" % bad)
    if bad:
        fails.append("E1 ATC(a)")
    act, mn = ts2_actual(e1)
    print("E1@V TS2 actual anchors (40-line grids): applicable instances %d, min margin %.6f (must be >= 0)" % (
        act, float(mn)))
    if mn < 0:
        fails.append("E1 TS2")
    # ---------------- cross-pair controls
    H20 = {(1, 1), (2, 2)}
    toks20 = const_tokens(H20)
    lines = xa_tp.lines_for(H20)
    files = sorted(glob.glob(os.path.join(RUNS, "20260924-01", "c14-rev5-lemmas", "obstruction", "exact_*.json")) +
                   glob.glob(os.path.join(RUNS, "20260924-01", "adversary-rks1", "pack16", "*.json")))
    for f in files:
        w, T, A = load_cross(f)
        pk = packing_ok(T + A)
        # Fix bijection of the A squares onto the occupied si-20 cells
        cells = []
        for q in A:
            p0, q0 = q.x - S / 2, q.y - S / 2
            c = [(kk, ll) for kk in range(4) for ll in range(4)
                 if kk * S <= p0 <= kk * S + D and ll * S <= q0 <= ll * S + D]
            cells.append(c[0] if len(c) == 1 else None)
        fixok = None not in cells and sorted(cells) == sorted(c for c in
                                                               ((a, b) for a in range(4) for b in range(4)) if c not in H20)
        viol = grid_violations(toks20, T, 199)
        pts = []
        for i, cell in enumerate(w['cells']):
            sh = xa_tp.Shape(Fr(w['m'][i]), w['signs'][i])
            xc = (0, cell[1]) if cell in ('0101', '0202') else None
            Z = typing_box(H20, sh.f, (0, cell[1]), (0, cell[3]))
            z = (T[i].x, T[i].y)
            inZ = Z[0][0] <= z[0] <= Z[0][1] and Z[1][0] <= z[1] <= Z[1][1]
            pb = (z[0], z[0], z[1], z[1])
            ref = xa_tp.refuted(sh, pb, lines)
            pts.append((cell, inZ, ref, sh, pb))
        pair = xa_tp.compatible(pts[0][3], pts[0][4], pts[1][3], pts[1][4])
        good = pk and fixok and viol == 0 and all((not r) for (_, _, r, _, _) in pts) and pair
        print("cross %-26s packing %s Fix-bijection %s ATC(a)-range viol %d  T in typing box %s  point refuted %s  pair ok %s" % (
            os.path.basename(f), pk, fixok, viol, [p[1] for p in pts], [p[2] for p in pts], pair))
        if not good:
            fails.append(os.path.basename(f))
    # ---------------- mutation M: core-level chords on the worker's si-12 certificate line
    cert = json.load(open(os.path.join(WORKER, "out", "apl_certs.json")))[0]
    assert cert['witness'].endswith("wit_12_c_0102-0102_mm.json")
    wv = json.load(open(os.path.join(RUNS, cert['witness'])))
    xs = [Fr(x) for x in wv['centres']]
    Ts = [Square.from_half_tan(xs[2 * i], xs[2 * i + 1], Fr(wv['m'][i]), wv['signs'][i]) for i in range(2)]
    t0, axis = Fr(cert['certificate']['t0']), cert['certificate']['axis']
    toks12 = const_tokens({(0, 1), (1, 2)})
    assert decide_line(toks12, Ts, axis, t0) is not None
    chords = [c for c in (chord(T, axis, t0) for T in Ts) if c is not None]
    G = sorted(g for g in (anchor_on(b, axis, t0) for b in toks12.values()) if g is not None)
    prev, feas = Fr(0), True
    for (g, h) in G:                     # greedy with length s
        st = max(prev, h - S)
        moved = True
        while moved:
            moved = False
            for (a, b) in chords:
                if st < b and st + S > a:
                    st, moved = b, True
        if st > g or st + S > V:
            feas = False
            break
        prev = st + S
    print("M: si-12 certificate line with core-level chords (length s): feasible = %s (expected True)" % feas)
    if not feas:
        fails.append("M")
    print("XA CONTROLS PASS" if not fails else "XA CONTROLS FAIL %s" % fails)


if __name__ == "__main__":
    main()
