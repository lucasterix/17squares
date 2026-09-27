"""rv-bisector: MANIFEST.json with SHA-256 of every file in this dir (plus the hashes of deleted tampered files)."""
import hashlib, os, json, time
R = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector'
files = {}
for root, dirs, fns in os.walk(R):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for fn in fns:
        p = os.path.join(root, fn)
        if fn == 'MANIFEST.json':
            continue
        files[os.path.relpath(p, R)] = dict(sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(), bytes=os.path.getsize(p))
deleted = json.load(open(R + '/runs/nc/tampered_hashes.json'))
m = dict(created=time.strftime('%Y-%m-%d %H:%M:%S'), label='rv-bisector', dir=R, files=files,
         deleted_after_use={k: v for k, v in deleted.items() if not v['kept']},
         reviewed_object_hashes_verified='g4b MANIFEST.json entries for the 3 cert files, 3 checker sources, 3 binaries, 2 geometries, 3 primaries: all MATCH (see REVIEW.md)')
json.dump(m, open(R + '/MANIFEST.json', 'w'), indent=1)
print('MANIFEST.json:', len(files), 'files,', len(m['deleted_after_use']), 'deleted-file hashes')
