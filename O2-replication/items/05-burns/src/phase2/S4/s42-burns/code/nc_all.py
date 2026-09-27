"""Negative controls (and positive controls) for the S4.2 certificate and the second checker.
Run after the production certificates cert/pocket.jsonl, cert/chain.jsonl exist.
Writes runs/nc/*.jsonl (tampered certificates) and runs/nc_results.json.  Exit 0 iff every control behaves."""
import sys, os, json, math, random, subprocess, time
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp

D2R = math.pi/180
BB = 50.3681187724468378772369089402
LB = 4.67764829496513302001086524375556655
U = 4.675530093604550951634
CHK = os.path.abspath('../checker/check')
NCD = os.path.abspath('../runs/nc')
os.makedirs(NCD, exist_ok=True)
POCKET = os.path.abspath('../cert/pocket.jsonl')
CHAIN = os.path.abspath('../cert/chain.jsonl')
out = []


def run(args, expect_ok, name, detail=''):
    t0 = time.time()
    p = subprocess.run([CHK] + args, capture_output=True, text=True)
    ok = (p.returncode == 0)
    passed = (ok == expect_ok)
    rec = dict(name=name, expect=('ACCEPT' if expect_ok else 'REJECT'), exit=p.returncode, behaved=passed,
               detail=detail, stdout=p.stdout[-600:], stderr=p.stderr[-600:], wall_s=round(time.time() - t0, 1))
    out.append(rec)
    print('%-58s expect %-6s exit %d -> %s' % (name, rec['expect'], p.returncode, 'OK' if passed else 'MISBEHAVED'),
          flush=True)
    return passed


def float_basis(sub, p_deg, bi=None):
    best = None
    for b in range(2**len(geom.SUB[sub]['pp'])) if bi is None else [bi]:
        res = flp.lp_at(sub, geom.branch_of_index(sub, b), {k: v*D2R for k, v in p_deg.items()})
        if res['value'] is not None and (best is None or res['value'] < best[0]):
            rows = flp.pick_basis(res['A'], res['r'], res)
            best = (res['value'], b, [res['names'][i] for i in rows])
    return best


def single(sub, box, bi, basis, target=None):
    args = ['--single', sub, str(bi)]
    for nm in geom.SUB[sub]['params']:
        args += [repr(box[nm][0]), repr(box[nm][1])]
    args += ['--'] + basis
    if target is not None:
        args += ['--target', repr(target)]
    return args


def box_around(sub, centre, hw):
    return {nm: (centre.get(nm, 0.0) - hw.get(nm, 1e-3), centre.get(nm, 0.0) + hw.get(nm, 1e-3))
            for nm in geom.SUB[sub]['params']}


# ---- 1. single-box controls
c1 = dict(b=BB, r6=0.6)
v, bi, basis = float_basis('pocket', {**{k: 0.0 for k in geom.SUB['pocket']['params']}, **c1})
bx = box_around('pocket', c1, dict(b=0.005, r6=0.005))
run(single('pocket', bx, bi, basis), False, 'NC1 box around (b_B, r6=+0.6deg), G=%.6f<U' % v, 'float G-U=%.2e' % (v - U))
c1b = dict(b=BB, r6=-0.6)
v, bi, basis = float_basis('pocket', {**{k: 0.0 for k in geom.SUB['pocket']['params']}, **c1b})
bx = box_around('pocket', c1b, dict(b=0.005, r6=0.005))
run(single('pocket', bx, bi, basis), False, 'NC1b box around (b_B, r6=-0.6deg), G=%.6f<U' % v, 'float G-U=%.2e' % (v - U))
c1c = dict(b=50.5, r2=0.6)
v, bi, basis = float_basis('chain', {**{k: 0.0 for k in geom.SUB['chain']['params']}, **c1c})
bx = box_around('chain', c1c, dict(b=0.005, r2=0.005))
run(single('chain', bx, bi, basis), False, 'NC1c chain box around (50.5, r2=+0.6deg), G=%.6f<U' % v, 'float G-U=%.2e' % (v - U))
# positive control: small box around Burns's angles, accepted at U, rejected at L_B + 1e-4 (Burns is a real
# packing of the type with L = L_B: a sound checker can never certify L >= L_B + 1e-4 there)
c0 = dict(b=BB)
for sub in ('pocket', 'chain'):
    v, bi, basis = float_basis(sub, {**{k: 0.0 for k in geom.SUB[sub]['params']}, **c0})
    bx = box_around(sub, c0, dict(b=0.001))
    run(single(sub, bx, bi, basis), True, 'PC %s small box at Burns angles, target U+1e-5 (LP=%.6f)' % (sub, v))
    run(single(sub, bx, bi, basis, target=LB + 1e-4), False, 'NC2 %s small box at Burns angles, target L_B+1e-4' % sub)

