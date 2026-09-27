"""Classify the FLOAT near misses of the uncovered variants (runs/near_miss.json) -> runs/near_miss_summary.json/.txt.
Categories (best embedding over the five types, relaxed search):
  DEGEN  : all windows and the T1 domain satisfied, every cell margin >= -1e-9 but some |margin| <= 1e-9
           (the basin sits on the boundary of the open cell: degenerate link, margin 0 to float precision)
  T1     : cells and windows fine, T1 hub/tilt outside every certified domain (distance in deg)
  WINDOW : a relative/frame angle exceeds the window (excess in deg)
  CELL   : a cell margin clearly negative (< -1e-9)
  NONE   : no relaxed embedding into any type."""
import json, collections
ME = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact'
d = json.load(open(ME + '/runs/near_miss.json'))
out = []
cnt = collections.Counter()
for r in d['records']:
    if not r['best']:
        cat, b = 'NONE', None
    else:
        b = r['best'][0]
        eps = 1e-9
        if b['T2'] <= 0 or b['T3'] <= 0:
            cat = 'WINDOW'
        elif b['T4'] < -eps:
            cat = 'CELL'
        elif b['T1'] <= 0:
            cat = 'T1'
        elif b['T4'] > 1e-6:
            cat = 'INSIDE?'      # would contradict the strict scan; must not occur
        else:
            cat = 'DEGEN'
    cnt[cat] += 1
    out.append(dict(level=r['level'], id0=r['id0'], category=cat, type=b['type'] if b else None,
                    domain=b['domain'] if b else None, T1=b['T1'] if b else None, T2=b['T2'] if b else None,
                    T3=b['T3'] if b else None, T4=b['T4'] if b else None, bad_links=b['bad_links'] if b else None,
                    t1=b['t1'] if b else None))
json.dump(dict(counts=cnt, records=out), open(ME + '/runs/near_miss_summary.json', 'w'), indent=1)
lines = ['%s %-16s %-6s %-8s T1 %s T2 %s T3 %s T4 %s bad %s t1 %s' % (
    o['level'], o['id0'][:16], o['category'], o['type'], None if o['T1'] is None else '%.3f' % o['T1'],
    None if o['T2'] is None else '%.3f' % o['T2'], None if o['T3'] is None else '%.3f' % o['T3'],
    None if o['T4'] is None else '%.4f' % o['T4'], sorted(o['bad_links']) if o['bad_links'] else [], o['t1']) for o in out]
open(ME + '/runs/near_miss_summary.txt', 'w').write('\n'.join(lines) + '\n' + str(dict(cnt)) + '\n')
print(dict(cnt))
print('\n'.join(lines))
