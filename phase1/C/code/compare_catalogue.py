"""compare blind catalogue (C/catalogue.jsonl + campaign endpoints) with the old (E1-seeded/biased) catalogue
work/probe-structure/basins_all.json.  Light (no optimisation).  Output: calib/catalogue_compare.json + print."""
import json, glob, collections
C = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/C'
OLD = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-structure/basins_all.json'
U = 4.675530093604551
old = sorted(set(round(b['L'], 7) for b in json.load(open(OLD))))
def known(L, tol=3e-7):
    return any(abs(L - o) < tol for o in old)
# endpoint frequencies over all n=17 runs (calibration + campaign), polished values only
freq = collections.Counter(); ch = 0; hits = 0
for f in glob.glob(C + '/runs/*.jsonl'):
    if f.endswith('_path.jsonl'):
        continue
    for line in open(f):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get('n') != 17 or 'alerttest' in f or 'fixtest' in f:
            continue
        ch += 1
        if 'Lpol' in r:
            freq[round(r['Lpol'], 7)] += 1
        elif 'Lsq' in r:
            freq[round(r['Lsq'], 4)] += 1  # unpolished (coarse-dup skipped) endpoints, grouped at 1e-4
cat = [json.loads(l) for l in open(C + '/catalogue.jsonl')]
distinct = collections.Counter(round(e['L'], 7) for e in cat)
rows = []
for L in sorted(set(list(distinct) + [k for k in freq if k < 4.75])):
    rows.append(dict(L=L, catalogue_variants=distinct.get(L, 0), endpoint_count=freq.get(L, 0), in_old_catalogue=known(L)))
below = [r for r in rows if r['L'] < 4.70]
print('n=17 chains counted', ch, '| distinct L<4.75:', len(rows), '| distinct L<4.70:', len(below),
      '| of these in old catalogue:', sum(r['in_old_catalogue'] for r in below), '| old catalogue distinct L<4.70:', sum(1 for o in old if o < 4.70))
for r in below:
    print('  L=%.7f  endpoints %4d  variants %d  %s' % (r['L'], r['endpoint_count'], r['catalogue_variants'], 'known' if r['in_old_catalogue'] else 'NEW (not in old catalogue)'))
json.dump(dict(rows=rows, old_below_470=[o for o in old if o < 4.70]), open(C + '/calib/catalogue_compare.json', 'w'), indent=1)
