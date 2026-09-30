import sys, json, math, os
from common import *
import guide2
fam_, nid, shadow, famjson = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
W, ADEG, WC = float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
skip = set(int(v) for v in sys.argv[8].split(',') if v); tag = sys.argv[9]
slack = json.loads(sys.argv[10]) if len(sys.argv) > 10 else {}
nodes = {}
for line in open(os.path.join(ROOT, 'snap', fam_, 'events.jsonl')):
    try: e = json.loads(line)
    except ValueError: continue
    if e['kind'] == 'node': nodes[e['node']['id']] = e['node']
d, sqs = load_shadow(shadow); L = float(F(d['L'])); sc = float(T) / L
fj = json.load(open(famjson))['hull_scaled_to_T']
hulls = {}
for s, h in fj.items():
    s = int(s)
    hulls[s] = [h['x'][0], h['x'][1], h['y'][0], h['y'][1], h['t'][0], h['t'][1]]
# single-square slack ranges (actual coords at side L) -> scaled
for s, r in slack.items():
    s = int(s); x, y, th = sqs[s]; h = hulls[s]
    h[0] = min(h[0], x - r.get('x-', 0) * sc); h[1] = max(h[1], x + r.get('x+', 0) * sc)
    h[2] = min(h[2], y - r.get('y-', 0) * sc); h[3] = max(h[3], y + r.get('y+', 0) * sc)
    h[4] = min(h[4], th - r.get('t-', 0)); h[5] = max(h[5], th + r.get('t+', 0))
F_ = guide2.Fam(sqs, hulls, W, WC, ADEG, skip=skip)
splits, leaves, sibs = guide2.build(nid, nodes[nid]['classes'], sqs, F_)
print('family splits', len(splits), 'family leaves', len(leaves), 'siblings', len(sibs), 'max depth', max(l['id'].count('.') for l in leaves) - nid.count('.'))
for l in leaves:
    ws = sorted(((max(fbox(c)[1]-fbox(c)[0], fbox(c)[3]-fbox(c)[2])), c['n']) for c in l['classes'] if c['n'] >= 1)
    print(' leaf', l['id'][-40:], 'pieces', len(l['pieces']), 'widest boxes', [(round(w, 3), n) for w, n in ws[-3:]])
json.dump(dict(splits=[dict(id=s['id'], split=s['split'], nkids=len(s['kids']), fam_children=s['fam_children']) for s in splits],
               leaves=[dict(id=l['id'], classes=l['classes'], pieces=[{str(k): v for k, v in p.items()} for p in l['pieces']]) for l in leaves],
               siblings=[s['id'] for s in sibs]), open(os.path.join(ROOT, 'runs', 'fam_%s.json' % tag), 'w'), default=str)
