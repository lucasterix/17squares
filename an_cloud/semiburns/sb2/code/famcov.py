"""FLOAT: which sb1 family members lie in the certified pocket chart C (uses sb1's gauge.py read-only)."""
import sys, json, math
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code')
import numpy as np
import gauge as G
T = 4.675530093604551
fam = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/data/family.json'))
rp = float(sys.argv[1]); ra = math.radians(float(sys.argv[2])); b0 = math.radians(float(sys.argv[3])); b1 = math.radians(float(sys.argv[4]))
spec = G.pocket_spec(s14=(-0.15, 0.05), s4=(-0.26, 0.05), s16=(-0.08, 0.05), beta=(b0, b1))
bins = {}
for m in fam:
    lam = G.gauge(np.array(m['P']), m['L'], spec, rp, ra)[0]
    d = m['L'] - T
    key = '<0.0025' if d < 0.0025 else '<0.005' if d < 0.005 else '<0.01' if d < 0.01 else '<0.03' if d < 0.03 else '>=0.03'
    a, b = bins.get(key, (0, 0)); bins[key] = (a + int(lam <= 1), b + 1)
print(json.dumps({'rp': rp, 'ra_deg': sys.argv[2], 'beta_deg': sys.argv[3:5], 'inside/total by L-T': bins}))
