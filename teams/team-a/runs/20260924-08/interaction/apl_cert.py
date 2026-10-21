"""apl_cert.py -- exact certificates that named relaxation witnesses violate Lemma ATC(a) (anchored line
packing, T-only range form), with an independent counting verifier.

Own code (worker `interaction`, Team A run 20260924-08).  Fractions only; the line grid only PROPOSES lines.

Certificate (one line l of direction 'v' or 'h', rational coordinate t0, strictly inside the guaranteed strip
of every token it uses):
  * the open T chords on l (recomputed with BOTH chord routines of tslib, which must agree);
  * a free component [f, e] of [0, V] minus the open T chords (f = 0 or the top of a T chord; e = V or the
    bottom of a T chord);
  * a run of r >= 1 consecutive tokens (in the order of their guaranteed core intervals G = [g, h]) all of
    whose G lie inside [f, e] (then their unit chords lie in [f, e]: a closed interval containing G whose
    interior misses every open T chord lies in the closure of the component containing G);
  * the arithmetic contradiction  B + r > e  or  B + (r-1) > g_last,  where B = max(f, h_first - 1) is a
    lower bound for the start of the first of the r unit chords.
Checking a certificate needs only the chords on l, the token ranges and additions.

Usage:  /opt/homebrew/bin/python3 apl_cert.py   -> per-witness lines, APL CERT SUMMARY, out/apl_certs.json
"""
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tslib import V, Sq, chord, chord_vertex, strips_for_token, token_ranges  # noqa: E402
from ts_witnesses import witness_files, tokens_for, load_T, is_moving, RUNS  # noqa: E402

C13_WH = os.path.join(RUNS, "20260923-01", "c13-residual", "witness_H_levelA.json")


def guaranteed(token_list, axis, t0):
    out = []
    for (lab, px, qy) in token_list:
        for (ax, (lo, hi), thr) in strips_for_token(px, qy):
            if ax == axis and lo < t0 < hi:
                below_thr, above_thr = thr
                out.append((above_thr, below_thr, lab))      # G = [g, h] = [above_thr, below_thr]
    out.sort()
    return out


def components(chords):
    """Closed free components of [0,V] minus the union of the open chords."""
    ev = sorted(chords)
    comps = []
    cur = Fr(0)
    for (a, b) in ev:
        if a > cur:
            comps.append((cur, min(a, V)))
        cur = max(cur, b)
    if cur < V:
        comps.append((cur, V))
    return comps


def find_certificate(token_list, Ts, axis, t0):
    """Return a counting certificate for infeasibility on the line, or None if the line is feasible."""
    ch1 = [chord(T, axis, t0) for T in Ts]
    ch2 = [chord_vertex(T, axis, t0) for T in Ts]
    assert ch1 == ch2, "chord routines disagree"
    chords = [c for c in ch1 if c is not None]
    comps = components(chords)
    G = guaranteed(token_list, axis, t0)
    # each G must lie in one component, otherwise a T chord meets G: single-token certificate
    assign = {}
    for idx, (g, h, lab) in enumerate(G):
        cs = [ci for ci, (f, e) in enumerate(comps) if f <= g and h <= e]
        if not cs:
            return {'type': 'meets_G', 'axis': axis, 't0': t0, 'token': lab, 'G': (g, h), 'chords': chords}
        assign[idx] = cs[0]
    for ci, (f, e) in enumerate(comps):
        members = [idx for idx in range(len(G)) if assign[idx] == ci]
        for a in range(len(members)):
            for b in range(a, len(members)):
                run = members[a:b + 1]
                r = len(run)
                g_last = G[run[-1]][0]
                h_first = G[run[0]][1]
                B = max(f, h_first - 1)
                if B + r > e or B + (r - 1) > g_last:
                    return {'type': 'count', 'axis': axis, 't0': t0, 'component': (f, e),
                            'run': [G[i][2] for i in run], 'G_run': [(G[i][0], G[i][1]) for i in run],
                            'B': B, 'r': r, 'chords': chords}
    return None


