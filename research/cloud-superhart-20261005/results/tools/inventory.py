"""Restpartition der drei Zielwurzeln aus dem eingefrorenen Snapshot (Cloud-Lauf 05.10.2026).

Für jede Wurzel: (1) Struktur-Replay mit dem UNVERÄNDERTEN tbnb_certify.replay (partial=True) über alle Knoten des Baums,
(2) unabhängige Erreichbarkeit ab der Wurzel, (3) disjunkte Blattfront: ausgeschlossen (mit/ohne Zertifikateingaben), leer, offen,
(4) Bindung der drei historischen Pilotprofile (superhart/data/C_source_tree_*.json) an die aktuellen Knoten (exakter
Klassenvergleich, nicht ID-Gleichheit), (5) Profil-Enthaltenheit des historischen Profils in aktuellen Knoten (exakte Box-/
Ketten-/Vorzeichen-Inklusion mit Bijektion über ein bipartites Matching).
Liest nur; schreibt results/inventory/RESTPARTITION_SNAPSHOT.json.  Keine Ladungsminima, keine Schließungsbehauptung.
usage: source work/env.sh; $PY results/tools/inventory.py"""
import os, sys, json, hashlib
from fractions import Fraction as F
from collections import Counter
P = os.environ['CLOUD_PACKAGE']; RT = os.environ['CLOUD_RUNTIME']; FF = os.path.join(RT, 'phase2/F')
sys.path[:0] = [os.path.join(FF, 'schranke/tools'), os.path.join(FF, 'schranke/code')]
os.environ.setdefault('S', os.path.join(FF, 'schranke'))
import tree_certify as tcy
import tbnb_certify as tc
man = json.load(open(os.path.join(P, 'SNAPSHOT_MANIFEST.json')))
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def sig(cl): return sorted((c['n'], tuple(str(F(v)) for v in c['box']), c['k0'], c['k1'], tuple(c.get('signs', [1]))) for c in cl if c['n'])
def places(cl):
    out = []
    for c in cl:
        out += [(tuple(F(v) for v in c['box']), c['k0'], c['k1'], tuple(c.get('signs', [1])))] * int(c['n'])
    return out
def contains(big, small):
    """jede Stelle von small liegt in einer eigenen Stelle von big (Box ⊆, Kette ⊆, Vorzeichen ⊆): bipartites Matching"""
    A, B = places(small), places(big)
    if len(A) != len(B): return False
    ok = lambda a, b: (b[0][0] <= a[0][0] and a[0][1] <= b[0][1] and b[0][2] <= a[0][2] and a[0][3] <= b[0][3]
                       and b[1] <= a[1] and a[2] <= b[2] and set(a[3]) <= set(b[3]))
    match = [-1] * len(B)
    def aug(i, seen):
        for j in range(len(B)):
            if j not in seen and ok(A[i], B[j]):
                seen.add(j)
                if match[j] < 0 or aug(match[j], seen):
                    match[j] = i; return True
        return False
    return all(aug(i, set()) for i in range(len(A)))
pilots = {('f9_c4', 'r.0'): ('r.0.5.3.1', 'superhart/data/C_source_tree_f9_c4_r_0_5_3_1.json'),
          ('f10_c3', 'r.1'): ('r.1.5', 'superhart/data/C_source_tree_f10_c3_r_1_5.json'),
          ('f10_c3', 'r.2'): ('r.2.4.3', 'superhart/data/C_source_tree_f10_c3_r_2_4_3.json')}
rep = dict(kind='RESTPARTITION_SNAPSHOT', snapshot_manifest_sha256=sha(os.path.join(P, 'SNAPSHOT_MANIFEST.json')),
           snapshot_utc=man.get('created_utc') or man.get('created'), roots=[], charge_minima_replayed=False, closure_claim=False)
