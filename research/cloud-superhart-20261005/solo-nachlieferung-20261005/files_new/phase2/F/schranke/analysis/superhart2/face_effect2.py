"""face-Teilungen nach Art der Wahl (aus logs/face_<fam>_<id>.log: überlebend von n+1): Kinderergebnisse.  Nur lesend.
usage: face_effect2.py FTDIR FAM RID"""
import sys, os, json, re
from collections import defaultdict
ft, fam, rid = sys.argv[1:4]
t = json.load(open(os.path.join(ft, 'state', 'tree_%s_%s.json' % (fam, rid)))); n = t['nodes']
agg = defaultdict(lambda: [0, 0, 0, 0, 0])   # splits, excl, split, open, children
for k, v in n.items():
    if v.get('why') != 'face' or v['status'] != 'split':
        continue
    lf = os.path.join(ft, 'logs', 'face_%s_%s.log' % (fam, k))
    kind = '?'
    try:
        last = open(lf).read().strip().splitlines()[-1]
        m = re.search(r'überlebend \[([0-9, ]*)\] von (\d+)', last)
        if m:
            s = [x for x in m.group(1).split(',') if x.strip()]
            kind = '%d von %s' % (len(s), m.group(2)) if len(s) < int(m.group(2)) else 'alle %s' % m.group(2)
    except Exception:
        pass
    a = agg[kind]; a[0] += 1
    for c in v.get('children') or []:
        st = n.get(c, {}).get('status'); a[4] += 1
        if st == 'excluded':
            a[1] += 1
        elif st == 'split':
            a[2] += 1
        else:
            a[3] += 1
for kind, a in sorted(agg.items()):
    print('%-10s Teilungen %3d  Kinder %3d  zu %3d  geteilt %3d  offen %3d  | geteilt je Teilung %.2f' % (kind, a[0], a[4], a[1], a[2], a[3], a[2] / max(1, a[0])))
