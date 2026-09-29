"""g10 node test on the (+-0.05, +-1 deg) node (side T) around EVERY tier-1 variant: 117 le4 atlas variants + 20 basins_all
tier-1 entries (a1 inventory: 137).  Then independent checker + exact containment for every certificate.
Writes runs/g10_allvar.jsonl."""
import os, sys, json, subprocess
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover'
sys.path.insert(0, B2 + '/scripts')
import nodes_b2 as nb, g10_nodebox as gn
SOLO = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
PYV = SOLO + '/phase1/venv/bin/python'
vars_ = []
for l in open(SOLO + '/phase2/E/le4-atlas-exact/data/atlas_configs.jsonl'):
    r = json.loads(l)
    if r['L'] <= 4.6856:
        vars_.append(('le4:%s' % r['key'], r['L'], r['P']))
ba = sorted(json.load(open(SOLO + '/work/probe-structure/basins_all.json')), key=lambda b: b['L'])
for i, b in enumerate(ba):
    if b['L'] <= 4.6856:
        vars_.append(('BA%03d' % i, b['L'], b['sq']))
print('variants', len(vars_), flush=True)
os.makedirs(B2 + '/runs/g10nodes_all', exist_ok=True)
out = open(B2 + '/runs/g10_allvar.jsonl', 'w')
for name, L, P in vars_:
    b = dict(name=name, L=L, P=P)
    cls = nb.build_classes(b, 0.05, 1.0, None, 0)
    tag = 'allvar_' + name.replace(':', '_')
    r = gn.certify(cls, tag)
    nf = B2 + '/runs/g10nodes_all/%s.json' % tag; json.dump(dict(classes=cls), open(nf, 'w'))
    rec = dict(name=name, L=L, ok=r['ok'], cpu=r['cpu'], last_bound=r.get('last_bound'))
    if r['ok']:
        p1 = subprocess.run(['nice', '-n', '15', PYV, B2 + '/g10work/check2/check_chain.py', r['cert']], capture_output=True, text=True, cwd=B2 + '/g10work/check2')
        p2 = subprocess.run(['nice', '-n', '15', PYV, B2 + '/scripts/g10_contain_exact.py', nf, r['cert']], capture_output=True, text=True)
        rec.update(check_chain=p1.returncode, contain=p2.returncode)
    out.write(json.dumps(rec) + '\n'); out.flush()
    print(json.dumps(rec), flush=True)
