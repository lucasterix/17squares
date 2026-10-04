"""Convert a float discovery solution (explore/*.json) into an exact rational witness.

DISCOVERY-TO-EXACT step only: rounding is arbitrary; nothing here is a proof.
The produced JSON is verified independently by check_witness.py.

usage: python make_witness.py <float_json> <out_json> <L as p/q> <denominator> <tilt-spec>
tilt-spec: comma-separated list of half-angle tangents p/q per square (0 = axis),
           or the keyword E1 (uses the E1 kinds stored in the float json).
"""
import json
import sys
from fractions import Fraction as F


def rot_from_half_tan(t):
    t = F(t)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


E1_TANS = {'A': F(0), 'B': F(37, 79), 'C': F(43, 130)}


def main():
    src, out, Ls, den, spec = sys.argv[1:6]
    d = json.load(open(src))
    L = F(Ls)
    den = int(den)
    if spec == 'E1':
        tans = [E1_TANS[k] for k in d['kinds']]
    else:
        tans = [F(v) for v in spec.split(',')]
        if len(tans) == 1:
            tans = tans * len(d['sq'])
    sqs = []
    for (xf, yf, cf, sf), t in zip(d['sq'], tans):
        c, s = rot_from_half_tan(t)
        # keep the sign convention of the float solution
        if (sf < 0) != (s < 0):
            s = -s
        if (cf < 0) != (c < 0):
            c = -c
        assert abs(float(c) - cf) < 1e-9 and abs(float(s) - sf) < 1e-9, (c, s, cf, sf)
        w = abs(c) + abs(s)
        x = F(round(xf * den), den)
        y = F(round(yf * den), den)
        x = min(max(x, w / 2), L - w / 2)
        y = min(max(y, w / 2), L - w / 2)
        sqs.append({'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s)})
    json.dump({'L': str(L), 'squares': sqs,
               'provenance': 'rounded from %s (float discovery), denominator %d' % (src, den)},
              open(out, 'w'), indent=1)
    print('wrote', out)


if __name__ == '__main__':
    main()
