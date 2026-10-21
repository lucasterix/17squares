"""xa_cuts.py -- auditor's independent replay of ATC-CUTS (claim of worker `interaction`, run 20260924-08).

Own code (non-author).  Fractions only.  Imports only xa_geom / xa_w14 (auditor's code).  Reads as DATA:
the 23 committed C14 witness files, the C13 witness W-H, w14_patterns.json (chains / fixed holes / core
boxes of the moving orbits) and the worker's out/apl_certs.json and out/ts2_cuts.json.

Steps
 1. Parse every witness with my own reading of the producer conventions (T variables first: x_i, y_i;
    coupled core variables follow in sorted key order; frame u = (c, g a), v = (-g a, c)).
 2. VALIDATE the parse against the witness's own relaxation rows: T squares in [0,V]^2 (B1); T-T exact
    SAT separation; the recorded 'tt' option; every recorded 'tc' option (decoupled: for the most
    favourable core centre in the verifier's core box; coupled: at the stored core centre), and for coupled
    witnesses exact SAT separation of every T square from every closed core square of side s.
 3. Token lists: constant H -> Fix for all occupied cells; moving -> my own derivation from the chains
    (Lemma M: slider in band j of a chain) compared with the file's list.
 4. Replay each of the worker's 24 counting certificates with my own chords/anchors/arithmetic.
 5. Replay the worker's 7 TS2 records and compute the W-H TS2 margin at the lines named in LEMMA_ATC.md.
 6. My own grid search (lines V r / 997 in both directions, a grid different from the worker's) with a
    component-wise exact decision and an emitted counting certificate, re-checked.
Usage: /opt/homebrew/bin/python3 xa_cuts.py   -> per-witness lines and XA CUTS PASS / FAIL
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xa_geom import V, S, D, Square, chord, separated, separated_from_axis_box, inside_container  # noqa
from xa_w14 import w14_bounds  # noqa: E402

RUN = os.path.dirname(HERE)                 # .../runs/20260924-08
RUNS = os.path.dirname(RUN)                 # .../runs
WORKER = os.path.join(RUN, "interaction")
WDIRS = [os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness"),
         os.path.join(RUNS, "20260923-03", "c14r2-shards", "mov-coupled", "witness"),
         os.path.join(RUNS, "20260923-01", "c14-shards", "const-0", "witness")]
PATTERNS = os.path.join(RUNS, "20260923-01", "c14-struct-decide", "w14_patterns.json")
WH = os.path.join(RUNS, "20260923-01", "c13-residual", "witness_H_levelA.json")
CONST_H = {12: {(0, 1), (1, 2)}, 20: {(1, 1), (2, 2)}}
T63 = Fr(1, 63)


# ------------------------------------------------------------------ tokens and anchors
def fix(k):
    return (k * S, k * S + D)


def band(k):
    return (k * S + D, (k + 1) * S)


def token_box(kind_x, k, kind_y, l):
    return (fix(k) if kind_x == 'F' else band(k)), (fix(l) if kind_y == 'F' else band(l))


def const_tokens(H):
    return {"F%dF%d" % (k, l): token_box('F', k, 'F', l) for k in range(4) for l in range(4) if (k, l) not in H}


def moving_tokens(entry):
    """My own derivation from the chains and fixed holes (Lemma M)."""
    used, toks = set(), []
    for (t, a, b0, b1) in entry['chains']:
        cells = [(c, a) for c in range(b0, b1 + 1)] if t == 'H' else [(a, r) for r in range(b0, b1 + 1)]
        used |= set(cells)
        for j in range(b0, b1):
            toks.append(('S', j, 'F', a) if t == 'H' else ('F', a, 'S', j))
    fh = set(tuple(x) for x in entry['fixed_holes'])
    for k in range(4):
        for l in range(4):
            if (k, l) not in used and (k, l) not in fh:
                toks.append(('F', k, 'F', l))
    assert len(toks) == 14
    file_toks = sorted(tuple(t) for t in entry['tokens'])
    assert sorted(toks) == file_toks, "token list differs from w14_patterns.json"
    return {"%s%d%s%d" % t: token_box(*t) for t in toks}


def anchor_on(tokbox, axis, t):
    """If the line is strictly inside the token's guaranteed strip, return its anchor [g, h]; else None."""
    (P0, P1), (Q0, Q1) = tokbox
    if axis == 'v':
        lo, hi, a0, a1 = P1, P0 + S, Q1, Q0 + S
    else:
        lo, hi, a0, a1 = Q1, Q0 + S, P1, P0 + S
    if lo < t < hi and a0 < a1:
        return (a0, a1)
    return None


