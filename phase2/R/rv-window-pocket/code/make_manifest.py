"""make_manifest.py -- SHA-256 of every file in the reviewer's directory (rule 1)."""
import os, json, hashlib, time
D = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-window-pocket'
files = {}
for root, _, fns in os.walk(D):
    for fn in fns:
        p = os.path.join(root, fn); rel = os.path.relpath(p, D)
        if rel == 'MANIFEST.json' or '__pycache__' in rel: continue
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        files[rel] = dict(bytes=os.path.getsize(p), sha256=h)
ext = {  # external objects reviewed (read-only), hashes as observed by the reviewer
    'phase2/S1/s15-window/runs/treeWIN.json': '5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc',
    'phase2/S1/s15-window/exact/check_tree_v2_pinned.py': '9b9aebea141537f0c2b475d5cf6e28872592aaee54a007fb81cae7b72ce7da18',
    'phase2/S3/s3-repairs/b3/check_tree_v2.py': '9b9aebea141537f0c2b475d5cf6e28872592aaee54a007fb81cae7b72ce7da18',
    'phase2/S1/s15-window/exact/check_window.py': 'ac27cf106f353c16f00429143f7198716c01cb767724567f257ca85a3694d426',
    'phase2/S1/s15-window/exact/gen_window.py': '3917c9bd6a77cb8e39351228219fbca722ba0986c8c981d3f9e05493ff15f20e',
}
json.dump(dict(label='rv-window-pocket', generated=time.strftime('%Y-%m-%d %H:%M:%S'), files=files, reviewed_objects=ext),
          open(os.path.join(D, 'MANIFEST.json'), 'w'), indent=1)
print(len(files), 'files hashed')
