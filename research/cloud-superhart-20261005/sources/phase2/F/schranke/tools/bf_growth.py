"""Wachstum der Band-zuerst-Bäume (nur lesend): je Baum Knoten nach Status, offene Arbeit (ausstehend+laufend auswertbar),
Lücken der geteilten Knoten nach Tiefe, CPU.  usage: python3 tools/bf_growth.py DIR [DIR ...]"""
import os, sys, json, glob, statistics, re
for B in sys.argv[1:]:
    for p in sorted(glob.glob(os.path.join(B, 'state', 'tree_*.json'))):
        t = json.load(open(p)); N = t['nodes']
        st = {}
        for n in N.values():
            st[n['status']] = st.get(n['status'], 0) + 1
        work = sum(1 for n in N.values() if n['status'] in ('pending', 'running') and n.get('kind') == 'eval')
        ev = [n for n in N.values() if n.get('steps')]
        g = [n['gap'] for n in ev if n['status'] == 'split' and n.get('gap') is not None]
        exc = [n for n in ev if n['status'] == 'excluded']
        print('%-5s %-7s %-5s Knoten %4d | zu %3d (davon übertragen %2d) | offen %3d | geteilt nach LP %3d (Lücke Median %s) | %s' % (
            os.path.basename(B), t['fam'], t['root'], len(N), len(exc) + st.get('empty', 0),
            sum(1 for n in exc if any('wtransfer' in json.dumps(s) for s in n.get('steps') or [])), work, len(g),
            ('%+.3f' % statistics.median(g)) if g else '-', ' '.join('%s %d' % kv for kv in sorted(st.items()))))
