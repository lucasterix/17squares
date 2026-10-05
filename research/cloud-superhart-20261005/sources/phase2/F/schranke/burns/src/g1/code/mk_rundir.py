"""mk_rundir.py TAG OUTDIR: tbnb rundir whose root is the pilot sibling TAG (classes verbatim from sb3's replay)."""
import json, sys, os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag, out = sys.argv[1], sys.argv[2]
s = json.load(open(os.path.join(G, 'data', 'siblings.json')))[tag]
os.makedirs(out, exist_ok=True)
json.dump(dict(description='g1 pilot: sibling %s (%s) as root' % (s['id'], tag), classes=s['classes'], res_pos=0.05, res_deg=2.0),
          open(os.path.join(out, 'root.json'), 'w'))
print(out)
