"""Prüfer für Eck-Normalform-Leerblätter (Status 'nf_empty', Cloud-Lauf 05.10.2026).

Grundlage: ECK_BEGRADIGUNG_BEWEIS.md (BEWIESEN; ab tan(theta/2) >= 17/100 VERIFIZIERT-EXAKT laut Quelle,
Zertifikat corner_straighten_017.json, SHA-256 2474c72e…).  An einem Wurzelprofil mit voller Eckklasse
(Box [0,4/5]^2, ganzes Winkelband) besitzt jede Packung eine Packung gleicher Klassenzahlen, deren Eckquadrate
alle |tan(theta/2)| < 17/100 haben (stark geneigte Ecken werden durch [0,1]^2 ersetzt, alle anderen Quadrate
bleiben).  Wird der ganze Baum auf normalisierte Packungen bezogen, enthält ein Knoten mit einer Eckklasse
(n >= 1) ganz im Band t >= 17/100 keine normalisierte Packung.

Geprüft wird je nf_empty-Knoten exakt (ganze Zahlen / Brüche):
  1. der Knoten ist Kind seines Elternknotens (Eintrag in 'children');
  2. eine Klasse 'corner…' mit n >= 1 und k0/6000 >= 17/100;
  3. die Baumwurzel (Tiefe 1) hat eine volle Eckklasse: Name 'corner', Box ['0','4/5','0','4/5'], k0 = 0,
     k1 = 2486 (= Kettenende 20711/50000 > tan(pi/8)).
Zweite Regel KIPP_MINDESTNEIGUNG_1_28: alle besetzten Klassen k1/6000 <= 1/28 und 17 Quadrate (Kleddamag,
GLOBAL_PROOF_ROUTE.md @17d1824; 4x4-Fächer, U*839/785 < 5).  Die Teilungen selbst prüft das Struktur-Replay; dieser Prüfer ersetzt es nicht.
usage: python3 nf_leaf_check.py TREE.json [OUT.json]
"""
import json, sys
from fractions import Fraction

TH = Fraction(17, 100)


def main():
    t = json.load(open(sys.argv[1]))
    N = t['nodes']; root = N[t['root']]
    rc = [c for c in root['classes'] if c['name'] == 'corner']
    root_ok = len(rc) == 1 and rc[0]['box'] == ['0', '4/5', '0', '4/5'] and int(rc[0]['k0']) == 0 and int(rc[0]['k1']) == 2486
    rows = []; bad = 0
    for k, n in sorted(N.items()):
        if n['status'] != 'nf_empty':
            continue
        par = N.get(n['parent'])
        child_ok = par is not None and k in (par.get('children') or [])
        rule = (n.get('nf') or {}).get('rule', 'ECK_BEGRADIGUNG_017')
        if rule == 'KIPP_MINDESTNEIGUNG_1_28':
            # alle besetzten Klassen |t| <= 1/28 und 17 Quadrate (Kleddamag GLOBAL_PROOF_ROUTE, neu nachgerechnet)
            occ = [c for c in n['classes'] if int(c['n']) >= 1]
            low = all(Fraction(int(c['k1']), 6000) <= Fraction(1, 28) for c in occ) and sum(int(c['n']) for c in occ) == 17
            ok = bool(child_ok and low)
            rows.append(dict(id=k, rule=rule, child_of_parent=child_ok, all_classes_le_1_28=low, ok=ok))
        else:
            hit = [c['name'] for c in n['classes'] if c['name'].startswith('corner') and int(c['n']) >= 1
                   and Fraction(int(c['k0']), 6000) >= TH]
            ok = bool(child_ok and hit and root_ok)
            rows.append(dict(id=k, rule=rule, child_of_parent=child_ok, corner_classes_ge_017=hit, ok=ok))
        bad += not ok
    rep = dict(tree=sys.argv[1], root=t['root'], root_full_corner_class=root_ok, nf_leaves=len(rows), failures=bad,
               status='PASS' if bad == 0 else 'FAIL', leaves=rows)
    s = json.dumps(rep, indent=1)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(s + '\n')
    print(json.dumps({k: rep[k] for k in ('tree', 'root', 'root_full_corner_class', 'nf_leaves', 'failures', 'status')}))
    sys.exit(0 if rep['status'] == 'PASS' else 1)


if __name__ == '__main__':
    main()