# ---- 2. tampered leaves
lines = open(POCKET).read().splitlines()
rng = random.Random(11)
hard = [l for l in lines if json.loads(l)['slab'] == 21]
names_all = [n for n, t in geom.row_names('pocket')]
nt, nrej = 0, 0
for t in range(20):
    l = rng.choice(hard)
    d = json.loads(l)
    # pick a node certificate and replace one separation row (large dual) by a random row not in the basis
    cands = [(ei, ci) for ei, e in enumerate(d['tree']) for ci, c in enumerate(e[1])]
    ei, ci = rng.choice(cands)
    basis = d['tree'][ei][1][ci][1]
    srows = [i for i, nm in enumerate(basis) if nm.startswith('S')]
    i = rng.choice(srows)
    newrow = rng.choice([nm for nm in names_all if nm not in basis])
    old = basis[i]
    basis[i] = newrow
    fn = os.path.join(NCD, 'tamper_row_%02d.jsonl' % t)
    open(fn, 'w').write(json.dumps(d) + '\n')
    nt += 1
    if run(['--partial', 'pocket', fn], False, 'NC3.%02d basis row %s -> %s (slab 21 orth %d)' % (t, old, newrow, d['orth'])):
        nrej += 1
# header tampers
d = json.loads(hard[0])
d2 = dict(d); d2['w'] = '1/20'
fn = os.path.join(NCD, 'tamper_w.jsonl'); open(fn, 'w').write(json.dumps(d2) + '\n')
run(['--partial', 'pocket', fn], False, 'NC4a header w 1/10 -> 1/20')
d2 = dict(d); d2['target'] = str(F(LB).limit_denominator(10**15) + F(1, 10**4))
fn = os.path.join(NCD, 'tamper_target.jsonl'); open(fn, 'w').write(json.dumps(d2) + '\n')
run(['--partial', 'pocket', fn], False, 'NC4b header target U -> L_B+1e-4')
# one slab-21 root at target L_B + 1e-4 (checker override)
fn = os.path.join(NCD, 'slab21_one.jsonl'); open(fn, 'w').write(hard[0] + '\n')
run(['--partial', 'pocket', fn], True, 'PC slab-21 root verified at U')
run(['--target', repr(LB + 1e-4), '--partial', 'pocket', fn], False, 'NC4c slab-21 root, checker target L_B+1e-4')

# ---- 3. coverage / domain tampers on full files
fn = os.path.join(NCD, 'pocket_missing_root.jsonl')
open(fn, 'w').write('\n'.join(lines[:100] + lines[101:]) + '\n')
run(['--fail-fast', fn, CHAIN], False, 'NC5a pocket certificate with one root removed')
# slab swap (T3-type): the tree of a slab-0 root placed under a slab-21 label and vice versa
by = {(json.loads(l)['slab'], json.loads(l)['orth']): l for l in lines}
a = json.loads(by[(0, 5)]); b = json.loads(by[(21, 5)])
a['slab'], b['slab'] = 21, 0
sw = dict(by)
sw[(0, 5)] = json.dumps(b); sw[(21, 5)] = json.dumps(a)
fn = os.path.join(NCD, 'pocket_slab_swap.jsonl')
open(fn, 'w').write('\n'.join(sw[k] for k in sorted(sw)) + '\n')
run(['--fail-fast', fn, CHAIN], False, 'NC5b trees of roots (0,5) and (21,5) swapped')
json.dump(out, open('../runs/nc_results.json', 'w'), indent=1)
bad = [r for r in out if not r['behaved']]
print('controls: %d, misbehaved: %d; tampered basis rows rejected %d/%d' % (len(out), len(bad), nrej, nt))
sys.exit(0 if not bad else 1)