# ------------------------------------------------------------------ witness parsing
def parse_witness(path):
    w = json.load(open(path))
    rec = {'path': path, 'name': os.path.relpath(path, RUNS)}
    if 'squares' in w:                                           # C13 W-H
        rec['si'] = 'C13-HOME'
        rec['T'] = [Square.from_half_tan(Fr(q['x']), Fr(q['y']), Fr(q['tau']), q['sign'], "T%d" % i)
                    for i, q in enumerate(w['squares'])]
        rec['tokens'] = const_tokens(set(tuple(h) for h in w['holes']))
        rec['kind'] = 'c13'
        return rec
    si = w['si']
    m = [Fr(x) for x in w['m']]
    sg = w['signs']
    xs = [Fr(x) for x in (w['centres_abs'] if 'centres_abs' in w else w['centres'])]
    N = len(m)
    rec['si'] = si
    rec['T'] = [Square.from_half_tan(xs[2 * i], xs[2 * i + 1], m[i], sg[i], "T%d" % i) for i in range(N)]
    rec['coupled'] = (w.get('mode') == 'coupled') or bool(w.get('coupled'))
    rec['options'] = {k: (v[0] if isinstance(v, list) else v) for k, v in w.get('options', {}).items()}
    cells = w.get('cells') or ["".join(str(x) for x in r) for r in w['regions']]
    rec['moving'] = any('e' in c for c in cells)
    if rec['moving']:
        entry = json.load(open(PATTERNS))[si]
        rec['tokens'] = moving_tokens(entry)
        # verifier's core CENTRE boxes (x_lo, x_hi, y_lo, y_hi), keyed by token index as strings
        rec['coreboxes'] = {k: tuple(Fr(x) for x in v) for k, v in entry['cores'].items()}
        rec['kind'] = 'moving'
    else:
        H = CONST_H[si]
        rec['tokens'] = const_tokens(H)
        occ, P, Q = w14_bounds(H)
        rec['coreboxes'] = {"%d%d" % c: (P[c][0] + S / 2, P[c][1] + S / 2, Q[c][0] + S / 2, Q[c][1] + S / 2)
                            for c in occ}
        rec['kind'] = 'const'
        if rec['coupled']:
            keys = sorted(rec['coreboxes'])
            assert len(xs) == 2 * N + 2 * len(keys), "coupled variable count"
            rec['corecentres'] = {k: (xs[2 * N + 2 * q], xs[2 * N + 2 * q + 1]) for q, k in enumerate(keys)}
    return rec


# ------------------------------------------------------------------ parse validation
def check_tc_option(T, box, opt, centre=None):
    """Recorded TC option for square T against a core with centre box (decoupled) or centre (coupled)."""
    w = T.width()
    K = Fr(1, 2) + S * w / 2
    cands = [centre] if centre is not None else [(box[0], box[2]), (box[0], box[3]), (box[1], box[2]),
                                                  (box[1], box[3])]
    xl, xh = (centre[0], centre[0]) if centre else (box[0], box[1])
    yl, yh = (centre[1], centre[1]) if centre else (box[2], box[3])
    if opt == 'xr':
        return T.x - w / 2 >= xl + S / 2
    if opt == 'xl':
        return xh - S / 2 >= T.x + w / 2
    if opt == 'yu':
        return T.y - w / 2 >= yl + S / 2
    if opt == 'yd':
        return yh - S / 2 >= T.y + w / 2
    n = T.u() if opt[0] == 'u' else T.v()
    vals = [n[0] * (cx - T.x) + n[1] * (cy - T.y) for (cx, cy) in cands]
    return (max(vals) >= K) if opt[1] == '+' else (-min(vals) >= K)


