"""cons-infl: benchmark table (floats; discovery statistics only, no inference about s_17).
Usage: python tools/bench_table_v1.py OUT.json ARM=DIR[,DIR...] [ARM=DIR,...]
For each arm: reads DIR/starts.jsonl (runner records: L_repaired, ms, ok) and, if present, DIR/slp.jsonl (post-hoc
SLP of the records below 4.70, tools/slp_post_v1.js) and DIR/pool.json is NOT used (families come from pool_v1).
Bins of the raw runner side (L_repaired, i.e. the dilation-repaired float side of the runner's final state):
  <= U+1e-4 | (U+1e-4, 4.6777] | (4.6777, 4.70] | (4.70, 4.7072] | (4.7072, 4.75] | (4.75, 4.99] | > 4.99
Post-hoc SLP: U-level = L_slp - U_float < 1e-9; F1-level = |L_slp - 4.6776482949651| < 1e-9.
"""
import json, os, statistics, sys

U = 4.675530093604551
BINS = [('<=U+1e-4', lambda x: x <= U + 1e-4), ('(U+1e-4,4.6777]', lambda x: U + 1e-4 < x <= 4.6777), ('(4.6777,4.70]', lambda x: 4.6777 < x <= 4.70),
        ('(4.70,4.7072]', lambda x: 4.70 < x <= 4.7072), ('(4.7072,4.75]', lambda x: 4.7072 < x <= 4.75), ('(4.75,4.99]', lambda x: 4.75 < x <= 4.99), ('>4.99', lambda x: x > 4.99)]


def load(p):
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if os.path.exists(p) else []


def main(out, arms):
    res = {}
    for a in arms:
        name, dirs = a.split('=', 1)
        R, S = [], []
        for d in dirs.split(','):
            R += load(os.path.join(d, 'starts.jsonl')); S += load(os.path.join(d, 'slp.jsonl'))
        Ls = sorted(r['L_repaired'] for r in R if r.get('L_repaired') is not None and r.get('ok', True))
        ms = [r['ms'] for r in R]
        slpL = sorted(s['L_slp'] for s in S)
        uhit = [s for s in S if s['L_slp'] - U < 1e-9]
        f1 = [s for s in S if abs(s['L_slp'] - 4.6776482949651) < 1e-9]
        cpu_h = sum(ms) / 3.6e6
        res[name] = {'dirs': dirs.split(','), 'starts': len(R), 'feasible_final': len(Ls),
                     'ms_per_start_mean': statistics.mean(ms) if ms else None, 'ms_per_start_median': statistics.median(ms) if ms else None,
                     'ms_per_start_max': max(ms) if ms else None, 'cpu_hours': cpu_h,
                     'raw_best': Ls[0] if Ls else None, 'raw_best_minus_Ufloat': (Ls[0] - U) if Ls else None,
                     'raw_quartiles': [Ls[int(q * (len(Ls) - 1))] for q in (0, 0.25, 0.5, 0.75, 1)] if Ls else None,
                     'raw_bins': {b: sum(1 for x in Ls if f(x)) for b, f in BINS},
                     'slp_polished_records': len(S), 'slp_best': slpL[0] if slpL else None,
                     'U_level_after_slp': len(uhit), 'F1_4_6776483_after_slp': len(f1),
                     'U_level_starts': sorted({(s.get('seed'), s.get('start'), s.get('rank')) for s in uhit}, key=str),
                     'U_level_per_cpu_hour': (len(uhit) / cpu_h) if cpu_h else None}
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'tool': 'tools/bench_table_v1.py', 'U_float': U, 'arms': res}, f, indent=1, default=str); f.write('\n')
    hdr = '%-16s %6s %8s %8s %14s %s %6s %6s' % ('arm', 'starts', 'ms/st', 'cpu_h', 'raw_best', 'bins', 'U-lvl', 'F1')
    print(hdr)
    for k, v in res.items():
        print('%-16s %6d %8.0f %8.3f %14.10f %s %6d %6d' % (k, v['starts'], v['ms_per_start_mean'] or 0, v['cpu_hours'], v['raw_best'] or 0, list(v['raw_bins'].values()), v['U_level_after_slp'], v['F1_4_6776483_after_slp']))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
