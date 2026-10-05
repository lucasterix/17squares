"""Größe vollständig abgeschlossener Teilbäume, deren Wurzel geteilt wurde, nach M-need der Wurzel."""
import json, sys, collections, statistics
allsz = []
for d in sys.argv[1:]:
    nodes = {}; res = {}
    for l in open(d + '/events.jsonl'):
        e = json.loads(l)
        if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
        else: res[e['res']['id']] = e['res']
    kids = collections.defaultdict(list)
    for i, n in nodes.items():
        if n.get('parent'): kids[n['parent']].append(i)
    size = {}; closed = {}
    for i in sorted(nodes, key=lambda i: -nodes[i]['depth']):
        st = res.get(i, {}).get('status')
        if st is None: size[i] = 1; closed[i] = False; continue
        if st in ('split', 'cases'):
            size[i] = 1 + sum(size[c] for c in kids[i]); closed[i] = bool(kids[i]) and all(closed[c] for c in kids[i])
        else:
            size[i] = 1; closed[i] = True
    rows = []
    for i in nodes:
        r = res.get(i, {})
        if r.get('status') == 'split' and closed[i] and r.get('M') is not None:
            rows.append((r['M'] - r['need'], size[i], nodes[i]['depth']))
    big = sorted(rows, key=lambda x: -x[1])[:5]
    sz = [s for _, s, _ in rows]
    print('%s: abgeschlossene geteilte Teilbäume %d; Größe Median %d, 90%% %d, max %d; größte (M-need, Knoten, Tiefe): %s' % (
        d, len(rows), statistics.median(sz) if sz else 0, sorted(sz)[int(.9 * len(sz))] if sz else 0, max(sz) if sz else 0,
        [(round(a, 3), b, c) for a, b, c in big]))
    for lo, hi in ((0, .06), (.06, .12), (.12, .2), (.2, 1)):
        s = [b for a, b, c in rows if lo <= a < hi and c <= 20]
        if s: print('   Wurzel Tiefe<=20, M-need in [%.2f,%.2f): n=%d, Median %d, Mittel %.0f, max %d' % (lo, hi, len(s), statistics.median(s), sum(s) / len(s), max(s)))
    inprog = [(i, size[i]) for i in nodes if nodes[i]['depth'] == 2 and not closed[i] and i in res]
    print('   Tiefe-2-Teilbäume in Arbeit:', sorted(inprog, key=lambda x: -x[1])[:6])
