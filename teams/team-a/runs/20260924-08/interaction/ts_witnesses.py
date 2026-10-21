"""ts_witnesses.py -- Lemma TS2-R (rigid token sandwich, range form) against the 23 committed exact C14
relaxation witnesses (the c14r2-merge witness controls).

Own code (worker `interaction`, Team A run 20260924-08).  Reads the witness JSON files as DATA: T centres,
tilts m = tan(t/2) and signs.  The per-T core positions stored in the witnesses are NOT used: Lemma TS2-R
needs only the token ranges (Fix for fixed tokens; Lemma M closed band for sliders; C14-FOUND).

For every witness the smallest exact TS2 margin found on a grid of rational lines is reported.  A negative
margin is an exact violation at the reported rational lines (re-verified with the independent vertex chord
routine).  A nonnegative grid minimum is NOT a proof that TS2 holds (see ts_obstruction.py for proofs).

Usage:  /opt/homebrew/bin/python3 ts_witnesses.py
Output: one line per witness, TS2 WITNESS SUMMARY, and out/ts2_cuts.json (the exact violation records).
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from tslib import Sq, scan_ts2, token_ranges, verify_record  # noqa: E402

RUNS = os.path.dirname(os.path.dirname(HERE))
WDIRS = [os.path.join(RUNS, "20260923-03", "c14r2-shards", "const12", "witness"),
         os.path.join(RUNS, "20260923-03", "c14r2-shards", "mov-coupled", "witness"),
         os.path.join(RUNS, "20260923-01", "c14-shards", "const-0", "witness")]
PATTERNS = os.path.join(RUNS, "20260923-01", "c14-struct-decide", "w14_patterns.json")
CONST_HOLES = {12: [(0, 1), (1, 2)], 20: [(1, 1), (2, 2)]}   # LEDGER.txt orbit table


def tokens_for(si, moving):
    if moving:
        toks = [tuple(t) for t in json.load(open(PATTERNS))[si]['tokens']]
    else:
        H = set(CONST_HOLES[si])
        toks = [('F', k, 'F', l) for k in range(4) for l in range(4) if (k, l) not in H]
    out = []
    for t in toks:
        px, qy = token_ranges(t)
        out.append(("%s%d%s%d" % t, px, qy))
    return out


def load_T(w):
    m, sg = w['m'], w['signs']
    c = w['centres_abs'] if 'centres_abs' in w else w['centres']
    return [Sq.from_m(Fr(c[2 * i]), Fr(c[2 * i + 1]), Fr(m[i]), sg[i], "T%d" % i) for i in range(len(m))]


def witness_files():
    files = []
    for dd in WDIRS:
        files += sorted(glob.glob(os.path.join(dd, "*.json")))
    return files


def is_moving(w):
    cells = w.get('cells') or ["".join(str(x) for x in r) for r in w['regions']]
    return any('e' in str(cl) for cl in cells)


def jfr(x):
    return str(x) if isinstance(x, Fr) else x


def main(n=64):
    files = witness_files()
    ncut = 0
    cuts = []
    for f in files:
        w = json.load(open(f))
        Ts = load_T(w)
        recs = scan_ts2(tokens_for(w['si'], is_moving(w)), Ts, n=n)
        name = os.path.relpath(f, RUNS)
        viol = [r for r in recs if r['kind'] == 'straddle' or r['margin'] < 0]
        if viol:
            r = viol[0]
            ok = verify_record(r, Ts)
            assert ok, ("independent re-verification failed", name, r)
            ncut += 1
            cuts.append({'witness': name, 'si': w['si'], 'cells': w.get('cells') or w.get('regions'),
                         'signs': w['signs'], 'm': w['m'],
                         'record': {k: ([jfr(a) for a in v] if isinstance(v, tuple) else jfr(v))
                                    for k, v in r.items()}})
            print("%-58s si %3d CUT  %s token %s axis %s T%d|T%d lines %.6f %.6f margin %s" % (
                name, w['si'], r['kind'], r['token'], r['axis'], r['i'], r['j'], float(r['t']),
                float(r['tp']), "-" if r['margin'] is None else "%.6f" % float(r['margin'])))
        else:
            best = recs[0] if recs else None
            print("%-58s si %3d not cut on the grid (smallest applicable margin %s)" % (
                name, w['si'], "none (TS2 never applicable on the grid)" if best is None
                else "%.6f" % float(best['margin'])))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(cuts, open(os.path.join(HERE, "out", "ts2_cuts.json"), "w"), indent=1)
    print("TS2 WITNESS SUMMARY: %d of %d witnesses cut exactly (each cut re-verified by chord_vertex)" % (
        ncut, len(files)))


if __name__ == "__main__":
    main()