for item in man['targets']:
    fam, rid = item['family'], item['root']
    path = os.path.join(P, 'sources', item['path'])   # eingefrorene Bytes (die Laufkopie im Runtime ändert sich im Pilotlauf)
    assert sha(path) == item['sha256']
    tree = json.load(open(path)); nodes = tree['nodes']
    root = json.load(open(os.path.join(FF, 'schranke/data', 'tbnb_' + fam, 'root.json')))
    pn, pr = tcy.prod_lines(fam, tree)
    pn['r'] = dict(id='r', parent=None, depth=0, classes=None)
    for j, cl in enumerate(root['cases']):
        pn.setdefault('r.%d' % j, dict(id='r.%d' % j, parent='r', depth=1, classes=cl))
    pr['r'] = dict(id='r', status='cases', n=len(root['cases']), rule=root.get('case_rule'))
    leaves, opened = tc.replay(root, pn, pr, partial=True)
    leaves = sorted(x for x in leaves if x == rid or x.startswith(rid + '.'))
    opened = sorted(x for x in opened if x == rid or x.startswith(rid + '.'))
    # unabhängige Erreichbarkeit
    reach, stack, front = set(), [rid], []
    while stack:
        n = stack.pop(); reach.add(n); nd = nodes[n]
        if nd['status'] == 'split': stack += nd['children']
        elif nd['status'] not in ('excluded', 'empty'): front.append(n)
    assert sorted(front) == opened, 'Replay-Front und Erreichbarkeitsfront weichen ab'
    folder = os.path.dirname(os.path.dirname(os.path.join(RT, item['path'])))   # Zertifikateingaben im Runtime (aus dem Payload)
    exc = [n for n in leaves if nodes[n]['status'] == 'excluded']
    with_inputs = [n for n in exc if all(os.path.isfile(os.path.join(folder, 'certs', '%s_%s_%s%s' % (fam, n, nodes[n]['final_tag'], s)))
                                          for s in ('_cert.json', '_cert_js.json'))]
    rootsig_ok = sig(nodes[rid]['classes']) == sig(root['cases'][int(rid.split('.')[1])])
    pid, psrc = pilots[(fam, rid)]
    src = json.load(open(os.path.join(FF, psrc)))
    hist = None
    for n in (src['nodes'].values() if isinstance(src['nodes'], dict) else src['nodes']):
        if n['id'] == pid: hist = n['classes']
    same = sig(hist) == sig(nodes[pid]['classes']) if pid in nodes else False
    cont = sorted(n for n in reach if contains(nodes[n]['classes'], hist))
    deepest = max(cont, key=lambda n: nodes[n]['depth']) if cont else None
    sub = [n for n in reach if deepest and (n == deepest or n.startswith(deepest + '.'))]
    rep['roots'].append(dict(
        family=fam, root=rid, tree=item['path'], tree_sha256=item['sha256'], root_profile_matches_root_json=rootsig_ok,
        nodes=len(nodes), reachable=len(reach), unreachable=sorted(set(nodes) - reach),
        statuses_reachable=dict(Counter(nodes[n]['status'] for n in reach)),
        leaves=len(leaves), excluded_leaves=len(exc), excluded_with_certificate_inputs=len(with_inputs),
        excluded_without_certificate_inputs=sorted(set(exc) - set(with_inputs)),
        open_front=len(opened), open_front_evaluated=sorted([n, nodes[n].get('gap')] for n in opened if nodes[n].get('gap') is not None),
        open_by_branch=dict(Counter('.'.join(n.split('.')[:5]) for n in opened).most_common()),
        pilot=dict(node_id=pid, historical_source=psrc, historical_source_sha256=sha(os.path.join(FF, psrc)),
                   current_node_same_profile=same, historical_profile=sig(hist),
                   current_nodes_containing_historical_profile=cont, smallest_containing_node=deepest,
                   containing_subtree_nodes=len(sub),
                   containing_subtree_open=sorted(n for n in opened if n in set(sub)),
                   containing_subtree_excluded=sorted(n for n in exc if n in set(sub)))))
out = os.path.join(P, 'results/inventory/RESTPARTITION_SNAPSHOT.json')
json.dump(rep, open(out, 'w'), indent=1, default=str)
for r in rep['roots']:
    p = r['pilot']
    print('%s %s Knoten %d erreichbar %d Blätter %d ausgeschl. %d (Eingaben %d) offen %d | Pilot %s gleiches Profil %s, kleinster '
          'enthaltender Knoten %s (Teilbaum %d Knoten, offen %d, ausgeschl. %d)' % (
              r['family'], r['root'], r['nodes'], r['reachable'], r['leaves'], r['excluded_leaves'], r['excluded_with_certificate_inputs'],
              r['open_front'], p['node_id'], p['current_node_same_profile'], p['smallest_containing_node'], p['containing_subtree_nodes'],
              len(p['containing_subtree_open']), len(p['containing_subtree_excluded'])))
