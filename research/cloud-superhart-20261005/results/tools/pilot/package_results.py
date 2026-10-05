"""Übernahme der Pilotbelege nach results/ (Cloud-Lauf 05.10.2026).

Kopiert für den Pilotteilbaum PREFIX: aktuellen Baum (JSON), alle in diesem Lauf neu erzeugten Zustände unter PREFIX (gzip,
SHA-256 von Original und gz), Schrittlogs (RESULT-Zeilen), alle frischen Prüfungen (Zertifikat und JS-Eingabe gzip; Python-,
JS-Ausgabe und Abgleich im Klartext) und den frischen Teilbaum-Replay; schreibt MANIFEST.json mit SHA-256 jeder Datei.
usage: source work/env.sh; python package_results.py TREE FAM RID PREFIX OUTDIR"""
import os, sys, json, gzip, shutil, hashlib, glob, time
tree_dir, fam, rid, prefix, outdir = sys.argv[1:6]
W = os.environ['CLOUD_WORK']; S = os.path.join(os.environ['CLOUD_RUNTIME'], 'phase2/F/schranke', tree_dir)
inside = lambda n: n == prefix or n.startswith(prefix + '.')
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
os.makedirs(outdir, exist_ok=True)
for d in ('states', 'logs', 'fresh'): os.makedirs(os.path.join(outdir, d), exist_ok=True)
man = dict(kind='cloud_pilot_package', tree=tree_dir, fam=fam, root=rid, prefix=prefix, t=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), files=[])
def add(src, rel, gz=False):
    dst = os.path.join(outdir, rel + ('.gz' if gz else ''))
    if gz:
        with open(src, 'rb') as a, gzip.GzipFile(dst, 'wb', mtime=0) as b: shutil.copyfileobj(a, b)
    else:
        shutil.copyfile(src, dst)
    man['files'].append(dict(path=os.path.relpath(dst, outdir), source=os.path.relpath(src, os.environ['CLOUD_RUNTIME']) if src.startswith(os.environ['CLOUD_RUNTIME']) else os.path.relpath(src, W),
                             sha256=sha(src), stored_sha256=sha(dst), gzip=gz))
tj = os.path.join(S, 'state', 'tree_%s_%s.json' % (fam, rid)); add(tj, 'tree_%s_%s.json' % (fam, rid))
snap = json.load(open(os.path.join(W, 'pilot', 'tree_%s_%s.snapshot.json' % (fam, rid))))
for st in sorted(glob.glob(os.path.join(S, 'state', '%s_%s*.pkl' % (fam, prefix)))):
    b = os.path.basename(st); nid = b[len(fam) + 1:].rsplit('_', 1)[0]
    if inside(nid) and os.path.getmtime(st) > os.path.getmtime(os.path.join(W, 'PREPARE_REPORT.json')):
        add(st, 'states/' + b, gz=True)
for lg in sorted(glob.glob(os.path.join(S, 'logs', '*.log'))):
    b = os.path.basename(lg)
    if any(('_%s_%s' % (fam, prefix)) in b for _ in [0]) and os.path.getmtime(lg) > os.path.getmtime(os.path.join(W, 'PREPARE_REPORT.json')):
        add(lg, 'logs/' + b)
add(os.path.join(S, 'logs', 'tree_%s_%s.log' % (fam, rid)), 'logs/tree_%s_%s.log' % (fam, rid))
F = os.path.join(W, 'fresh', tree_dir)
for fj in sorted(glob.glob(os.path.join(F, '*_fresh.json'))):
    q = json.load(open(fj))
    if not inside(q.get('node', '')): continue
    b = q['base']
    add(fj, 'fresh/%s_fresh.json' % b)
    for suf, gz in (('_cert.json', True), ('_cert_js.json', True), ('_verify.json', False), ('_js_out.json', False)):
        p = os.path.join(F, b + suf)
        if os.path.exists(p): add(p, 'fresh/' + b + suf, gz=gz)
rp = os.path.join(F, 'subtree_%s_replay.json' % prefix)
if os.path.exists(rp): add(rp, 'fresh/subtree_%s_replay.json' % prefix)
json.dump(man, open(os.path.join(outdir, 'MANIFEST.json'), 'w'), indent=1)
print('files', len(man['files']), 'bytes', sum(os.path.getsize(os.path.join(outdir, f['path'])) for f in man['files']))
