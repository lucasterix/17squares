"""Kostenbilanz und Modell-Hochrechnung für den Pilotteilbaum (Cloud-Lauf 05.10.2026).  NUMERISCH.

Liest die Schrittlogs (RESULT-Zeilen: cpu, M, gap, status) aller Knoten unter PREFIX, die frischen Prüfprotokolle
(work/fresh/<TREE>/*_fresh.json: CPU je Prüfschritt) und den aktuellen Baum.  Hochrechnung der offenen Knoten mit dem
Teilbaummodell der Quelle (tools/tree_driver.py worth_round: S(g) = exp(1,52 + 42,3 g) Knoten, angepasst an 89 aufgelöste
Teilbäume; nur ein grobes NUMERISCHES Modell, keine Garantie).
usage: source work/env.sh; python pilot_costs.py TREE FAM RID PREFIX"""
import os, sys, json, glob, math, statistics as stt
tree_dir, fam, rid, prefix = sys.argv[1:5]
W = os.environ['CLOUD_WORK']; S = os.path.join(os.environ['CLOUD_RUNTIME'], 'phase2/F/schranke', tree_dir)
t = json.load(open(os.path.join(S, 'state', 'tree_%s_%s.json' % (fam, rid)))); nodes = t['nodes']
inside = lambda n: n == prefix or n.startswith(prefix + '.')
steps = []
for lg in sorted(glob.glob(os.path.join(S, 'logs', '*.log'))):
    b = os.path.basename(lg)
    if not (b.startswith('child_') or b.startswith('round_') or b.startswith('renorm_')): continue
    parts = b[:-4].split('_')
    nid = parts[3] if b.startswith(('child_', 'round_')) else parts[-1]
    if not inside(nid): continue
    for line in open(lg, errors='ignore'):
        if line.startswith('RESULT '):
            r = json.loads(line[7:]); r['nid'] = nid; r['kind'] = 'I0' if b.startswith('child_') else ('PR' if b.startswith('round_') else 'N0')
            steps.append(r)
i0 = [s for s in steps if s['kind'] == 'I0']; pr = [s for s in steps if s['kind'] == 'PR']
ver = [json.load(open(f)) for f in glob.glob(os.path.join(W, 'fresh', tree_dir, '*_fresh.json'))]
ver = [v for v in ver if inside(v.get('node', ''))]
def cpu(v): c = v.get('cpu_s') or {}; return sum(x for x in c.values() if x)
open_nodes = [n for n, nd in nodes.items() if inside(n) and nd['status'] in ('pending', 'running')]
gaps = [nodes[n].get('gap') for n in open_nodes]
S_of = lambda g: math.exp(1.52 + 42.3 * max(g, 0.0))
rep = dict(prefix=prefix, i0_count=len(i0), i0_cpu_s=[round(s.get('cpu') or 0) for s in i0],
           i0_excluded=sum(1 for s in i0 if s.get('status') == 'excluded'),
           i0_gaps=sorted(round(s['gap'], 4) for s in i0 if s.get('gap') is not None),
           rounds=len(pr), round_cpu_s=[round(s.get('cpu') or 0) for s in pr],
           fresh_checks=len(ver), fresh_pass=sum(1 for v in ver if v.get('status') == 'PASS_FRESH_EXACT'),
           fresh_cpu_s=[round(cpu(v)) for v in ver],
           open_nodes=len(open_nodes), open_with_gap=sum(1 for g in gaps if g is not None),
           model_subtree_nodes_open=round(sum(S_of(g) for g in gaps if g is not None), 1),
           tree_cpu_s=t.get('cpu_s'))
print(json.dumps(rep, indent=1))
