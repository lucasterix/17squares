"""Wie viel Knotenzeit fällt an, nachdem M >= need erreicht ist (Ausschluss dann unmöglich)?"""
import json, os, re, sys, collections
sys.path.insert(0, '.')
from tbnb_names import fname
tot = collections.Counter(); after = collections.Counter(); cnt = collections.Counter(); phase = collections.Counter()
for d in sys.argv[1:]:
    res = {}
    for l in open(os.path.join(d, 'events.jsonl')):
        e = json.loads(l)
        if e['kind'] == 'result': res[e['res']['id']] = e['res']
    for i, r in res.items():
        if r.get('status') not in ('split', 'excluded_lp') or 'need' not in r: continue
        f = os.path.join(d, 'rows', fname(i) + '.log')
        if not os.path.exists(f): continue
        need = r['need']; st = r['status']
        its = []   # (it, obj, t)
        for l in open(f):
            m = re.match(r'\s*it (\d+) s(\d+) (\S+) obj=([-\d.e+]+) .* t=([\d.]+)', l)
            if m: its.append((int(m.group(1)), float(m.group(4)), float(m.group(5)), int(m.group(2))))
        if len(its) < 2: continue
        first = next((k for k, x in enumerate(its) if x[1] >= need + 1e-4), None)
        secs = r.get('secs', 0)
        tot[st] += secs; cnt[st] += 1
        if first is not None:
            # Anteil der protokollierten Iterationszeit ab dem ersten obj >= need (Zeilen alle 5 it -> t*5 als Näherung)
            tt = sum(x[2] for x in its); ta = sum(x[2] for x in its[first:])
            after[st] += secs * (ta / tt if tt else 0)
            for x in its[first:]: phase['s%d' % x[3]] += x[2]
for st in tot:
    print('%-12s Knoten %5d  Zeit %8.0f s  davon nach M>=need: %8.0f s (%.0f %%)' % (st, cnt[st], tot[st], after[st], 100 * after[st] / max(1, tot[st])))
print('Zeit nach M>=need nach Schrittweite (Summe t der protokollierten Zeilen):', dict(phase))
