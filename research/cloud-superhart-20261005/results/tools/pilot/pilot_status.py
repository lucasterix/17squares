"""Kurzstatus des Pilotteilbaums (Cloud-Lauf): Knotenstatus, Schritte mit Lücken, CPU aus den Schrittlogs.
usage: source work/env.sh; python pilot_status.py TREE FAM RID PREFIX"""
import os, sys, json, re, glob
tree_dir, fam, rid, prefix = sys.argv[1:5]
S = os.path.join(os.environ['CLOUD_RUNTIME'], 'phase2/F/schranke', tree_dir)
t = json.load(open(os.path.join(S, 'state', 'tree_%s_%s.json' % (fam, rid)))); nodes = t['nodes']
def cpu_of(nid):
    tot = 0.0
    for lg in glob.glob(os.path.join(S, 'logs', '*_%s_%s_*.log' % (fam, nid))):
        for line in open(lg, errors='ignore'):
            if line.startswith('RESULT '):
                try: tot += float(json.loads(line[7:]).get('cpu') or 0)
                except Exception: pass
    return tot
def show(n, ind=0):
    nd = nodes[n]
    steps = ' '.join('%s:%s%+.4f' % (s['tag'], 'X' if s.get('status') == 'excluded' else '', s['gap']) if s.get('gap') is not None else s['tag'] for s in nd.get('steps', []))
    print('  ' * ind + '%s [%s] %s %s %s cpu=%.0fs' % (n, nd['status'], steps, nd.get('split') or '', nd.get('why') or '', cpu_of(n)))
    if nd['status'] == 'split':
        for c in nd['children']: show(c, ind + 1)
show(prefix)
