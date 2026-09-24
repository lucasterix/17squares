"""cons-frame: per-arm statistics of FE runner logs (starts.jsonl). usage: python tools/stats_fe_v1.py DIR [DIR ...]"""
import json, sys, collections
U = 4.675530093604551
LV = {'U': (U, 1e-9), 'L2': (4.6776483, 1e-7), 'L3': (4.6785748, 1e-7), 'L4': (4.6789264, 1e-7), 'L5': (4.6801253, 1e-7)}
def stats(dirs):
    t = collections.Counter(); sides = collections.Counter()
    for d in dirs:
        for l in open(d + '/starts.jsonl'):
            r = json.loads(l)
            t['n'] += 1; t['evals'] += r['evals']; t['fe_overhead'] += r.get('fe_overhead', 0); t['ms'] += r['ms']; t['slp_calls'] += r.get('slp_calls', 0); t['slp_ms'] += r.get('slp_ms', 0)
            if not r['ok']:
                continue
            t['ok'] += 1
            L = r.get('L_slp', r['L_repaired'])
            for k, (v, tol) in LV.items():
                if abs(L - v) <= tol: t[k] += 1
            t['below_470'] += L < 4.70
            t['below_U'] += L < U
            sides[round(L, 6)] += 1
    return dict(t), sides.most_common(12)
if __name__ == '__main__':
    for d in sys.argv[1:]:
        print(d, *stats([d]))
