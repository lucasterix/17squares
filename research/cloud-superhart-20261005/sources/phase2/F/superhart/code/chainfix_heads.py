"""List the split nodes of a tbnb run whose coarse-chain LP was affected by the chain-bound bug
(fixed in tbnb.fclass / init_worker, key 'tb'), topmost first.

Affected: status 'split' with width 1/1500 (only the coarse LP ran) and at least one class with a
restricted angle range (k0 > 0 or k1 < NFULL); before the fix the coarse chain of every class ran
to t ~ 0.4997 (theta ~ 53 deg) whatever k0/k1, so angle splits never changed the coarse LP.
Reported per topmost affected node: depth, recorded M - need, descendants, open descendants,
CPU-h spent below.  Read-only; re-evaluate the listed heads with the fixed tbnb.py (e.g. in a copy)
and reset only those that now close (prune_subtree.py RUNDIR ID), largest open subtrees first.
Usage: python3 chainfix_heads.py RUNDIR [max_rows]"""
import sys, os, json, collections

NFULL = 2486


def main():
    rundir = sys.argv[1]; top_n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    nodes, res = {}, {}
    for line in open(os.path.join(rundir, 'events.jsonl')):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            res[e['res']['id']] = e['res']
    kids = collections.defaultdict(list)
    for i, n in nodes.items():
        if n['parent']:
            kids[n['parent']].append(i)

    def affected(i):
        r = res.get(i)
        if not r or r['status'] != 'split' or r.get('width') != '1/1500':
            return False
        return any(c['k0'] > 0 or c['k1'] < NFULL for c in (nodes[i].get('classes') or []))

    aff = set(i for i in res if affected(i))

    def is_top(i):
        p = nodes[i]['parent']
        while p:
            if p in aff:
                return False
            p = nodes[p]['parent']
        return True

    rows = []
    for i in aff:
        if not is_top(i):
            continue
        st = [i]; sub = []
        while st:
            u = st.pop(); sub.append(u); st.extend(kids.get(u, []))
        opn = sum(1 for u in sub if u not in res)
        cpu = sum((res[u].get('secs') or 0) for u in sub[1:] if u in res)
        r = res[i]
        rows.append((opn, cpu, i, nodes[i]['depth'], r['M'] - r['need'], len(sub) - 1))
    rows.sort(key=lambda x: (-x[0], -x[1]))
    print('affected split nodes %d, topmost %d' % (len(aff), len(rows)))
    print('open_desc  cpu_h_below  depth  M-need  desc  id')
    for opn, cpu, i, d, gap, nd in rows[:top_n]:
        print('%9d  %11.2f  %5d  %6.3f  %4d  %s' % (opn, cpu / 3600, d, gap, nd, i))


if __name__ == '__main__':
    main()
