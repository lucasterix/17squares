"""CPU und Stand je Teilbaum (F/schranke, 05.10.2026).  Nur lesend.  usage: subtree_cost.py FTDIR FAM RID PREFIX..."""
import json, glob, os, sys, re
from collections import Counter, defaultdict
M = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke'
ft, fam, rid = sys.argv[1:4]; prefixes = sys.argv[4:]
t = json.load(open(os.path.join(M, ft, 'state', 'tree_%s_%s.json' % (fam, rid)))); N = t['nodes']
cpu = defaultdict(float)
for f in glob.glob(os.path.join(M, ft, 'logs', '*_%s_r.*.log' % fam)):
    m = re.match(r'(?:round|child|init|renorm)_%s_(r[0-9.]+?)(?:_(?:PR\d+|I0|N0|s0))?\.log$' % fam, os.path.basename(f))
    if not m: continue
    r = None
    for l in open(f, errors='replace'):
        if l.startswith('RESULT '):
            try: r = json.loads(l[7:])
            except ValueError: pass
    if r and r.get('cpu'): cpu[m.group(1)] += r['cpu']
for p in prefixes:
    nodes = [k for k in N if k == p or k.startswith(p + '.')]
    c = Counter(N[k]['status'] for k in nodes)
    g = [s['gap'] for s in N[p].get('steps', []) if s.get('gap') is not None]
    print('%-14s Lücke beim Teilen %s | Knoten %d %s | CPU %.1f h' % (p, ('%+.4f' % g[-1]) if g else '-', len(nodes), dict(c), sum(cpu[k] for k in nodes) / 3600))
