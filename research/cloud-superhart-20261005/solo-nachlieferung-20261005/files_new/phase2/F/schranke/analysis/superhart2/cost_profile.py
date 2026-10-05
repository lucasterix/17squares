"""Wohin geht die Rechenzeit in einem Teilungsbaum? (F/schranke, 05.10.2026; Analyse superharte Wurzeln).  Nur lesend.
Je Schrittart (I0 = Start-LP, PRk = Runde, renorm, census) CPU-Summe, Zahl, Median; Runden nach Gewinn je CPU-h;
Ausschlüsse: bei I0 / nach Runden.  usage: python3 cost_profile.py FTDIR FAM RID"""
import json, glob, os, sys, re, statistics
from collections import defaultdict
M = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke'
ft, fam, rid = sys.argv[1:4]
L = os.path.join(M, ft, 'logs')
def res(f):
    r = None
    for l in open(f, errors='replace'):
        if l.startswith('RESULT '):
            try: r = json.loads(l[7:])
            except ValueError: pass
    return r
cpu = defaultdict(list); gains = []
for f in glob.glob(os.path.join(L, '*_%s_%s*.log' % (fam, rid))):
    b = os.path.basename(f)
    m = re.match(r'(round|child|init|renorm|census)_%s_(r[0-9.]+)_?(\w+)?\.log' % fam, b)
    if not m: continue
    kind = m.group(1); r = res(f)
    if not r or not r.get('cpu'): continue
    tag = r.get('tag') or kind
    k = 'PR' if str(tag).startswith('PR') else kind
    cpu[k].append(r['cpu'])
    if k == 'PR' and r.get('gap_in') is not None and r.get('gap') is not None:
        gains.append((r['gap_in'] - r['gap'], r['cpu'], r['gap_in'], r.get('status')))
tot = sum(sum(v) for v in cpu.values())
print('%s %s: gesamt %.1f CPU-h' % (fam, rid, tot / 3600))
for k, v in sorted(cpu.items(), key=lambda kv: -sum(kv[1])):
    print('  %-8s n=%4d  Summe %6.1f h (%4.1f %%)  Median %6.0f s' % (k, len(v), sum(v) / 3600, 100 * sum(v) / tot, statistics.median(v)))
if gains:
    ex = [g for g in gains if g[3] == 'excluded']
    print('  Runden: %d, davon ausschließend %d' % (len(gains), len(ex)))
    for lo, hi in [(0, 0.01), (0.01, 0.03), (0.03, 0.06), (0.06, 1)]:
        gg = [g for g in gains if lo <= g[2] < hi and g[3] != 'excluded']
        if gg:
            print('   Eingangslücke [%.2f,%.2f): %3d Runden, Gewinn Median %.4f, CPU Median %5.0f s, Gewinn je CPU-h %.4f' % (lo, hi, len(gg), statistics.median(g[0] for g in gg), statistics.median(g[1] for g in gg), sum(g[0] for g in gg) / (sum(g[1] for g in gg) / 3600)))
