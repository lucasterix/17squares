"""Stand der Schatten-Bäume (F/schranke/sh1, nur lesend, 03.10.2026).
Je Baum: Knoten nach Status, Lücken der offenen Knoten, CPU aus den RESULT-Zeilen der Schritt-Logs ('cpu').
usage: S=.../sh1 python3 tools/sh_status.py [FAM RID]"""
import os, sys, json, glob, re
from collections import Counter
S = os.environ['S']


def gap_of(n):
    if n.get('gap') is not None:
        return n['gap']
    for s in reversed(n.get('steps') or []):
        if s.get('gap') is not None:
            return s['gap']
    return None


def cpu_of_logs(fam, rid):
    tot = 0.0; nlog = 0
    for f in glob.glob(os.path.join(S, 'logs', '*_%s_%s*.log' % (fam, rid))):
        try:
            for line in open(f, errors='replace'):
                if line.startswith('RESULT '):
                    r = json.loads(line[7:])
                    if r.get('cpu'):
                        tot += float(r['cpu']); nlog += 1
        except (OSError, ValueError):
            pass
    return tot / 3600.0, nlog


def main():
    trees = sorted(glob.glob(os.path.join(S, 'state', 'tree_*.json')))
    if len(sys.argv) == 3:
        trees = [os.path.join(S, 'state', 'tree_%s_%s.json' % (sys.argv[1], sys.argv[2]))]
    for p in trees:
        t = json.load(open(p)); N = t['nodes']
        c = Counter(n['status'] for n in N.values())
        op = sorted((gap_of(n), n['id']) for n in N.values() if n['status'] in ('pending', 'running') and gap_of(n) is not None)
        cpu, nl = cpu_of_logs(t['fam'], t['root'])
        print('%s %s: Knoten %d %s; CPU %.2f h (%d Schritte), Baum-cpu_s %.2f h' % (t['fam'], t['root'], len(N), dict(c), cpu, nl,
                                                                                 t.get('cpu_s', 0) / 3600.0))
        for nid in sorted(N, key=lambda s: [int(x) if x.isdigit() else x for x in s.split('.')]):
            n = N[nid]
            g = gap_of(n)
            print('   %-14s %-10s %-8s %s %s' % (nid, n['status'], n.get('kind', ''), '' if g is None else '%+.4f' % g, n.get('why') or ''))


if __name__ == '__main__':
    main()
