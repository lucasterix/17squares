"""SHA-256 of every file of the deliverable (cert/, data/, code/, checker/, tex/, logs/, STATE.md, RESULT.md) and of the
read-only inputs used (S1.6 code copied, e1_exact.json)."""
import hashlib, os, json, time
root = '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/E/le5a-e1-angular'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
out = {'generated': time.strftime('%Y-%m-%d %H:%M:%S'), 'files': {}, 'inputs': {}}
for sub in ('cert', 'data', 'code', 'checker', 'tex', 'logs'):
    for dp, dn, fn in os.walk(os.path.join(root, sub)):
        if '__pycache__' in dp: continue
        for f in sorted(fn):
            p = os.path.join(dp, f)
            out['files'][os.path.relpath(p, root)] = dict(sha256=sha(p), bytes=os.path.getsize(p))
for f in ('STATE.md', 'RESULT.md'):
    p = os.path.join(root, f)
    if os.path.exists(p): out['files'][f] = dict(sha256=sha(p), bytes=os.path.getsize(p))
for p in ('/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase1/shared/e1_exact.json',
          '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/S1/s16-e1open/code/word.py',
          '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/S1/s16-e1open/code/rig.py',
          '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/S1/s16-e1open/code/flp.py',
          '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/S1/s16-e1open/tex/e1_open.tex',
          '/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/S1/s13-semi/tex/semi_e1.tex'):
    out['inputs'][p] = sha(p)
json.dump(out, open(os.path.join(root, 'MANIFEST.json'), 'w'), indent=1)
print('manifest', len(out['files']), 'files')
