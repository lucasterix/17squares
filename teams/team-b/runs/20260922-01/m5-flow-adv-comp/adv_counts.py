"""Task 1 (counts): independent enumeration (adv_patterns, no pruning) for every (row, m) level
certified by the producer, in two universes:
  'len4' = the producer's J-universe (all runs of 2..4 lines) -> must reproduce the producer's
           pattern and case counts exactly (read from its JSON certificates);
  'geo'  = the exact geometric universe (run span < ell_R(w_delta)) -> the cases that can
           actually arise; must be a subset of 'len4' (checked).
Also writes seeded random samples of cases (from the 'len4' list, i.e. the producer's case
list) for the box-test re-certification:  samples/sample_F1_m{9..12}.json.
Usage: python adv_counts.py            (8 processes; ~10 min)
Output: counts.json + one line per level.
"""
import sys, json, time, random
from pathlib import Path
from multiprocessing import Pool
import adv_kernel as AK
import adv_patterns as AP

HERE = Path(__file__).resolve().parent
PROD = AK.PRODUCER
SAMPLE_N = 2500
SEED = 20260923


def producer_counts(row, m):
    """patterns_total and total cases from the producer's JSON files for this level."""
    if m == 6:
        d = json.loads((PROD / ('certificate_m6_%s.json' % row)).read_text(encoding='utf-8'))[0]
        return d['patterns'], d['cases'], 'certificate_m6_%s.json (no pin filter; cases = line-count vectors)' % row
    if row == 'F1' and m >= 10:
        pref = 'dense' if m == 10 else 'dense2'
        files = sorted(PROD.glob('%s_F1_m%d_c*of*.json' % (pref, m)))
    else:
        files = sorted(PROD.glob('shave_%s_m%d.json' % (row, m))) + sorted(PROD.glob('shave_%s_m%d_c*of*.json' % (row, m)))
    pt = set(); nc = 0; chunks = []
    for f in files:
        d = json.loads(f.read_text(encoding='utf-8'))
        pt.add(d['patterns_total']); nc += d['cases_in_chunk']; chunks.append(tuple(d['chunk']))
    nch = {c[1] for c in chunks}
    assert len(pt) == 1 and len(nch) == 1 and sorted(c[0] for c in chunks) == list(range(nch.pop())), (row, m, files)
    return pt.pop(), nc, '%d files' % len(files)


def job(args):
    row, m = args
    t0 = time.time()
    K = AK.row_constants(row)
    assert K['ok']
    out = {'row': row, 'm': m}
    if m == 6:
        L4 = AP.enumerate_cases(K, m, use_pin=False, keep=True, mode='len4')
        # producer's m=6 'cases' are distinct line-count vectors per pattern
        lc = set()
        for key, a in L4['cases']:
            n = [0] * 8
            for k, v in enumerate(a):
                n[k] += v; n[k + 1] += v
            lc.add((key, tuple(n)))
        out['len4_patterns'] = len(L4['patterns']); out['len4_cases'] = len(lc)
        G = AP.enumerate_cases(K, m, use_pin=False, keep=True, mode='geo')
    else:
        L4 = AP.enumerate_cases(K, m, use_pin=True, keep=True, mode='len4')
        out['len4_patterns'] = len(L4['patterns']); out['len4_cases'] = L4['ncases']
        G = AP.enumerate_cases(K, m, use_pin=True, keep=True, mode='geo')
    out['geo_patterns'] = len(G['patterns']); out['geo_cases'] = G['ncases']
    s4 = set(L4['cases'])
    out['geo_subset_of_len4'] = all(c in s4 for c in G['cases'])
    out['pin_options'] = [[''.join(AP.fmt(J)) for J in o] for o in L4['pin_options']]
    pp, pc, src = producer_counts(row, m)
    out['producer_patterns'] = pp; out['producer_cases'] = pc; out['producer_source'] = src
    out['match'] = (pp == out['len4_patterns'] and pc == out['len4_cases'])
    if row == 'F1' and m >= 9:
        cases = sorted(L4['cases'])
        rng = random.Random(SEED + m)
        idx = sorted(rng.sample(range(len(cases)), min(SAMPLE_N, len(cases))))
        smp = [{'i': i, 'P': [list(J) for J in cases[i][0][:3]], 'X': [list(J) for J in cases[i][0][3]],
                'a': list(cases[i][1])} for i in idx]
        (HERE / 'samples').mkdir(exist_ok=True)
        (HERE / 'samples' / ('sample_F1_m%d.json' % m)).write_text(
            json.dumps({'row': 'F1', 'm': m, 'seed': SEED + m, 'population': len(cases), 'sample': smp}) + '\n',
            encoding='utf-8', newline='\n')
    out['secs'] = round(time.time() - t0)
    return out


if __name__ == '__main__':
    jobs = [('F1', 12), ('F1', 11), ('F1', 10), ('F1', 9)]
    jobs += [(r, m) for m in (9, 8, 7, 6) for r in AK.ROWS if not (r == 'F1' and m == 9)]
    with Pool(8) as pool:
        res = pool.map(job, jobs, chunksize=1)
    res.sort(key=lambda o: (int(o['row'][1:]), o['m']))
    for o in res:
        print(o['row'], 'm=%d' % o['m'], 'producer %d/%d' % (o['producer_patterns'], o['producer_cases']),
              'mine(len4) %d/%d' % (o['len4_patterns'], o['len4_cases']), 'MATCH' if o['match'] else 'MISMATCH',
              '| geo %d/%d subset %s' % (o['geo_patterns'], o['geo_cases'], o['geo_subset_of_len4']), '%ds' % o['secs'],
              flush=True)
    (HERE / 'counts.json').write_text(json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')
    assert all(o['match'] and o['geo_subset_of_len4'] for o in res)
    print('COUNTS OK: %d levels match the producer exactly; geometric case lists are subsets' % len(res))
