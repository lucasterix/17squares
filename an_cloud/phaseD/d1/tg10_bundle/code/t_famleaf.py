"""Tied g10 leaves for the family leaves of a guide2 tree (t_guide2.py output runs/fam_TAG.json).
g10_skip = classes that hold only skipped (passenger) slots in every piece.  Writes runs/famleaf_TAG_j/."""
import sys, os, json, time
from common import *
import tg10
tag = sys.argv[1]; skip = set(int(v) for v in sys.argv[2].split(',') if v)
maxs = int(sys.argv[3]) if len(sys.argv) > 3 else 3000; sd = int(sys.argv[4]) if len(sys.argv) > 4 else 3
only = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 and sys.argv[5] else None
d = json.load(open(os.path.join(ROOT, 'runs', 'fam_%s.json' % tag)))
for j, l in enumerate(d['leaves']):
    if only is not None and j not in only:
        continue
    cl = l['classes']
    cls_of = {}
    for pc in l['pieces']:
        for s, v in pc.items():
            cls_of.setdefault(int(v[0]), set()).add(int(s))
    g10skip = sorted(k for k, ss in cls_of.items() if ss <= skip)
    out = os.path.join(ROOT, 'runs', 'famleaf_%s_%d' % (tag, j)); os.makedirs(out, exist_ok=True)
    json.dump({'classes': cl}, open(os.path.join(out, 'node.json'), 'w'), default=str)
    t0 = time.time()
    ok, rec, txt = tg10.produce(l['id'], cl, out, max_surv=maxs, split_depth=sd, g10_skip=g10skip, log=lambda *a: None)
    rec.pop('st', None)
    print(json.dumps(dict(leaf=j, id=l['id'][-30:], g10_skip=g10skip, ok=ok, nsurv=rec.get('nsurv'), split=rec.get('split_survivors'),
                          distinct=rec.get('distinct_g10_nodes'), cpu=rec.get('cpu'), fail=rec.get('fail_asg'), reason=rec.get('reason'))), flush=True)
    if ok:
        open(os.path.join(out, 'tg10_cert.json'), 'w').write(txt)
