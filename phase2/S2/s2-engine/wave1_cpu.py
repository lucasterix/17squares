"""wave-1 CPU estimate for the S2.3 dive estimates (FLOAT planning numbers, no tree-size estimate involved).
cost(config) = R * N * ms_per_dive(profile, L, rule) * overhead(variant); ms_per_dive measured in
results/timing*.json (300 live dives each, CPU time, loaded machine)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
N = 10000
# per-dive overhead factors MEASURED by overhead.py (E1, U-0.002, viol rule, 200 dives; worst-case dummies for
# (b) and (d) that never close); fallback to the assumed values if the file is missing
OVH = {'a': 1.0, 'b': 1.3, 'c': 1.5, 'd': 1.2, 'e': 1.0}
try:
    _m = {r['variant'][0]: r['ms_per_dive'] for r in json.load(open(os.path.join(HERE, 'results', 'variant_overhead.json')))}
    OVH = {k: max(_m[k] / _m['a'], 1.0) for k in OVH}
except Exception:
    pass
VARIANTS = {  # variant -> profiles it applies to (c: 3 radii)
    'a': ['E1', 'Burns', 'cross', 'S007', 'T4'],
    'b': ['E1', 'Burns'],
    'c': ['E1'] * 3,
    'd': ['E1', 'Burns', 'cross', 'S007', 'T4'],
    'e': ['E1', 'Burns', 'cross', 'S007', 'T4'],
}
out = {}
for rule, fn in (('failfirst_viol', 'timing_failfirst_viol.json'), ('failfirst', 'timing.json')):
    T = json.load(open(os.path.join(HERE, 'results', fn)))
    msd = {}
    for r in T:
        if r['box'] != 'fbbt':
            continue
        msd.setdefault(r['profile'], []).append(r['ms_per_dive_cpu'])
    msd = {k: max(v) for k, v in msd.items()}   # worse of the two L values
    def total(R, nL):
        s = 0.0; nconf = 0
        for v, profs in VARIANTS.items():
            for p in profs:
                s += R * N * msd[p] * OVH[v] / 1e3 * nL
                nconf += nL
        s += R * N * msd['Trump11'] / 1e3 * nL   # n=11 calibration, variant (a)
        nconf += nL
        return s / 3600.0, nconf
    h1, c1 = total(1, 2); h5, c5 = total(5, 2); h1b, _ = total(1, 2)
    out[rule] = dict(ms_per_dive=msd, configs_per_L=c1 // 2,
                     cpu_h_2L_R1=h1, cpu_h_2L_R5=h5,
                     cpu_h_plan_4L=h5 + h1b,   # R=5 at U-0.002 and U-1e-4, R=1 at 4.640020 and 4.66
                     note='per-dive overhead factors (measured, results/variant_overhead.json; e floored at 1.0): ' + json.dumps({k: round(v, 2) for k, v in OVH.items()}))
    print(rule, json.dumps(out[rule], indent=None))
json.dump(out, open(os.path.join(HERE, 'results', 'wave1_cpu_estimate.json'), 'w'), indent=1)
