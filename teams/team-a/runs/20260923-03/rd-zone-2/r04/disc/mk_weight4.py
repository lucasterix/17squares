"""Discovery helper (run 04): mixlp.py result -> rational D4 weight file (denominators <= 5000).
Any nonnegative D4 weight is admissible; only certificates are evidence."""
import sys, json
from fractions import Fraction as Fr
src, out = sys.argv[1], sys.argv[2]
R = json.load(open(src))
vals = [Fr(max(0.0, v)).limit_denominator(5000) for v in R['x']]
json.dump({'m': R['m'], 'keys': R['keys'], 'orbit_values': [str(v) for v in vals],
           'provenance': f"float mixed-objective LP (r04/disc/mixlp3.py (product-column packing LP, full-quadrant oracle)), groups {R['groups']}, LP {R['lp_value']:.5f}, "
                         f"m_g {[round(v, 5) for v in R['m_g']]}; rationalised to denominators <= 5000; exact normalisation in "
                         f"rdz_cert.load_weight. HEURISTIC origin; only certificates are evidence.",
           'groups': R['groups']}, open(out, 'w'), indent=1)
print('wrote', out)