def check_certificate(cert, token_list, Ts):
    """Independent check: recompute chords (vertex routine), component, anchors, arithmetic."""
    axis, t0 = cert['axis'], Fr(cert['t0'])
    chords = [c for c in (chord_vertex(T, axis, t0) for T in Ts) if c is not None]
    G = {lab: (g, h) for (g, h, lab) in guaranteed(token_list, axis, t0)}
    if cert['type'] == 'meets_G':
        g, h = G[cert['token']]
        return any(a < h and b > g for (a, b) in chords)       # an open chord meets [g,h]
    f, e = Fr(cert['component'][0]), Fr(cert['component'][1])
    # [f,e] is a component: f is 0 or a chord top, e is V or a chord bottom; no chord meets (f,e)
    assert f == 0 or any(b == f for (a, b) in chords)
    assert e == V or any(a == e for (a, b) in chords)
    assert not any(a < e and b > f for (a, b) in chords)
    run = cert['run']
    for lab in run:
        g, h = G[lab]
        assert f <= g and h <= e
    B = max(f, G[run[0]][1] - 1)
    r = len(run)
    return B + r > e or B + (r - 1) > G[run[-1]][0]


def witness_list():
    out = []
    for f in witness_files():
        w = json.load(open(f))
        out.append((os.path.relpath(f, RUNS), load_T(w), tokens_for(w['si'], is_moving(w))))
    w = json.load(open(C13_WH))
    H = set(tuple(h) for h in w['holes'])
    toks = [('F%dF%d' % (k, l),) + token_ranges(('F', k, 'F', l)) for k in range(4) for l in range(4)
            if (k, l) not in H]
    Ts = [Sq.from_m(Fr(q['x']), Fr(q['y']), Fr(q['tau']), q['sign'], 'T%d' % i)
          for i, q in enumerate(w['squares'])]
    out.append((os.path.relpath(C13_WH, RUNS), Ts, toks))
    return out


def deficit(cert):
    if cert['type'] == 'meets_G':
        return None
    f, e = cert['component']
    B, r = cert['B'], cert['r']
    g_last = cert['G_run'][-1][0]
    return max(B + r - e, B + (r - 1) - g_last)


def jsonable(x):
    if isinstance(x, Fr):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [jsonable(y) for y in x]
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items()}
    return x


def main(n=400):
    certs = []
    ncut = 0
    for (name, Ts, toks) in witness_list():
        best = None
        nbad = 0
        for axis in ('v', 'h'):
            for r in range(1, n):
                t0 = V * Fr(r, n)
                c = find_certificate(toks, Ts, axis, t0)
                if c is None:
                    continue
                nbad += 1
                assert check_certificate(c, toks, Ts), "certificate check failed"
                dfc = deficit(c)
                key = Fr(10) if dfc is None else dfc
                if best is None or key > best[0]:
                    best = (key, c)
        if best is not None:
            ncut += 1
            c = best[1]
            certs.append({'witness': name, 'n_grid_lines_violated': nbad, 'certificate': jsonable(c),
                          'deficit': None if c['type'] == 'meets_G' else str(deficit(c))})
            print("%-72s CUT on %3d grid lines; deepest: %s %s t0=%.6f run=%s deficit=%s" % (
                name, nbad, c['type'], c['axis'], float(c['t0']),
                c.get('run', c.get('token')), "-" if c['type'] == 'meets_G' else "%.6f" % float(deficit(c))))
        else:
            print("%-72s no violation on the grid" % name)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(certs, open(os.path.join(HERE, "out", "apl_certs.json"), "w"), indent=1)
    print("APL CERT SUMMARY: %d of %d witnesses cut; every certificate re-checked independently" % (
        ncut, len(witness_list())))


if __name__ == "__main__":
    main()