def validate(rec):
    msgs = []
    Ts = rec['T']
    for T in Ts:
        if not inside_container(T):
            msgs.append("T outside [0,V]^2")
    for i in range(len(Ts)):
        for j in range(i + 1, len(Ts)):
            if not separated(Ts[i], Ts[j]):
                msgs.append("T%d,T%d overlap" % (i, j))
    if rec['kind'] == 'c13':
        return msgs, 0
    ntc = 0
    for name, opt in rec['options'].items():
        p = name.split(':')
        if p[0] == 'tc':
            i, key = int(p[1]), p[2]
            cen = rec.get('corecentres', {}).get(key) if rec['coupled'] else None
            if not check_tc_option(Ts[i], rec['coreboxes'][key], opt, cen):
                msgs.append("tc option %s=%s fails" % (name, opt))
            ntc += 1
        elif p[0] == 'tt':
            i, j = int(p[1]), int(p[2])
            o, k, g = int(opt[0]), opt[1], (1 if opt[2] == '+' else -1)
            To, Tt = Ts[o], Ts[j if o == i else i]
            n = To.u() if k == 'u' else To.v()
            need = Fr(1, 2) + (abs(n[0] * Tt.c + n[1] * Tt.a) + abs(-n[0] * Tt.a + n[1] * Tt.c)) / 2
            if not g * (n[0] * (Ts[j].x - Ts[i].x) + n[1] * (Ts[j].y - Ts[i].y)) >= need:
                msgs.append("tt option %s=%s fails" % (name, opt))
    if rec['coupled'] and rec['kind'] == 'const':
        for key, (cx, cy) in rec['corecentres'].items():
            b = rec['coreboxes'][key]
            if not (b[0] <= cx <= b[1] and b[2] <= cy <= b[3]):
                msgs.append("core %s centre outside its W14 box" % key)
            for T in Ts:
                box = (cx - S / 2, cx + S / 2, cy - S / 2, cy + S / 2)
                if not separated_from_axis_box(T, box):
                    msgs.append("T overlaps core %s" % key)
    return msgs, ntc


# ------------------------------------------------------------------ line decision with certificate
def free_components(chords):
    comps, cur = [], Fr(0)
    for (a, b) in sorted(chords):
        if a > cur:
            comps.append((cur, min(a, V)))
        cur = max(cur, b)
    if cur < V:
        comps.append((cur, V))
    return comps


def decide_line(tokens, Ts, axis, t):
    """Exact: returns None if ATC(a) (T-only range form) is satisfiable on the line, else a certificate
    ('meets', label) or ('count', f, e, run-labels, deficit)."""
    chords = [c for c in (chord(T, axis, t) for T in Ts) if c is not None]
    anchors = []
    for lab, box in tokens.items():
        G = anchor_on(box, axis, t)
        if G is not None:
            anchors.append((G[0], G[1], lab))
    anchors.sort()
    comps = free_components(chords)
    home = {}
    for (g, h, lab) in anchors:
        cs = [ci for ci, (f, e) in enumerate(comps) if f <= g and h <= e]
        if not cs:
            return ('meets', lab)
        home.setdefault(cs[0], []).append((g, h, lab))
    best = None
    for ci, lst in home.items():
        f, e = comps[ci]
        for a in range(len(lst)):
            for b in range(a, len(lst)):
                run = lst[a:b + 1]
                r = len(run)
                B = max(f, run[0][1] - 1)
                dfc = max(B + r - e, B + r - 1 - run[-1][0])
                if dfc > 0 and (best is None or dfc > best[4]):
                    best = ('count', f, e, [x[2] for x in run], dfc)
    return best


def check_count_cert(tokens, Ts, axis, t, f, e, run):
    """Independent verification of a count certificate; returns the deficit (>0) or raises."""
    chords = [c for c in (chord(T, axis, t) for T in Ts) if c is not None]
    assert f == 0 or any(b == f for (a, b) in chords), "f is neither 0 nor a chord top"
    assert e == V or any(a == e for (a, b) in chords), "e is neither V nor a chord bottom"
    G = []
    for lab in run:
        g = anchor_on(tokens[lab], axis, t)
        assert g is not None, "line not strictly inside the strip of %s" % lab
        assert f <= g[0] and g[1] <= e, "anchor not in the component"
        G.append(g)
    G.sort()
    r = len(G)
    B = max(f, G[0][1] - 1)
    dfc = max(B + r - e, B + r - 1 - G[-1][0])
    assert dfc > 0, "no violation"
    return dfc


