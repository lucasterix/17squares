"""Stand der Bäume "Bänder zuerst" (S/bf, nur lesend): je Baum Knoten nach Status, Gitterblätter (ausgewertet, zu, Lücken),
CPU aus den Schritt-Logs (User+System-Zeit), Schätzung des Rests.  usage: S=/root/schranke/bf python3 tools/bf_status.py"""
import os, json, glob, statistics, re
from collections import Counter
S = os.environ.get('S', '/root/schranke/bf')


def lg(n):
    if n.get('gap') is not None:
        return n['gap']
    for s in reversed(n.get('steps') or []):
        if s.get('gap') is not None:
            return s['gap']
    return None


def cpu_h(fam, rid):
    tot = 0.0
    pat = os.path.join(S, 'logs', '*_%s_%s*.log' % (fam, rid))
    for f in glob.glob(pat):
        b = os.path.basename(f)
        if not b.startswith(('child_', 'round_', 'renorm_', 'restore_')):
            continue
        try:
            txt = open(f, errors='replace').read()
        except OSError:
            continue
        for k in ('User time (seconds):', 'System time (seconds):'):
            m = re.search(re.escape(k) + r'\s*([0-9.]+)', txt)
            if m:
                tot += float(m.group(1))
    return tot / 3600.0


tot_cpu = 0.0
for p in sorted(glob.glob(os.path.join(S, 'state', 'tree_*.json'))):
    t = json.load(open(p)); N = t['nodes']
    fam, rid = t['fam'], t['root']
    st = Counter(n['status'] for n in N.values())
    leaves = [n for n in N.values() if n.get('parent') and N.get(n['parent'], {}).get('why') == 'grid' and n.get('kind') == 'eval' and not n.get('grid')
              and n['status'] != 'split' or (n.get('parent') and N.get(n['parent'], {}).get('why') == 'grid' and n['status'] in ('excluded', 'empty'))]
    gl = [n for n in N.values() if n.get('parent') and N.get(n['parent'], {}).get('why') == 'grid' and n['status'] not in ('pending',) and not n.get('grid')]
    ev = [n for n in gl if n.get('steps')]
    first = [s for n in ev for s in [next((x for x in n['steps'] if x.get('gap') is not None and abs(x['gap']) > 1e-6), None)] if s]
    g0 = [s['gap'] for s in first]
    ex = sum(1 for n in gl if n['status'] in ('excluded', 'empty'))
    c = cpu_h(fam, rid); tot_cpu += c
    print('%-7s %-5s Knoten %4d %s | Gitterblätter bewertet %3d, zu %3d, Startlücke Median %s max %s | CPU %.1f h' % (
        fam, rid, len(N), ' '.join('%s %d' % kv for kv in sorted(st.items())), len(ev), ex,
        ('%+.3f' % statistics.median(g0)) if g0 else '-', ('%+.3f' % max(g0)) if g0 else '-', c))
print('Summe CPU %.1f h' % tot_cpu)
