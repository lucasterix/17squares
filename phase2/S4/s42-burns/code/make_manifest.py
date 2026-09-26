"""MANIFEST.json (SHA-256 of every certificate, witness, code and data file) + tex/tables_files.tex."""
import hashlib, json, os, time

D = os.path.abspath('..')
SKIP_DIRS = {'__pycache__', 'build'}
KEY = ['cert/pocket.jsonl', 'cert/chain.jsonl', 'cert/pocketfar.jsonl', 'cert/chainfar.jsonl',
       'checker/check.cpp', 'code/geom.py', 'code/rig.py', 'code/flp.py', 'code/bb.py', 'runs/check_main.log',
       'runs/nc_results.json', 'runs/nc_extra.json', 'runs/nc_primary.json', 'code/nc_all.py', 'code/nc_extra.py']


def sha(fn):
    h = hashlib.sha256()
    with open(fn, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


files = {}
for root, dirs, fs in os.walk(D):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for fn in sorted(fs):
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, D)
        if rel in ('MANIFEST.json',) or fn.endswith('.pyc') or fn == '.DS_Store':
            continue
        files[rel] = dict(sha256=sha(p), bytes=os.path.getsize(p))
json.dump(dict(created=time.strftime('%Y-%m-%d %H:%M:%S %Z'), label='p2-s42-burns', files=files),
          open(os.path.join(D, 'MANIFEST.json'), 'w'), indent=1, sort_keys=True)
with open(os.path.join(D, 'tex/tables_files.tex'), 'w') as f:
    f.write('\\begin{center}\\small\\begin{tabular}{lrl}\\toprule\nfile & bytes & SHA-256 (first 20 hex)\\\\\\midrule\n')
    for k in KEY:
        if k in files:
            f.write('\\texttt{%s} & %d & \\texttt{%s}\\\\\n' % (k.replace('_', '\\_'), files[k]['bytes'], files[k]['sha256'][:20]))
    f.write('\\bottomrule\\end{tabular}\\end{center}\n')
    f.write('\\noindent All files with full hashes: \\texttt{MANIFEST.json} (%d entries).\n' % len(files))
print('manifest entries:', len(files))
