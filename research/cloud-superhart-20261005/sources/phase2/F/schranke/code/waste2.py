"""Zeit nach dem ersten Zustand 'M >= need + 1e-4 bei NICHT bindendem Deckel' (dann ist ein Ausschluss mit diesem LP
unmöglich: M auf gesammelten Zeilen ist untere Schranke des vollen LP-Werts). Kontrolle: excluded_lp sollte ~0 sein."""
import json, os, re, sys, collections
sys.path.insert(0, '.')
from tbnb_names import fname
tot = collections.Counter(); after = collections.Counter(); cnt = collections.Counter(); hit = collections.Counter()
viol_exc = []; margins = []
for d in sys.argv[1:]:
    res = {}
    for l in open(os.path.join(d, 'events.jsonl')):
        e = json.loads(l)
        if e['kind'] == 'result': res[e['res']['id']] = e['res']
    for i, r in res.items():
        st = r.get('status')
        if st not in ('split', 'excluded_lp') or 'need' not in r: continue
        f = os.path.join(d, 'rows', fname(i) + '.log')
        if not os.path.exists(f): continue
        need = r['need']; cap = 120.0; its = []; wid = None
        for l in open(f):
            if l.startswith('width'): cap = 120.0
            m = re.search(r'relax cap -> ([\d.]+)', l)
            if m: cap = float(m.group(1))
            m = re.match(r'\s*it (\d+) s(\d+) (\S+) obj=([-\d.e+]+) cost=([\d.]+) .* t=([\d.]+)', l)
            if m: its.append((int(m.group(1)), float(m.group(4)), float(m.group(5)), float(m.group(6)), cap, m.group(3)))
        if len(its) < 2: continue
        first = next((k for k, x in enumerate(its) if x[5] == 'Optimal' and x[1] >= need + 1e-4 and x[2] < 0.999 * x[4]), None)
        secs = r.get('secs', 0); tot[st] += secs; cnt[st] += 1
        if first is not None:
            hit[st] += 1
            tt = sum(x[3] for x in its); ta = sum(x[3] for x in its[first:])
            after[st] += secs * (ta / tt if tt else 0)
            if st == 'split': margins.append(its[first][1] - need)
            if st == 'excluded_lp': viol_exc.append((i[-25:], its[first]))
for st in tot:
    print('%-12s Knoten %5d  betroffen %5d  Zeit %8.0f s  davon nach M>=need (Deckel frei): %8.0f s (%.0f %%)' % (st, cnt[st], hit[st], tot[st], after[st], 100 * after[st] / max(1, tot[st])))
print('Kontrolle excluded_lp mit Treffer:', len(viol_exc), viol_exc[:3])
if margins:
    import statistics
    ms = sorted(margins); print('split: M-need beim ersten Treffer: Median %.4f, 10%% %.4f, 90%% %.4f, Anteil < 0.05: %.0f %%' % (statistics.median(ms), ms[len(ms)//10], ms[9*len(ms)//10], 100*sum(1 for m in ms if m < 0.05)/len(ms)))
