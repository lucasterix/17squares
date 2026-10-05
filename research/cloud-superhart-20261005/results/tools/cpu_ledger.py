"""CPU-Bilanz des Cloud-Laufs (05.10.2026): Suche (Start-LPs, Runden) aus den RESULT-Zeilen der Schrittlogs, Prüfung aus den
frischen Prüfprotokollen (work/fresh/*/*_fresh.json), Einrichtung aus prepare/audit-Zeitmessung.  Gibt eine Markdown-Tabelle aus.
usage: source work/env.sh; $PY results/tools/cpu_ledger.py"""
import os, json, glob
W = os.environ['CLOUD_WORK']; RT = os.environ['CLOUD_RUNTIME']
rows = []
def steps(tree, pattern):
    out = []
    for lg in glob.glob(os.path.join(RT, 'phase2/F/schranke', tree, 'logs', pattern)):
        for line in open(lg, errors='ignore'):
            if line.startswith('RESULT '):
                r = json.loads(line[7:]); out.append((os.path.basename(lg), float(r.get('cpu') or 0), r.get('status')))
    return out
i0 = steps('ft_f10_c3r2', 'child_*_I0.log'); pr = steps('ft_f10_c3r2', 'round_*.log'); ctl = steps('ft_f10_c3r1', 'child_*_I0.log')
fr = []
for fj in glob.glob(os.path.join(W, 'fresh', '*', '*_fresh.json')):
    q = json.load(open(fj)); c = q.get('cpu_s') or {}
    fr.append((q['tree'], q['node'], q['status'], sum(v for v in c.values() if v), c.get('python'), c.get('js')))
def h(x): return '%.2f' % (x / 3600.0)
print('| Posten | Anzahl | CPU-s | CPU-h |')
print('|---|---:|---:|---:|')
print('| Einrichtung: prepare.py + audit.py (gemessen mit `time`) | 2 | 152 | %s |' % h(152))
print('| Suche: Start-LPs Pilot r.2.4.3 | %d | %.0f | %s |' % (len(i0), sum(x[1] for x in i0), h(sum(x[1] for x in i0))))
print('| Suche: Runden Pilot r.2.4.3 | %d | %.0f | %s |' % (len(pr), sum(x[1] for x in pr), h(sum(x[1] for x in pr))))
print('| Suche: Kontroll-Start-LP r.1.5.2.5.3 | %d | %.0f | %s |' % (len(ctl), sum(x[1] for x in ctl), h(sum(x[1] for x in ctl))))
for tree in sorted(set(x[0] for x in fr)):
    sub = [x for x in fr if x[0] == tree]
    print('| Prüfung (frisch, Python + JS) %s: %s | %d | %.0f | %s |' % (tree, ', '.join('%s %s' % (x[1], 'PASS' if x[2] == 'PASS_FRESH_EXACT' else x[2]) for x in sorted(sub)), len(sub), sum(x[3] for x in sub), h(sum(x[3] for x in sub))))
tot = 152 + sum(x[1] for x in i0 + pr + ctl) + sum(x[3] for x in fr)
print('| **Summe abgeschlossener Schritte** | | %.0f | **%s** |' % (tot, h(tot)))
