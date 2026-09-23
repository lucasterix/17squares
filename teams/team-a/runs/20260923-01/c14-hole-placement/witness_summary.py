"""Re-check every witness file (witness_*.json) exactly with witness_check.py and map it to its D4
orbit of constant hole patterns.  Prints one line per witness and a coverage summary.
usage: python3 witness_summary.py"""
import glob, json, io, contextlib
import witness_check as WC
import bga_kernel as K
from fractions import Fraction as Fr
T31 = K.tan_hi_deg(Fr(31, 10)); T1381 = K.tan_hi_deg(Fr(1381, 100)); T28 = K.tan_hi_deg(28)
import holes_classify as HC
reps = [r for r in json.load(open('holes_classify.json'))['representatives'] if r['type'] == 'C']
def orbit_key(holes):
    return HC.canon([(tuple(holes[0]),), (tuple(holes[1]),)])
rep_keys = {orbit_key([r['supports'][0][0], r['supports'][1][0]]): r for r in reps}
covered = {}
for f in sorted(glob.glob('witness_*.json')):
    if f.startswith('witness_check') or f.startswith('witness_summary'):
        continue
    W = json.load(open(f))
    if 'squares' not in W:
        continue
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = WC.main(f)
    tans = sorted(WC.tilt_info((Fr(q['x']), Fr(q['y']), Fr(q['cos']), Fr(q['sin']))) for q in W['squares'])
    map_clear = tans[1] > T31 and tans[2] > T1381      # no C14-MAP row (tau <= 3.1, T15 <= 13.81) applies
    tmax28 = tans[2] > T28
    key = orbit_key(W['holes'])
    rep = rep_keys[key]
    ok = r['LEVEL_P0_R3_LAB'] and map_clear and tmax28
    print(f"{f:34s} holes {W['holes']} orbit {rep['supports'][0][0]},{rep['supports'][1][0]} {rep['cls']:5s} {rep['rel']:13s} "
          f"tilts {r['P0']['tilts_deg']} MAPclear {map_clear} tmax>28 {tmax28} A+L {ok} R1 {r['R1']['ok']} LP {r['LP']['ok']}")
    if ok:
        covered[key] = f
missing = [(r['supports'][0][0], r['supports'][1][0], r['cls'], r['rel']) for k, r in rep_keys.items() if k not in covered]
print('constant orbits with an exact level-A+L witness:', len(covered), 'of', len(rep_keys))
print('orbits without witness:', missing)
print('WITNESS_SUMMARY', len(covered), 'of', len(rep_keys))
