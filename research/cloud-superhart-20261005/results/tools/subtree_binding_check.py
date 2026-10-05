"""Bindung eines Ersatzteilbaums an einen Knoten des Hauptbaums (Cloud-Lauf 05.10.2026).

Ein Ersatzteilbaum (z. B. tree_f9_c4_q.0.json) überdeckt genau dann denselben Fall wie der Hauptbaumknoten, wenn seine
Wurzelklassen mit den Klassen des Knotens exakt übereinstimmen (gleiche Mehrmenge aus Name, n, Box, k0, k1, signs).
Dann ist der Knoten geschlossen, sobald der Ersatzteilbaum vollständig geschlossen ist (Struktur-Replay + Blattprüfungen),
gleichgültig, wie der Hauptbaum den Knoten bisher geteilt hat.  Profilgleichheit ist der Spezialfall der
Klassenprofil-Enthaltenheit (KLASSENPROFIL_ENTHALTENHEIT_BEWEIS.md) mit der Identität als Bijektion.
usage: python3 subtree_binding_check.py MAIN_TREE.json NODE_ID SUB_TREE.json
"""
import json, sys


def canon(classes):
    return sorted(json.dumps(dict(name=c['name'], n=int(c['n']), box=[str(b) for b in c['box']], k0=int(c['k0']),
                                  k1=int(c['k1']), signs=sorted(c.get('signs', [1]))), sort_keys=True) for c in classes)


def main():
    mt, nid, st = sys.argv[1:4]
    M = json.load(open(mt)); S = json.load(open(st))
    a = canon(M['nodes'][nid]['classes']); b = canon(S['nodes'][S['root']]['classes'])
    ok = a == b
    print(json.dumps(dict(main_tree=mt, node=nid, sub_tree=st, sub_root=S['root'], classes_equal=ok,
                          status='PASS' if ok else 'FAIL')))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
