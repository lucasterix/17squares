"""Additional negative controls (attempt 2) for the S4.2 certificate and the second checker.
NC5c  hard-coded domain: the tree of the HARDEST slab-21 pocket root replaced by the (small) tree of the slab-0 root of the
      same orthant -> must be rejected (the checker walks its own hard-coded box, not the label's).
NC5d  the replaced (hard) tree placed at slab 0 (informational: a finer tree may legitimately certify an easier box).
NC6   a tree certified by the primary program for the NARROWER window 1/20 deg, labelled w=1/10, on the hardest slab-21
      root -> must be rejected (checker uses the hard-coded 1/10 box).
NC7a  far file with one root removed -> reject;  NC7b far file with a duplicated root -> reject.
NC8   the 0.25-deg common box: tree-coordinate box |r_j|,|d_q| <= 0.25 deg around a b where float G_X < U at some corner;
      for the branch that realises G_X < U every basis tried (centre basis, corner basis) must be rejected.
Writes runs/nc_extra.json. Exit 0 iff every control behaves."""
import sys, os, json, math, itertools, subprocess, time
from fractions import Fraction as F
sys.path.insert(0, '.')
import geom, flp, bb

D2R = math.pi/180
U = 4.675530093604550951634
BB = 50.3681187724468378772369089402
BASE = os.path.abspath('..')
CHK = BASE + '/checker/check'
NCD = BASE + '/runs/nc'
os.makedirs(NCD, exist_ok=True)
out = []


def run(args, expect_ok, name, detail='', informational=False):
    p = subprocess.run([CHK] + args, capture_output=True, text=True)
    ok = (p.returncode == 0)
    behaved = True if informational else (ok == expect_ok)
    rec = dict(name=name, expect=('INFO' if informational else ('ACCEPT' if expect_ok else 'REJECT')), exit=p.returncode,
               behaved=behaved, detail=detail, stdout=p.stdout[-400:], stderr=p.stderr[-400:])
    out.append(rec)
    print('%-62s expect %-6s exit %d -> %s' % (name, rec['expect'], p.returncode, 'OK' if behaved else 'MISBEHAVED'),
          flush=True)
    return ok


lines = open(BASE + '/cert/pocket.jsonl').read().splitlines()
recs = [json.loads(l) for l in lines]
by = {(d['slab'], d['orth']): d for d in recs}
hard = max((d for d in recs if d['slab'] == 21), key=lambda d: len(d['tree']))
o = hard['orth']
easy = by[(0, o)]
print('hardest slab-21 root: orth', o, 'nodes', len(hard['tree']), '; slab-0 same orth nodes', len(easy['tree']))
# NC5c
t = dict(hard); t['tree'] = easy['tree']
fn = NCD + '/nc5c.jsonl'; open(fn, 'w').write(json.dumps(t) + '\n')
run(['--partial', 'pocket', fn], False, 'NC5c slab-21 orth %d root carrying the slab-0 tree' % o)
# NC5d (informational)
t = dict(easy); t['tree'] = hard['tree']
fn = NCD + '/nc5d.jsonl'; open(fn, 'w').write(json.dumps(t) + '\n')
run(['--partial', 'pocket', fn], True, 'NC5d slab-0 orth %d root carrying the slab-21 tree' % o, informational=True)
# NC6: narrower window
lo, hi = bb.root_box('pocket', 21, o, F(1, 20))
st, tree, stats = bb.certify_root('pocket', lo, hi, bb.U_HI + bb.MU_P, max_nodes=20000)
print('w=1/20 primary on slab 21 orth', o, ':', st, stats['nodes'], 'nodes', flush=True)
t = dict(hard); t['tree'] = tree
fn = NCD + '/nc6.jsonl'; open(fn, 'w').write(json.dumps(t) + '\n')
run(['--partial', 'pocket', fn], False, 'NC6 w=1/20 tree (%d nodes) labelled w=1/10, slab 21 orth %d' % (stats['nodes'], o))
# NC7 far files
pf = open(BASE + '/cert/pocketfar.jsonl').read().splitlines()
cf = BASE + '/cert/chainfar.jsonl'
P, C = BASE + '/cert/pocket.jsonl', BASE + '/cert/chain.jsonl'
fn = NCD + '/nc7a.jsonl'; open(fn, 'w').write('\n'.join(pf[:10] + pf[11:]) + '\n')
run(['--fail-fast', P, C, fn, cf], False, 'NC7a pocketfar with one root removed')
fn = NCD + '/nc7b.jsonl'; open(fn, 'w').write('\n'.join(pf + [pf[3]]) + '\n')
run(['--fail-fast', P, C, fn, cf], False, 'NC7b pocketfar with a duplicated root')
# NC8 common 0.25-deg box
W25 = 0.25
for sub in ('pocket', 'chain'):
    params = geom.SUB[sub]['params']
    best = None
    for bdeg in ([BB - 0.3, BB - 0.15, BB, BB + 0.15, BB + 0.3] if sub == 'pocket' else [50.5, 50.75, 51.0]):
        for signs in itertools.product((-1, 1), repeat=len(params) - 1):
            p = dict(zip(params, [bdeg] + [s*W25 for s in signs]))
            for bi in range(2**len(geom.SUB[sub]['pp'])):
                res = flp.lp_at(sub, geom.branch_of_index(sub, bi), {k: v*D2R for k, v in p.items()})
                if res['value'] is not None and (best is None or res['value'] < best[0]):
                    best = (res['value'], bi, p, res)
    v, bi, p, res = best
    print(sub, '0.25-deg box: min corner float LP %.7f (G-U=%.2e) at b=%.3f branch %d' % (v, v - U, p['b'], bi), flush=True)
    if v >= U:
        out.append(dict(name='NC8 %s: no corner with G<U found' % sub, behaved=True, detail='%.7f' % v, expect='INFO'))
        continue
    box = {nm: (-W25, W25) for nm in params}
    box['b'] = (p['b'] - 0.005, p['b'] + 0.005)
    bases = [[res['names'][i] for i in flp.pick_basis(res['A'], res['r'], res)]]
    rc = flp.lp_at(sub, geom.branch_of_index(sub, bi), {nm: (0.0 if nm != 'b' else p['b']*D2R) for nm in params})
    if rc['value'] is not None:
        bases.append([rc['names'][i] for i in flp.pick_basis(rc['A'], rc['r'], rc)])
    for k, basis in enumerate(bases):
        args = ['--single', sub, str(bi)]
        for nm in params:
            args += [repr(box[nm][0]), repr(box[nm][1])]
        args += ['--'] + basis
        run(args, False, 'NC8 %s 0.25-deg common box, branch %d, %s basis' % (sub, bi, ['corner', 'centre'][k]),
            detail='float G at corner %.7f < U' % v)
json.dump(out, open(BASE + '/runs/nc_extra.json', 'w'), indent=1)
bad = [r for r in out if not r['behaved']]
print('extra controls: %d, misbehaved: %d' % (len(out), len(bad)))
sys.exit(0 if not bad else 1)
