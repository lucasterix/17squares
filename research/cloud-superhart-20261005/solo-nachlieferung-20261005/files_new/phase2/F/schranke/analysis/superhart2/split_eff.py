"""Teilungs- gegen Rundeneffizienz in einem Baum (F/schranke, 05.10.2026).  Nur lesend.
Je Teilung: letzte Elternlücke, I0-Lücken der Kinder (ausgeschlossen = zu), CPU der Kind-Startlps (child_*.log);
Kennzahlen: Anteil sofort geschlossener Kinder, Median-Verbesserung, Verbesserung des schlechtesten Kindes."""
import json, sys, os, glob, statistics
M = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke'
ft, fam, rid = sys.argv[1:4]
t = json.load(open(os.path.join(M, ft, 'state', 'tree_%s_%s.json' % (fam, rid)))); N = t['nodes']
def res(f):
    r = None
    try:
        for l in open(f, errors='replace'):
            if l.startswith('RESULT '):
                r = json.loads(l[7:])
    except OSError:
        pass
    return r
tot_cpu = 0; nchild = 0; closed0 = 0; impr = []; worst = []; per_split = []
for nid, nd in N.items():
    if nd['status'] != 'split' or nd.get('why') in (None, 'quadrant'): continue
    pg = [s['gap'] for s in nd.get('steps', []) if s.get('gap') is not None]
    if not pg: continue
    pg = pg[-1]
    cg = []; cpu = 0
    for c in nd.get('children', []):
        cn = N.get(c)
        while cn is not None and cn.get('why') == 'quadrant' and cn.get('children'):
            cn = N.get(cn['children'][0])
        if cn is None: continue
        st = [s for s in cn.get('steps', []) if s.get('gap') is not None]
        if not st: continue
        r = res(os.path.join(M, ft, 'logs', 'child_%s_%s_I0.log' % (fam, cn['id'])))
        if r and r.get('cpu'): cpu += r['cpu']
        cg.append(st[0]['gap'])
    if not cg: continue
    nchild += len(cg); tot_cpu += cpu; closed0 += sum(1 for g in cg if g < 0)
    impr += [pg - g for g in cg]; worst.append(pg - max(cg))
    per_split.append((nid, nd.get('why'), round(pg, 4), len(cg), sum(1 for g in cg if g < 0), round(max(cg), 4), round(cpu)))
print('%s %s: Teilungen %d, bewertete Kinder %d, davon bei I0 zu %d (%.0f %%), Kind-I0-CPU %.1f h' % (fam, rid, len(per_split), nchild, closed0, 100.0 * closed0 / max(1, nchild), tot_cpu / 3600))
if impr:
    print('  Verbesserung Kind-I0 gegen Elternlücke: Median %.4f; schlechtestes Kind: Median %.4f' % (statistics.median(impr), statistics.median(worst)))
for p in sorted(per_split, key=lambda x: x[0])[-15:]:
    print('  ', p)
