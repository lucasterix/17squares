"""Wirkung der Dualflächen-Teilung (why='face') gegen ältere Teilungen entarteter Knoten im f9_c4-Baum: je Teilung
Kinderzahl, sofort (I0) geschlossen, nach Runde geschlossen, wieder geteilt, offen.  Nur lesend.
usage: face_effect.py TREE.json [PREFIX]"""
import sys, json
from collections import defaultdict
t = json.load(open(sys.argv[1])); n = t['nodes']; pre = sys.argv[2] if len(sys.argv) > 2 else 'r.0.5.3.0'
agg = defaultdict(lambda: [0, 0, 0, 0, 0, 0])   # splits, children, excl_I0, excl_PR, split, open
for k, v in n.items():
    if not k.startswith(pre) or v['status'] != 'split':
        continue
    w = v.get('why') or '?'
    a = agg[w]; a[0] += 1
    for c in v.get('children') or []:
        cv = n.get(c, {}); a[1] += 1
        st = cv.get('status')
        if st == 'excluded':
            if (cv.get('final_tag') or '') == 'I0':
                a[2] += 1
            else:
                a[3] += 1
        elif st == 'split':
            a[4] += 1
        else:
            a[5] += 1
for w, a in sorted(agg.items(), key=lambda z: -z[1][0]):
    done = a[2] + a[3] + a[4]
    print('%-18s Teilungen %4d  Kinder %4d  zu I0 %4d  zu Runde %4d  geteilt %4d  offen %4d  | zu/ausgewertet %.2f  geteilt je Teilung %.2f' % (
        w, a[0], a[1], a[2], a[3], a[4], a[5], (a[2] + a[3]) / max(1, done), a[4] / max(1, a[0])))
