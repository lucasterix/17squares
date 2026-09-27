"""Second pass: subdivide failed tiles of a first-pass certificate file into 4 sub-tiles (half size) with window w1;
sub-tiles that still fail are retried with window w2 (same size).  Appends records to the output file."""
import sys, json, time
from fractions import Fraction as F
import loc
from testloc import refvec
from explore import box_at
from prod import run_tile, ser
src, out = sys.argv[1], sys.argv[2]
w1 = F(sys.argv[3]); w2 = F(sys.argv[4])
sel = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None   # list of [dth, dp7] strings to subdivide
only_semi = True
ref = refvec()
fails = []
for l in open(src):
    r = json.loads(l)
    ok = r['empty'] or (r['core'] is not None and F(r['core']) < F(3, 100) - F(1, 10**6))
    if not ok and (sel is None or [r['tile'][0], r['tile'][1]] in sel): fails.append(r)
print('failed tiles', len(fails), flush=True)
fo = open(out, 'a'); t0 = time.time()
RHO = F(171887, 100000)   # 0.03 rad in degrees, rounded down (1.71887338...)
for r in fails:
    dth, dp7, a = [F(x) for x in r['tile']]
    for sth in (-1, 1):
        for sp7 in (-1, 1):
            cth, cp7 = dth + sth*a/2, dp7 + sp7*a/2
            for w in (w1, w2):
                # skip sub-tiles outside the SEMI ball (checked exactly by the checker; here a conservative filter)
                if abs(cth) + a/2 + 2*w > RHO - F(1, 1000) or abs(cp7) + a/2 > RHO - F(1, 1000):
                    continue
                lo, hi = box_at(cth, cp7, a/2, a/2, w)
                t1 = time.time()
                res = run_tile(lo, hi, ref)
                fo.write(json.dumps(ser(res, lo, hi, [str(cth), str(cp7), str(a/2)], w)) + '\n'); fo.flush()
                st = 'EMPTY' if res['empty'] else '%.5f' % float(res['core'])
                print('sub', str(cth), str(cp7), 'w', str(w), 'core', st, '%.0f s' % (time.time() - t1), flush=True)
                if res['empty'] or float(res['core']) < 0.03 - 1e-6:
                    break
print('TOTAL %.0f s' % (time.time() - t0), flush=True)