# ------------------------------------------------------------------ main
def main():
    fails = []
    files = []
    for dd in WDIRS:
        files += sorted(glob.glob(os.path.join(dd, "*.json")))
    recs = [parse_witness(f) for f in files] + [parse_witness(WH)]
    print("witnesses parsed: %d (C14: %d, C13 W-H: 1)" % (len(recs), len(files)))
    byname = {r['name']: r for r in recs}
    # 2. validation
    for r in recs:
        msgs, ntc = validate(r)
        tag = "ok" if not msgs else "PARSE-VALIDATION FAIL %s" % msgs[:3]
        if msgs:
            fails.append(("validate", r['name']))
        print("  validate %-66s %s (tc options checked %d)" % (r['name'][-66:], tag, ntc))
    # 4. worker's APL certificates
    certs = json.load(open(os.path.join(WORKER, "out", "apl_certs.json")))
    ncert = 0
    dmin, dmax = None, None
    for c in certs:
        r = byname[c['witness']]
        ce = c['certificate']
        assert ce['type'] == 'count'
        t = Fr(ce['t0'])
        f, e = Fr(ce['component'][0]), Fr(ce['component'][1])
        dfc = check_count_cert(r['tokens'], r['T'], ce['axis'], t, f, e, ce['run'])
        if dfc != Fr(c['deficit']):
            fails.append(("deficit mismatch", c['witness']))
        ncert += 1
        if r['si'] != 'C13-HOME':
            dmin = dfc if dmin is None or dfc < dmin else dmin
            dmax = dfc if dmax is None or dfc > dmax else dmax
    print("worker counting certificates re-verified: %d of %d; C14 deficits in [%.6f, %.6f]" % (
        ncert, len(certs), float(dmin), float(dmax)))
    # 5. TS2 records
    ts2 = json.load(open(os.path.join(WORKER, "out", "ts2_cuts.json")))
    nts = 0
    for c in ts2:
        r = byname[c['witness']]
        R = c['record']
        box = r['tokens'][R['token']]
        t, tp = Fr(R['t']), Fr(R['tp'])
        assert anchor_on(box, R['axis'], t) and anchor_on(box, R['axis'], tp)
        (P0, P1), (Q0, Q1) = box
        below, above = (Q0 + S, Q1) if R['axis'] == 'v' else (P0 + S, P1)
        cT = chord(r['T'][R['i']], R['axis'], t)
        cP = chord(r['T'][R['j']], R['axis'], tp)
        assert cT[0] < below and cP[1] > above, "TS2 hypotheses fail"
        mg = cP[0] - cT[1] - 1 + abs(t - tp) * T63
        assert mg < 0 and mg == Fr(R['margin']), ("TS2 margin", c['witness'], mg)
        nts += 1
    print("worker TS2 records re-verified: %d of %d" % (nts, len(ts2)))
    # W-H TS2 at the lines of LEMMA_ATC.md s.5 (token (0,1), vertical lines near the ends of C_0)
    wh = byname[os.path.relpath(WH, RUNS)]
    box = wh['tokens']['F0F1']
    t1, t2 = D + (S - D) / 64000, S - (S - D) / 64000
    best = None
    for i, A in enumerate(wh['T']):
        for j, B in enumerate(wh['T']):
            if i == j:
                continue
            for (t, tp) in ((t1, t1), (t1, t2), (t2, t1), (t2, t2)):
                cA, cB = chord(A, 'v', t), chord(B, 'v', tp)
                if cA is None or cB is None:
                    continue
                if cA[0] < box[1][0] + S and cB[1] > box[1][1]:
                    mg = cB[0] - cA[1] - 1 + abs(t - tp) * T63
                    if best is None or mg < best[0]:
                        best = (mg, i, j, t, tp)
    print("W-H TS2 (token F0F1, lines d+(s-d)/64000, s-(s-d)/64000): min margin %.6f  (T%d below, T%d above)" % (
        float(best[0]), best[1], best[2]))
    if not best[0] < 0:
        fails.append("W-H TS2")
    # 6. own grid search
    n = 997
    print("own grid search (lines V r/%d, both directions):" % n)
    ncut = 0
    for r in recs:
        nb, deep = 0, None
        for axis in ('v', 'h'):
            for k in range(1, n):
                t = V * Fr(k, n)
                res = decide_line(r['tokens'], r['T'], axis, t)
                if res is None:
                    continue
                nb += 1
                if res[0] == 'count':
                    dfc = check_count_cert(r['tokens'], r['T'], axis, t, res[1], res[2], res[3])
                    if deep is None or dfc > deep[0]:
                        deep = (dfc, axis, t, res[3])
                else:
                    if deep is None:
                        deep = (Fr(0), axis, t, ['meets:' + res[1]])
        if nb:
            ncut += 1
        print("  %-66s violated lines %4d  deepest deficit %s %s" % (
            r['name'][-66:], nb, "-" if deep is None else "%.6f" % float(deep[0]),
            "" if deep is None else "(%s t=%.6f run=%s)" % (deep[1], float(deep[2]), deep[3])))
    print("own grid: %d of %d witnesses cut" % (ncut, len(recs)))
    if ncut != len(recs):
        fails.append("own grid does not cut every witness")
    print("XA CUTS PASS" if not fails else "XA CUTS FAIL %s" % fails)


if __name__ == "__main__":
    main()
