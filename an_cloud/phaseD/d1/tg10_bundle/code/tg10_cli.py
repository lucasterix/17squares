"""CLI producer of a tied g10 leaf (runs in a python with python-flint >= 0.9 and highspy).
Usage: tg10_cli.py NODE.json OUTDIR TAG [--skip k,..] [--drop k,..] [--max_surv 2000] [--split_depth 3]
NODE.json = {"classes": [tied tbnb classes]}.  Writes OUTDIR/tg10_TAG.json (certificate; chains relative to OUTDIR)
and OUTDIR/chains/<sha256[:32]>.json; prints one JSON line (ok, cert, cert_sha256, binding_sha256, nsurv, cpu).
Exit 0 iff a certificate was written."""
import os, sys, json, argparse, hashlib, shutil
import tg10
ap = argparse.ArgumentParser()
ap.add_argument('node'); ap.add_argument('outdir'); ap.add_argument('tag')
ap.add_argument('--skip', default=''); ap.add_argument('--drop', default='')
ap.add_argument('--max_surv', type=int, default=2000); ap.add_argument('--split_depth', type=int, default=3)
a = ap.parse_args()
cl = json.load(open(a.node))['classes']
os.makedirs(a.outdir, exist_ok=True)
skip = [int(v) for v in a.skip.split(',') if v]; drop = [int(v) for v in a.drop.split(',') if v]
ok, rec, txt = tg10.produce(a.tag, cl, a.outdir, drop=drop, max_surv=a.max_surv, split_depth=a.split_depth,
                            g10_skip=skip, log=lambda *x: None)
shutil.rmtree(os.path.join(a.outdir, 'tmp'), ignore_errors=True)
out = dict(ok=ok, nsurv=rec.get('nsurv'), cpu=rec.get('cpu'), reason=rec.get('reason'), fail_asg=rec.get('fail_asg'))
if ok:
    fn = os.path.join(a.outdir, 'tg10_%s.json' % a.tag)
    open(fn, 'w').write(txt)
    out.update(cert=fn, cert_sha256=hashlib.sha256(txt.encode()).hexdigest(), binding_sha256=tg10.binding_sha256(cl))
print(json.dumps(out))
sys.exit(0 if ok else 1)
