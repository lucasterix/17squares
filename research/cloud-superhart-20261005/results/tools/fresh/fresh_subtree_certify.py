"""Struktur-Replay eines Teilbaums mit ausschließlich FRISCHEN Blattquittungen (Cloud-Lauf 05.10.2026).

Wie tools/tree_certify.py (gleiches unverändertes tbnb_certify.replay über den ganzen Baum, gleiche Klassenbindung je Blatt),
aber (a) Blätter nur unter PREFIX, (b) eine Blattquittung zählt nur, wenn work/fresh/<TREE>/<b>_fresh.json mit status
PASS_FRESH_EXACT existiert UND die dort gebundenen Dateien (Zertifikat, Python-, JS-Ausgabe, JS-Eingabe) unverändert sind
(SHA-256 neu berechnet, Python/JS erneut abgeglichen).  Historische Quittungen in S/certs werden NICHT gelesen.
usage: source work/env.sh; python fresh_subtree_certify.py TREE FAM RID PREFIX [TREEJSON]
Ausgabe: work/fresh/<TREE>/subtree_<PREFIX>_replay.json und eine Zeile auf stdout."""
import os, sys, json, hashlib, time
from fractions import Fraction as F
tree_dir, fam, rid, prefix = sys.argv[1:5]
W = os.environ['CLOUD_WORK']; S = os.path.join(os.environ['CLOUD_RUNTIME'], 'phase2/F/schranke', tree_dir)
sys.path[:0] = [os.path.join(S, 'code'), os.path.join(S, 'tools')]
os.environ['S'] = S
import tbnb_certify as tc, bnb_certify as bc
import tree_certify as tcy
tpath = sys.argv[5] if len(sys.argv) > 5 else os.path.join(S, 'state', 'tree_%s_%s.json' % (fam, rid))
OUT = os.path.join(W, 'fresh', tree_dir)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
chain = tc.full_chain(); chs = [[str(v) for v in e] for e in chain]
tree = json.load(open(tpath)); root = json.load(open(os.path.join(S, 'data', 'tbnb_' + fam, 'root.json')))
nodes, results = tcy.prod_lines(fam, tree)
nodes['r'] = dict(id='r', parent=None, depth=0, classes=None)
for j, cl in enumerate(root['cases']):
    nodes.setdefault('r.%d' % j, dict(id='r.%d' % j, parent='r', depth=1, classes=cl))
results['r'] = dict(id='r', status='cases', n=len(root['cases']), rule=root.get('case_rule'))
rep = dict(kind='fresh_subtree_replay', tree=tree_dir, fam=fam, root=rid, prefix=prefix, tree_json=tpath, tree_sha256=sha(tpath),
           root_json_sha256=sha(os.path.join(S, 'data', 'tbnb_' + fam, 'root.json')), t=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
leaves, openn = tc.replay(root, nodes, results, partial=True)
inside = lambda x: x == prefix or x.startswith(prefix + '.')
leaves = sorted(x for x in leaves if inside(x)); openn = sorted(x for x in openn if inside(x))
ok, bad, waiting, empty = [], [], [], []
for nid in leaves:
    r = results[nid]; cl = nodes[nid]['classes']
    if r['status'] == 'empty':
        (empty if any(c['n'] >= 1 and bc.empty_class(c, chs) for c in cl) else bad).append(nid); continue
    if r['status'] != 'excluded_lp':
        bad.append([nid, r['status']]); continue
    b = '%s_%s_%s' % (fam, nid, r['final_tag']); fj = os.path.join(OUT, b + '_fresh.json')
    if not os.path.exists(fj):
        waiting.append(nid); continue
    q = json.load(open(fj))
    try:
        v = json.load(open(os.path.join(OUT, b + '_verify.json'))); j = json.load(open(os.path.join(OUT, b + '_js_out.json')))
        c = json.load(open(os.path.join(OUT, b + '_cert.json')))
        want = sorted((tuple(str(F(x)) for x in k['box']), str(chain[k['k0']][0]), str(chain[k['k1'] - 1][1]), k['n']) for k in cl if k['n'] >= 1)
        got = sorted((tuple(str(F(x)) for x in k['box']), str(F(k['chain_start'])), str(F(k['chain_end'])), int(n)) for k, n in zip(c['classes'], c['profile']))
        good = (q.get('status') == 'PASS_FRESH_EXACT' and q.get('cert_sha256') == sha(os.path.join(OUT, b + '_cert.json'))
                and v.get('status') == 'PASS' and j.get('status') == 'PASS' and int(v['surplus']) == int(j['surplus']) > 0
                and [int(x) for x in j['class_minima']] == [x['gamma'] for x in v['classes']]
                and j.get('certificate_sha256') == sha(os.path.join(OUT, b + '_cert_js.json'))
                and F(c['target']) == F(4675530093604551, 10 ** 15) and want == got)
    except Exception as e:
        good = False
    (ok if good else bad).append(nid)
status = 'FAIL' if bad else ('PASS_FRESH_EXACT_SUBTREE_CLOSED' if not openn and not waiting else 'INCOMPLETE')
rep.update(status=status, leaves=len(leaves), excluded_fresh_exact=ok, empty=empty, waiting_fresh_check=waiting, bad=bad, open=openn,
           checker='tbnb_certify.replay (unverändert) + frische Blattquittungen (fresh_match.py)')
fn = os.path.join(OUT, 'subtree_%s_replay.json' % prefix)
json.dump(rep, open(fn, 'w'), indent=1)
print('%s %s %s Blätter %d frisch-exakt %d wartend %d offen %d FEHLER %d' % (tree_dir, prefix, status, len(leaves), len(ok), len(waiting), len(openn), len(bad)))
