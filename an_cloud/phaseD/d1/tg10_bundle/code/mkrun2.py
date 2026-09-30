"""Build a tbnb run directory from a guide2 FAMILY tree (all family splits with all children, family leaves with status
'excluded_g10' and their certificates from runs/famleaf_TAG_j/, siblings OPEN).  Certify with --verify --partial.
Usage: mkrun2.py FAM NODE SHADOW FAMJSON W ADEG WC SKIP SLACKJSON TAG RUNDIR"""
import sys, os, json, shutil, hashlib
from fractions import Fraction as F
from common import *
import guide2
sys.path.insert(0, os.path.join(ROOT, 'sbx'))
from tbnb_names import fname as tfname
import tg10_ext
fam, nid, shadow, famjson = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
W, ADEG, WC = float(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
skip = set(int(v) for v in sys.argv[8].split(',') if v); slack = json.loads(sys.argv[9]); tag = sys.argv[10]; rundir = sys.argv[11]
snap = os.path.join(ROOT, 'snap', fam)
nodes = {}; results = {}; order = []
for line in open(os.path.join(snap, 'events.jsonl')):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if e['kind'] == 'node':
        nodes[e['node']['id']] = e['node']; order.append(e['node']['id'])
    else:
        results[e['res']['id']] = e['res']
d, sqs = load_shadow(shadow); L = float(F(d['L'])); sc = float(T) / L
fj = json.load(open(famjson))['hull_scaled_to_T']
hulls = {int(s): [h['x'][0], h['x'][1], h['y'][0], h['y'][1], h['t'][0], h['t'][1]] for s, h in fj.items()}
for s, r in slack.items():
    s = int(s); x, y, th = sqs[s]; h = hulls[s]
    h[0] = min(h[0], x - r.get('x-', 0) * sc); h[1] = max(h[1], x + r.get('x+', 0) * sc)
    h[2] = min(h[2], y - r.get('y-', 0) * sc); h[3] = max(h[3], y + r.get('y+', 0) * sc)
    h[4] = min(h[4], th - r.get('t-', 0)); h[5] = max(h[5], th + r.get('t+', 0))
FAM = guide2.Fam(sqs, hulls, W, WC, ADEG, skip=skip)
splits, leaves, sibs = guide2.build(nid, nodes[nid]['classes'], sqs, FAM)
if os.path.exists(rundir):
    shutil.rmtree(rundir)
os.makedirs(os.path.join(rundir, 'cert', 'ext', 'chains'))


def sc_(classes):
    return [dict(c, box=[str(F(str(v))) for v in c['box']]) for c in classes]


shutil.copy(os.path.join(snap, 'root.json'), os.path.join(rundir, 'root.json'))
keep = ['r'] + ['r.%d' % j for j in range(len(json.load(open(os.path.join(snap, 'root.json')))['cases']))]
anc = nid.split('.'); chainids = ['.'.join(anc[:q]) for q in range(2, len(anc))]
for a in chainids:
    keep += [x for x in order if x.startswith(a + '.') and x.count('.') == a.count('.') + 1]
ev = [dict(kind='node', node=nodes[x]) for x in keep]
ev.append(dict(kind='result', res=results['r']))
for a in chainids:
    ev.append(dict(kind='result', res=results[a]))
for sp in splits:
    ev.append(dict(kind='result', res=dict(id=sp['id'], status='split', split=sp['split'], op='d1-family')))
    for j, ch in enumerate(sp['kids']):
        ev.append(dict(kind='node', node=dict(id='%s.%d' % (sp['id'], j), parent=sp['id'], depth=sp['id'].count('.') + 1, classes=sc_(ch))))
nleaf = 0
for j, lf in enumerate(leaves):
    src = os.path.join(ROOT, 'runs', 'famleaf_%s_%d' % (tag, j))
    raw = open(os.path.join(src, 'tg10_cert.json'), 'rb').read()
    for fn in os.listdir(os.path.join(src, 'chains')):
        dst = os.path.join(rundir, 'cert', 'ext', 'chains', fn)
        if not os.path.exists(dst):
            shutil.copy(os.path.join(src, 'chains', fn), dst)
    rel = 'cert/ext/tg10_%s.json' % tfname(lf['id'])
    open(os.path.join(rundir, rel), 'wb').write(raw)
    ev.append(dict(kind='result', res=dict(id=lf['id'], status='excluded_g10', cert=rel, binding_sha256=tg10_ext.binding_sha256(lf['classes']),
                                           cert_sha256=hashlib.sha256(raw).hexdigest(), note='d1-tied-g10 family leaf %d' % j)))
    nleaf += 1
with open(os.path.join(rundir, 'events.jsonl'), 'w') as fh:
    for e in ev:
        fh.write(json.dumps(e, default=str) + '\n')
print(json.dumps(dict(rundir=rundir, family_splits=len(splits), family_leaves=nleaf, siblings=len(sibs), events=len(ev))))
