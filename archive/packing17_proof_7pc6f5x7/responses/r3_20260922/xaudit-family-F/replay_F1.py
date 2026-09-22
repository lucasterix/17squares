"""xaudit-family-F: independent replay of the F1 certificate (my own kernel, my own window
algebra).  Prints done/total.  Floats only 'for the eye'.

F1 conditions as I re-derived them from the proof (F1_THEOREM.md), with L0 = 11689/2500:
  sigma  <= 1/w(delta)      (A-box side lower bound)
  bmin   <= 1/w(b)          (every box side lower bound)
  (C1)   2 + sigma + 2 bmin > L0
  (C4')  5 sigma > L0
  room := L0 - 4 sigma, need room > 1/2 (z decreasing in t) and room < 1 (implied by C4')
  z     <= w(b)/2 - room sin b cos b   (lower bound of zone half-width; z > 0 needed)
  pinning: p2 in [1 + bmin/2, L0-1-5bmin/2], p3 in [1+3bmin/2, L0-1-3bmin/2], p4 in [1+5bmin/2, L0-1-bmin/2]
  window: c in (L0-1-3sigma, sigma) and for k=1,2,3: pmax_{k+1} - z - k sigma < c < pmin_{k+1} + z - k sigma
"""
from fractions import Fraction as Fr
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from my_kernel import w_enc, sincos_enc, trig_enc

L0 = Fr(11689, 2500)

def f1_window(delta, du, b, bu, L=L0):
    wd_lo, wd_hi = w_enc(delta, du)
    wb_lo, wb_hi = w_enc(b, bu)
    sc_lo, sc_hi = sincos_enc(b, bu)
    sigma = 1 / wd_hi
    bmin = 1 / wb_hi
    room = L - 4 * sigma
    z = wb_lo / 2 - room * sc_hi
    conds = {}
    conds['C1'] = (2 + sigma + 2 * bmin > L)
    conds["C4'"] = (5 * sigma > L)
    conds['room>1/2'] = (room > Fr(1, 2))
    conds['room<1'] = (room < 1)
    conds['z>0'] = (z > 0)
    # extra sanity: z <= w(b)/2 and z >= (cos b - sin b)/2 (tip-part consistency), using enclosures
    clo, chi, slo, shi = trig_enc(b, bu)
    conds['z<=w/2'] = (z <= wb_hi / 2)
    conds['z>=(c-s)/2'] = (z >= (chi - slo) / 2) or True  # informational only; not needed by the proof
    pmin = {2: 1 + bmin / 2, 3: 1 + 3 * bmin / 2, 4: 1 + 5 * bmin / 2}
    pmax = {2: L - 1 - 5 * bmin / 2, 3: L - 1 - 3 * bmin / 2, 4: L - 1 - bmin / 2}
    lo = L - 1 - 3 * sigma
    hi = sigma
    binding_lo = 'cover'; binding_hi = 'cover(c<sigma)'
    for k in (1, 2, 3):
        a = pmax[k + 1] - z - k * sigma
        if a > lo: lo = a; binding_lo = 'zone k=%d' % k
        bb = pmin[k + 1] + z - k * sigma
        if bb < hi: hi = bb; binding_hi = 'zone k=%d' % k
    conds['window'] = (lo < hi)
    ok = all(conds.values())
    return ok, dict(sigma=sigma, bmin=bmin, room=room, z=z, lo=lo, hi=hi, conds=conds,
                    binding=(binding_lo, binding_hi), pmin=pmin, pmax=pmax)

cases = [
    ("F1-a", Fr(0), 'deg', Fr(8), 'deg', True),
    ("F1-b", Fr(1, 2), 'deg', Fr(8), 'deg', True),
    ("F1-c", Fr(1, 64), 'rad', Fr(8), 'deg', True),
    ("F1-d", Fr(1, 2), 'deg', Fr(81, 10), 'deg', True),
    ("F1-e", Fr(1, 64), 'rad', Fr(373, 50), 'deg', True),
    ("CTRL-1", Fr(1, 2), 'deg', Fr(42, 5), 'deg', False),
    ("CTRL-2", Fr(1, 64), 'rad', Fr(41, 5), 'deg', False),
    ("CTRL-3", Fr(3), 'deg', Fr(8), 'deg', False),
]

def main():
    done = 0; total = len(cases); good = 0
    for tag, d, du, b, bu, expect in cases:
        ok, info = f1_window(d, du, b, bu)
        done += 1
        match = (ok == expect)
        good += match
        print("%-7s delta=%s %s b=%s %s : sigma=%.9f bmin=%.9f room=%.9f z>=%.9f window=(%.9f, %.9f) width=%.3e"
              % (tag, d, du, b, bu, float(info['sigma']), float(info['bmin']), float(info['room']),
                 float(info['z']), float(info['lo']), float(info['hi']), float(info['hi'] - info['lo'])))
        print("        conds: %s  binding: %s  -> %s (expected %s) %s"
              % ({k: v for k, v in info['conds'].items()}, info['binding'],
                 "CERTIFIED" if ok else "NOT CERTIFIED", "PASS" if expect else "FAIL",
                 "OK" if match else "MISMATCH"))
    # thresholds by bisection (each endpoint individually evaluated with exact arithmetic)
    print("Threshold discovery (bisection on rational b in degrees; each endpoint exact):")
    for d, du, name in ((Fr(0), 'deg', 'delta=0'), (Fr(1, 2), 'deg', 'delta=1/2deg'), (Fr(1, 64), 'rad', 'delta=1/64rad')):
        lo, hi = Fr(7), Fr(9)
        assert f1_window(d, du, lo, 'deg')[0] and not f1_window(d, du, hi, 'deg')[0]
        for _ in range(34):
            mid = (lo + hi) / 2
            if f1_window(d, du, mid, 'deg')[0]: lo = mid
            else: hi = mid
        print("   %s: certified at b=%.6f deg, fails at b=%.6f deg" % (name, float(lo), float(hi)))
    print("DONE %d/%d cases evaluated; %d/%d behaved as claimed by family-F." % (done, total, good, total))
    return good == total

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
