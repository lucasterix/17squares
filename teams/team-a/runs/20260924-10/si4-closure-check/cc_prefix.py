#!/opt/homebrew/bin/python3
"""si4-closure-check, supplementary to item 1 (own code; NOT load-bearing: tiling + both kernels re-check each full file).
For the 3 continued jobs: the round-2 file (c14r2-merge/certs, sha256 = MERGED_R2_CERT_MANIFEST.json) decompressed is a
byte prefix of the frozen file decompressed; the old records' boxes plus the old summary 'open' T boxes tile the old
init boxes, and every NEW record box lies inside one old open box. Run from the worktree root."""
import gzip, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cc_tiling as T
MG = 'teams/team-a/runs/20260923-03/c14r2-merge'
mf = json.load(open(os.path.join(MG, 'MERGED_R2_CERT_MANIFEST.json')))['certs']['files']
old_s = {r['job']: r for r in json.load(open(os.path.join(MG, 'certs', 'mtriples_summary.json')))}
res = {}
for tag in ('0e001e11-0e111e22-0e111e22_mpm', '0e111e11-0e111e22-0e111e22_ppm', '0e111e11-0e111e22-0e111e22_ppp'):
    j = 'mtriples_04_' + tag
    po = os.path.join(MG, 'certs', j + '.jsonl.gz')
    assert T.sha(po) == mf[j + '.jsonl.gz']['sha256']
    old = gzip.open(po).read(); new = gzip.open(os.path.join(T.FZ, j + '.jsonl.gz')).read()
    no, nn = old.count(b'\n'), new.count(b'\n')
    opens = [T.box(o[0]) if isinstance(o[0][0], list) else T.box(o[:3]) for o in old_s[j]['open']]
    labels = sorted(set(str(o[-1]) for o in old_s[j]['open']))
    newboxes = [T.box(json.loads(l)['box']) for l in new[len(old):].decode().splitlines()]
    inside = all(sum(1 for B in opens if T.inside(b, B)) == 1 for b in newboxes)
    vol_ok = sum(T.vol(b) for b in newboxes) == sum(T.vol(B) for B in opens)
    res[tag] = dict(prefix=new.startswith(old), old_records=no, new_records=nn, old_open=len(opens), open_labels=labels,
                    new_inside_one_old_open=inside, new_volume_eq_old_open_volume=vol_ok)
    print(tag, res[tag], flush=True)
json.dump(res, open(os.path.join(HERE, 'cc_prefix.json'), 'w'), indent=1)
print('PREFIX', 'PASS' if all(v['prefix'] and v['new_inside_one_old_open'] and v['new_volume_eq_old_open_volume'] for v in res.values()) else 'FAIL')
