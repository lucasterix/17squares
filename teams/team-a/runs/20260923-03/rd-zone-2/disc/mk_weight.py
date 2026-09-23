"""Discovery helper: turn an LP result (float orbit densities) into a rational weight file.
The numbers are a free choice (any nonnegative D4 weight gives a valid budget); only certificates count."""
import sys, json
from fractions import Fraction as Fr
src, idx, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
R = json.load(open(src))[idx]
vals = [Fr(max(0.0, v)).limit_denominator(5000) for v in R['x']]
json.dump({'m': R['m'], 'keys': R['keys'], 'orbit_values': [str(v) for v in vals],
           'provenance': f"float LP column generation (disc/flt_wopt2.py) for tilts <= {R['T']} deg, lp value {R['lp_value']:.5f}; rationalised to denominators <= 5000; exact normalisation in rdz_cert.load_weight. HEURISTIC origin; only certificates are evidence.",
           'T_opt_deg': R['T']}, open(out, 'w'), indent=1)
print('wrote', out, R['m'], R['T'], R['lp_value'])
