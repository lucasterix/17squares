"""Controls for the w = 3/20 deg certificate (cert_w15/) and the macro-parametrised checker (checker/check_w.cpp).
C0  check_w10 (check_w.cpp compiled with the 1/10 constants) on the 0.1 certificates -> ACCEPT (the macro edit does not
    change the verified statement; same counts as check).
C1  check_w15gap on the 0.1 certificates -> REJECT (window label / boxes differ).
C2  check_w10 on the 0.15 certificates -> REJECT.
C3  10 tampered basis rows in the hardest w15 slab-21 pocket root -> REJECT each.
C4  w15 pocket file with one root removed -> REJECT.
C5  single box around the float near-minimiser of G_chain at w=0.15 (b=50.5, r2=r3=0.15, d3=0, d6=0.102, d8=0.142,
    float G_chain = U + 8e-6), target U + 1e-4 -> REJECT (G < target inside the box).
Writes runs/nc_w15.json; exit 0 iff all behave."""
import sys, os, json, random, subprocess
sys.path.insert(0, '.')
os.environ['S42_KAPPA_BB'] = '26180/10000000'
os.environ['S42_KAPPA_FF'] = '52360/10000000'
import geom, flp, math
BASE = os.path.abspath('..')
C10, C15 = BASE + '/checker/check_w10', BASE + '/checker/check_w15gap'
P10, CH10 = BASE + '/cert/pocket.jsonl', BASE + '/cert/chain.jsonl'
P15, CH15 = BASE + '/cert_w15/pocket.jsonl', BASE + '/cert_w15/chain8.jsonl'
NCD = BASE + '/runs/nc_w15'
os.makedirs(NCD, exist_ok=True)
U = 4.675530093604550951634
out = []


def run(chk, args, expect_ok, name):
    p = subprocess.run([chk] + args, capture_output=True, text=True)
    ok = p.returncode == 0
    rec = dict(name=name, expect='ACCEPT' if expect_ok else 'REJECT', exit=p.returncode, behaved=(ok == expect_ok),
               stdout=p.stdout[-700:], stderr=p.stderr[-300:])
    out.append(rec)
    print('%-66s expect %-6s exit %d -> %s' % (name, rec['expect'], p.returncode, 'OK' if rec['behaved'] else 'MISBEHAVED'),
          flush=True)
    return p


p = run(C10, [P10, CH10], True, 'C0 check_w10 (macro build, 1/10) on the 0.1 certificates')
print(p.stdout.strip().splitlines()[-2:] if p.stdout else '')
run(C15, ['--fail-fast', P10, CH10], False, 'C1 check_w15gap on the 0.1 certificates')
run(C10, ['--fail-fast', P15, CH15], False, 'C2 check_w10 on the 0.15 certificates')
lines = open(P15).read().splitlines()
recs = [json.loads(l) for l in lines]
hard = max((d for d in recs if d['slab'] == 21), key=lambda d: len(d['tree']))
names_all = [n for n, t in geom.row_names('pocket')]
rng = random.Random(7)
for t in range(10):
    d = json.loads(json.dumps(hard))
    cands = [(ei, ci) for ei, e in enumerate(d['tree']) for ci, c in enumerate(e[1])]
    ei, ci = rng.choice(cands)
    basis = d['tree'][ei][1][ci][1]
    i = rng.choice([k for k, nm in enumerate(basis) if nm.startswith('S')])
    old = basis[i]
    basis[i] = rng.choice([nm for nm in names_all if nm not in basis])
    fn = NCD + '/row_%02d.jsonl' % t
    open(fn, 'w').write(json.dumps(d) + '\n')
    run(C15, ['--partial', 'pocket', fn], False, 'C3.%02d w15 slab-21 orth %d: basis row %s -> %s' % (t, d['orth'], old, basis[i]))
fn = NCD + '/missing.jsonl'
pl = open(P15).read().splitlines()
open(fn, 'w').write('\n'.join(pl[:50] + pl[51:]) + '\n')
run(C15, ['--fail-fast', fn, CH15], False, 'C4 w15 pocket file with one root removed')
# C5
params = geom.SUB['chain']['params']
pt = dict(b=50.5, r2=0.15, r3=0.15, d3=0.0, d6=0.10222, d8=0.14159)
best = None
for bi in range(8):
    r = flp.lp_at('chain', geom.branch_of_index('chain', bi), {k: v*math.pi/180 for k, v in pt.items()})
    if r['value'] is not None and (best is None or r['value'] < best[0]):
        best = (r['value'], bi, [r['names'][i] for i in flp.pick_basis(r['A'], r['r'], r)])
v, bi, basis = best
print('C5 float G_chain at the point: U%+.2e (branch %d)' % (v - U, bi))
args = ['--single', 'chain', str(bi)]
for nm in params:
    h = 0.0005 if nm != 'b' else 0.0
    lo, hi = pt[nm] - h, pt[nm] + h
    if nm == 'b':
        lo, hi = 50.5, 50.501
    args += [repr(lo), repr(hi)]
args += ['--'] + basis + ['--target', repr(U + 1e-4)]
run(C15, args, False, 'C5 w15 box at float G_chain = U%+.1e, target U+1e-4' % (v - U))
json.dump(out, open(BASE + '/runs/nc_w15.json', 'w'), indent=1)
bad = [r for r in out if not r['behaved']]
print('w15 controls: %d, misbehaved: %d' % (len(out), len(bad)))
sys.exit(0 if not bad else 1)
