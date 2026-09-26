"""aggregate calibration runs -> calib/calibration.json (+ print). Wilson 95% intervals."""
import json, glob, math, collections, os
C = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C'
REC = {11: 3.87708359002281, 17: 4.675530093604550951634, 18: 4.82287565553229, 19: 4.88561808316412}


def wilson(h, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = h / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - w), min(1.0, c + w))


out = {}
for f in sorted(glob.glob(C + '/runs/*.jsonl')):
    tag = os.path.basename(f).rsplit('_w', 1)[0]
    if f.endswith('_path.jsonl') or tag.startswith('alerttest') or tag.startswith('test'):
        continue
    R = []
    for line in open(f):
        try:
            R.append(json.loads(line))
        except Exception:
            pass
    if not R:
        continue
    d = out.setdefault(tag, dict(chains=0, hits=0, cpu=0.0, errors=0, by_mode=collections.Counter(), hit_by_mode=collections.Counter(),
                                 by_engine=collections.Counter(), hit_by_engine=collections.Counter(), cpu_by_engine=collections.Counter(), endpoints=collections.Counter()))
    for r in R:
        d['n'] = r['n']
        d['chains'] += 1
        d['cpu'] += r.get('cpu', 0.0)
        d['errors'] += 1 if 'err' in r else 0
        eng = r.get('engine', 'v1')
        d['by_mode'][r['mode']] += 1
        d['by_engine'][eng] += 1
        d['cpu_by_engine'][eng] += r.get('cpu', 0.0)
        if r.get('hit'):
            d['hits'] += 1
            d['hit_by_mode'][r['mode']] += 1
            d['hit_by_engine'][eng] += 1
        d['endpoints'][round(r.get('Lpol', r.get('Lsq', 0.0)), 6)] += 1
res = {}
for tag, d in out.items():
    lo, hi = wilson(d['hits'], d['chains'])
    res[tag] = dict(n=d['n'], record=REC.get(d['n']), chains=d['chains'], hits=d['hits'], p=d['hits'] / d['chains'], p95=[lo, hi],
                    cpu_per_chain_s=d['cpu'] / d['chains'], cpu_per_hit_s=(d['cpu'] / d['hits']) if d['hits'] else None, cpu_total_s=d['cpu'],
                    errors=d['errors'], by_mode={m: [d['hit_by_mode'][m], d['by_mode'][m]] for m in d['by_mode']},
                    by_engine={e: dict(hits=d['hit_by_engine'][e], chains=d['by_engine'][e], cpu_per_hit_s=(d['cpu_by_engine'][e] / d['hit_by_engine'][e]) if d['hit_by_engine'][e] else None) for e in d['by_engine']},
                    lowest_endpoints=sorted(d['endpoints'].items())[:8])
    print('%-8s n=%2d chains %4d hits %4d p=%.3f [%.3f,%.3f] cpu/chain %.1fs cpu/hit %s modes %s' % (
        tag, d['n'], d['chains'], d['hits'], d['hits'] / d['chains'], lo, hi, d['cpu'] / d['chains'],
        ('%.0fs' % (d['cpu'] / d['hits'])) if d['hits'] else '-', res[tag]['by_mode']))
json.dump(res, open(C + '/calib/calibration.json', 'w'), indent=1)
