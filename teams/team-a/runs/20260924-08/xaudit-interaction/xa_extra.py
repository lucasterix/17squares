"""xa_extra.py -- auditor's EXTENSION (not a claim of the worker): the three round-1 exact relaxation witnesses
of c14-shards/const-1 that are not among the 23 of ATC-CUTS:
  wit_12_0102-0102_mm.json        (si 12, decoupled pair; named in the worker's BRIEF)
  wit_12_0001-0002-0102_pmp.json  (si 12, decoupled triple; named in the worker's BRIEF)
  wit_15_c_0x02-1x02_pp.json      (si 15 = holes (0,1),(2,2), coupled pair)
Same pipeline as xa_cuts.py: own parse, parse validation against the witness's recorded rows, own grid
search for ATC(a) (T-only range form, Fix) violations with re-checked counting certificates, and a TS2 scan
(range form, 64-line grids) with exact margins.  Own code; Fractions only.
Usage: /opt/homebrew/bin/python3 xa_extra.py
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_cuts as C  # noqa: E402
from xa_geom import V, S, chord  # noqa: E402

C.CONST_H[15] = {(0, 1), (2, 2)}
FILES = ["wit_12_0102-0102_mm.json", "wit_12_0001-0002-0102_pmp.json", "wit_15_c_0x02-1x02_pp.json"]
DIR = os.path.join(C.RUNS, "20260923-01", "c14-shards", "const-1")


def ts2_scan(tokens, Ts, n=64):
    best = None
    for lab, box in tokens.items():
        (P0, P1), (Q0, Q1) = box
        for axis in ('v', 'h'):
            lo, hi = (P1, P0 + S) if axis == 'v' else (Q1, Q0 + S)
            if not lo < hi:
                continue
            below, above = (Q0 + S, Q1) if axis == 'v' else (P0 + S, P1)
            lines = [lo + (hi - lo) * Fr(r, n) for r in range(1, n)]
            ch = [[chord(T, axis, t) for t in lines] for T in Ts]
            for i in range(len(Ts)):
                for j in range(len(Ts)):
                    if i == j:
                        continue
                    for a, t in enumerate(lines):
                        cA = ch[i][a]
                        if cA is None or not cA[0] < below:
                            continue
                        for b, tp in enumerate(lines):
                            cB = ch[j][b]
                            if cB is None or not cB[1] > above:
                                continue
                            mg = cB[0] - cA[1] - 1 + abs(t - tp) / 63
                            if best is None or mg < best[0]:
                                best = (mg, lab, axis, i, j, t, tp)
    return best


def main():
    for fn in FILES:
        r = C.parse_witness(os.path.join(DIR, fn))
        msgs, ntc = C.validate(r)
        nb, deep = 0, None
        for axis in ('v', 'h'):
            for k in range(1, 997):
                t = V * Fr(k, 997)
                res = C.decide_line(r['tokens'], r['T'], axis, t)
                if res is None:
                    continue
                nb += 1
                if res[0] == 'count':
                    dfc = C.check_count_cert(r['tokens'], r['T'], axis, t, res[1], res[2], res[3])
                    if deep is None or dfc > deep[0]:
                        deep = (dfc, axis, t, res[3], res[1], res[2])
        ts = ts2_scan(r['tokens'], r['T'])
        print("%s: parse validation %s (tc options %d); ATC(a) violated on %d of 1992 lines" % (
            fn, "ok" if not msgs else msgs[:3], ntc, nb))
        if deep:
            print("   deepest certificate: axis %s t = %s run %s component [%.6f, %.6f] deficit %.6f" % (
                deep[1], deep[2], deep[3], float(deep[4]), float(deep[5]), float(deep[0])))
        if ts:
            print("   TS2 min margin %.6f (token %s axis %s T%d below T%d above, lines %.6f %.6f)%s" % (
                float(ts[0]), ts[1], ts[2], ts[3], ts[4], float(ts[5]), float(ts[6]),
                "  -> TS2 CUT" if ts[0] < 0 else ""))
        else:
            print("   TS2 never applicable on the grid")


if __name__ == "__main__":
    main()
