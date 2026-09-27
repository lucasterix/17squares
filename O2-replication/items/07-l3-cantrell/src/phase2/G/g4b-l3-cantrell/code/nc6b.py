"""NC6b (restarted attempt): negative controls of the TREE-WALK / COVERAGE logic of the two checkers, replacing NC6 of
nc_l3.py, which changed a split index and was ACCEPTED legitimately (the checker splits its own boxes and re-verifies
every certificate on them; the L3 certificates also hold on the re-split boxes, margin 1.59e-3).  Each modification is
applied to the FIRST root in checker order whose tree has >= 3 entries, so fail-fast stops early:
  (a) one branch certificate removed from the first node carrying certificates -> that branch stays pending -> reject;
  (b) the last tree entry deleted (tree ends early) -> reject;
  (c) a leaf's certified bound field raised by 1 (the checker must ignore claimed bounds / recompute) -> informational.
Usage: nc6b.py  (runs arch and L3)."""
import json, os, subprocess, sys, hashlib
DIR = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell'
OUT = DIR + '/runs/nc6b'
os.makedirs(OUT, exist_ok=True)
cases = [('arch', DIR + '/cert/arch_35_39.jsonl', DIR + '/checker/check_arch', lambda d: (d['i'], d['j'], d['orth'])),
         ('l3', DIR + '/cert/l3_t4950_g3600.jsonl', DIR + '/checker/check_l3', lambda d: (d['orth'],))]
res = {}
allok = True
for tag, cert, chk, key in cases:
    lines = [l for l in open(cert) if l.strip()]
    ds = [json.loads(l) for l in lines]
    order = sorted(range(len(ds)), key=lambda k: key(ds[k]))
    k0 = next(k for k in order if len(ds[k]['tree']) >= 3)
    variants = {}
    d = json.loads(lines[k0]); tc = next(t for t, e in enumerate(d['tree']) if e[1])
    d['tree'][tc][1] = d['tree'][tc][1][1:]; variants['a_branch_cert_removed'] = d
    d = json.loads(lines[k0]); d['tree'] = d['tree'][:-1]; variants['b_tree_truncated'] = d
    d = json.loads(lines[k0]); tc = next(t for t, e in enumerate(d['tree']) if e[1])
    try:
        d['tree'][tc][1][0][2] = str(float(d['tree'][tc][1][0][2]) + 1.0) if isinstance(d['tree'][tc][1][0][2], str) else d['tree'][tc][1][0][2] + 1.0
    except Exception:
        pass
    variants['c_bound_field_raised'] = d
    for nm, dv in variants.items():
        ls = list(lines); ls[k0] = json.dumps(dv) + '\n'
        fn = OUT + '/%s_%s.jsonl' % (tag, nm)
        open(fn, 'w').write(''.join(ls))
        h = hashlib.sha256(open(fn, 'rb').read()).hexdigest()
        p = subprocess.run([chk, '--fail-fast', fn], capture_output=True, text=True)
        os.remove(fn)
        msg = (p.stdout + p.stderr).strip().splitlines()
        msg = msg[-1][:200] if msg else ''
        informational = nm.startswith('c_')
        ok = (p.returncode != 0) or informational
        allok &= ok
        res['%s_%s' % (tag, nm)] = dict(rc=p.returncode, msg=msg, root=key(ds[k0]), sha256=h, ok=ok, informational=informational)
        print('%s %s (root %s): rc %d -> %s | %s' % (tag, nm, key(ds[k0]), p.returncode,
              'informational' if informational else ('BEHAVES (rejected)' if p.returncode != 0 else 'FAILS (accepted!)'), msg), flush=True)
json.dump(res, open(DIR + '/runs/nc6b.json', 'w'), indent=1)
print('EXIT', 0 if allok else 1)
sys.exit(0 if allok else 1)
