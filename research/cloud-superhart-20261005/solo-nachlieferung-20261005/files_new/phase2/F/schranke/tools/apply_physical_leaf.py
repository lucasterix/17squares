"""Ein geprüftes physisches Blatt in einen Teilungsbaum eintragen (F/schranke, 05.10.2026).  NUR bei angehaltenem Treiber.

usage: S=FTDIR apply_physical_leaf.py FAM RID NID LEAF_DIR
LEAF_DIR (relativ zu S) enthält node_classes.json, chain.json, leaf_py.json, leaf_js.json und die Zertifikate/Berichte.
Prüft vorab: beide Blattberichte PASS, Knotenklassen der Blattprüfung = Klassen des Baumknotens.  Dann: Sicherung des Baums,
Knoten NID wird Blatt 'excluded_physical' (Feld physical mit den Pfaden), alle Nachfahren werden aus dem Baum entfernt (sie
sind durch das Blatt überdeckt; ihre Zustände bleiben auf der Platte).  tools/tree_certify.py (phys_ok) prüft das Blatt."""
import os, sys, json, shutil, time
from fractions import Fraction as F
SDIR = os.environ['S']


def main():
    fam, rid, nid, ld = sys.argv[1:5]
    tp = os.path.join(SDIR, 'state', 'tree_%s_%s.json' % (fam, rid))
    t = json.load(open(tp)); n = t['nodes']
    assert nid in n, 'Knoten fehlt'
    nd = n[nid]
    lp = json.load(open(os.path.join(SDIR, ld, 'leaf_py.json'))); lj = json.load(open(os.path.join(SDIR, ld, 'leaf_js.json')))
    assert lp['status'] == 'PASS' and lj['status'] == 'PASS', 'Blattprüfer nicht PASS'
    can = lambda cl: sorted(json.dumps(dict(name=str(c.get('name')), n=int(c['n']), box=[str(F(str(v))) for v in c['box']], k0=int(c['k0']),
                                            k1=int(c['k1'])), sort_keys=True) for c in cl)
    assert can(json.load(open(os.path.join(SDIR, ld, 'node_classes.json')))) == can(nd['classes']), 'Knotenklassen weichen ab'
    bak = tp + '.bak_phys_%s' % time.strftime('%H%M%S')
    shutil.copy(tp, bak)
    desc = [k for k in n if k.startswith(nid + '.')]
    for k in desc:
        del n[k]
    for f in ('split', 'why', 'children'):
        nd.pop(f, None)
    nd['status'] = 'excluded_physical'
    nd['physical'] = dict(node_classes=os.path.join(ld, 'node_classes.json'), chain=os.path.join(ld, 'chain.json'),
                          leaf_py=os.path.join(ld, 'leaf_py.json'), leaf_js=os.path.join(ld, 'leaf_js.json'),
                          certificates=[c['certificate'] for c in lp['certificates']], applied=time.strftime('%Y-%m-%dT%H:%M:%S'))
    json.dump(t, open(tp + '.tmp', 'w')); os.replace(tp + '.tmp', tp)
    print(json.dumps(dict(tree=tp, backup=bak, node=nid, removed_descendants=len(desc))))


if __name__ == '__main__':
    main()
