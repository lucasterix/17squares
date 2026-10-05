"""assemble a check_cover manifest from a prod.py run: mkman.py SPEC.json RUN.jsonl OUT_MANIFEST.json"""
import sys, json, hashlib
sp = json.load(open(sys.argv[1]))
roots = [json.loads(l) for l in open(sys.argv[2])]
ref = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/data/burns_F2_exact.json'
man = dict(ref=ref, ref_sha256=hashlib.sha256(open(ref, 'rb').read()).hexdigest(), pocket=[3, 14, 11, 10, 16, 13, 9, 4],
           spec=sp, roots=[dict(root=r['root'], tree=r['tree']) for r in roots])
json.dump(man, open(sys.argv[3], 'w'), indent=0)
print(len(roots), 'roots')
