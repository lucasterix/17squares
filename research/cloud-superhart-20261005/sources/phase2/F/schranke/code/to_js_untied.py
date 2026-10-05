"""Convert an untied certificate (Python expand order) into the self-describing input of
verify_untied.js: only sites that carry weight or occur in a weighted rule are listed; rule
site indices refer to that list.  Modes:
  pattern : the certificate's own classes and profile (all angles, both mirror chains)
  pool    : the 9 standard frame classes with n=1 each (to compare class minima with exact_pool)
  bnb     : a bnb_certify lib_<id>.json file (per-leaf classes are expanded in a separate step)
Usage: KLEDDAMAG_SRC=... python3 to_js_untied.py cert.json out.json [pattern|pool]"""
import sys, os, json
from fractions import Fraction as F
from verify_untied import base_structure
from verify_maxtilt_cert import LNAT

src, out = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else 'pattern'
c = json.load(open(src))
base = json.load(open(os.path.join(os.environ['KLEDDAMAG_SRC'], '..', 'certificate.json')))
pts, trig, D = base_structure(base)
ws, wr = c['site_weights'], c['rule_weights']
assert len(ws) == len(pts) and len(wr) == len(trig)
used = set(i for i, w in enumerate(ws) if w)
for (tri, k, coeff, rules), w in zip(trig, wr):
    if w:
        used.update(tri)
order = sorted(used)
idx = {i: j for j, i in enumerate(order)}
sites = [[int(pts[i][0]), int(pts[i][1]), int(ws[i])] for i in order]
rules = []
for (tri, k, coeff, rl), w in zip(trig, wr):
    if not w:
        continue
    r = dict(sets=[idx[i] for i in tri], threshold=int(k), weight=int(w))
    if coeff is not None:
        r['coefficients'] = [int(a) for a in coeff]
    if rl:
        r['winning_masks'] = [int(m) for m in rl]
    rules.append(r)
T = F(c['target']); A = F(c['A'])
if mode.startswith('bnbleaf'):
    # B&B leaf certificate (bnb_certify lib_<id>.json): one JS input per leaf; mode 'bnbleaf:<leaf index>'
    li = int(mode.split(':')[1])
    lf = c['leaves'][li]
    ch = c['chain']
    classes = []
    for cl in lf['classes']:
        ent = ch[cl['k0']:cl['k1']]
        chains = [dict(mirror=(sg < 0), start=ent[0][0], end=ent[-1][1], entries=ent) for sg in cl['signs']]
        classes.append(dict(name=cl['name'], n=cl['n'], box=cl['box'], chains=chains))
    js = dict(A=str(A), L='4613/1000', coordinate_denominator=int(D), normalized_target=str(T), target=str(T),
              sites=sites, rules=rules, budget_units=int(sum(ws) + sum((1 if rl else sum(coeff) // k) * w for (tri, k, coeff, rl), w in zip(trig, wr))),
              classes=classes, leaf=lf['id'])
    json.dump(js, open(out, 'w'))
    print('leaf', lf['id'], 'sites', len(sites), 'rules', len(rules), 'classes', len(classes))
    sys.exit(0)
chain = [dict(mirror=False, start='0', end=c['chain_end'], entries=c['entries']),
         dict(mirror=True, start='0', end=c['chain_end'], entries=c['entries'])]
if mode == 'pool':
    Ts, Ds, TDs = str(T), '4/5', str(T - F(4, 5))
    std = [('interior', [Ds, TDs, Ds, TDs]), ('corner_BL', ['0', Ds, '0', Ds]), ('corner_BR', [TDs, Ts, '0', Ds]),
           ('corner_TR', [TDs, Ts, TDs, Ts]), ('corner_TL', ['0', Ds, TDs, Ts]), ('side_B', [Ds, TDs, '0', Ds]),
           ('side_R', [TDs, Ts, Ds, TDs]), ('side_T', [Ds, TDs, TDs, Ts]), ('side_L', ['0', Ds, Ds, TDs])]
    classes = [dict(name=nm, n=1, box=bx, chains=chain) for nm, bx in std]
else:
    classes = []
    for cl, n in zip(c['classes'], c['profile']):
        assert len(cl['boxes']) == 1
        classes.append(dict(name=cl['name'], n=n, box=cl['boxes'][0], chains=cl.get('chains') or chain))
js = dict(A=str(A), L='4613/1000', coordinate_denominator=int(D), normalized_target=str(T), target=str(T),
          sites=sites, rules=rules, budget_units=int(c['budget_units']), classes=classes)
json.dump(js, open(out, 'w'))
print('sites', len(sites), 'rules', len(rules), 'classes', len(classes))
