"""Search summary per violation class (FLOAT): best L, margin over U and V, #valid chains, #chains within 1e-4 and 1e-3
of the best, #distinct seed levels among those (convergence evidence).  Output runs/search_table.json/.md"""
import json, sys, glob
from collections import defaultdict
U = 4.675530093604550951634
V = 11689 / 2500


def main():
    files = sorted(glob.glob('../runs/camp*.jsonl'))
    by = defaultdict(list)
    for fn in files:
        for l in open(fn):
            r = json.loads(l)
            if r.get('kind') == 'spec_done' or 'cls' not in r:
                continue
            key = '%s:%s' % (r['cls'], ':'.join('%g' % p for p in r['P']))
            by[key].append((r.get('L'), r.get('seed', r.get('kind', '?')), fn.split('/')[-1], r.get('tau_sorted', [])[:9]))
    rows = []
    for k, rs in sorted(by.items()):
        val = [x for x in rs if x[0] is not None]
        if not val:
            rows.append(dict(cls=k, chains=len(rs), valid=0))
            continue
        val.sort(key=lambda x: x[0])
        b = val[0][0]
        near4 = [x for x in val if x[0] <= b + 1e-4]
        near3 = [x for x in val if x[0] <= b + 1e-3]
        lv = set(str(x[1])[:18] for x in near3)
        rows.append(dict(cls=k, chains=len(rs), valid=len(val), best=b, margin_U=b - U, margin_V=b - V,
                         within1e4=len(near4), within1e3=len(near3), seedlevels1e3=len(lv),
                         best_seed=str(val[0][1]), best_file=val[0][2], best_tilts=val[0][3]))
    json.dump(rows, open('../runs/search_table.json', 'w'), indent=1)
    md = ['| class | chains (valid) | best L | margin over U | margin over V | #within 1e-4 / 1e-3 | seed families within 1e-3 | best tilts (top 9) |',
          '|---|---|---|---|---|---|---|---|']
    for r in rows:
        if r.get('valid'):
            md.append('| %s | %d (%d) | %.7f | %.5f | %.5f | %d / %d | %d | %s |' % (
                r['cls'], r['chains'], r['valid'], r['best'], r['margin_U'], r['margin_V'], r['within1e4'],
                r['within1e3'], r['seedlevels1e3'], r['best_tilts']))
        else:
            md.append('| %s | %d (0) | - | - | - | - | - | - |' % (r['cls'], r['chains']))
    open('../runs/search_table.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
