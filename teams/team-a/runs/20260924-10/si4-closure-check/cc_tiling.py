#!/opt/homebrew/bin/python3
"""si4-closure-check item 5 (+ own leaf count, + derived-file relation for item 3). Own code; exact Fractions.
Run from the worktree root:
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-10/si4-closure-check/cc_tiling.py singles
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-10/si4-closure-check/cc_tiling.py job <tag> [<tag> ...]
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-10/si4-closure-check/cc_tiling.py derived
'singles': for the 24 si-4 msingles (merged c14r2 certs, bytes checked against MERGED_R2_CERT_MANIFEST.json), the
  certified 1-D leaf intervals plus the summary's open intervals partition [1/128, 20711/50000] exactly (sorted,
  contiguous, positive lengths, no overlap); the F-domain of (cell, sign) is the list of open intervals.
  Writes cc_fdomains.json.
'job <tag>': for frozen triple mtriples_04_<tag>: (a) init_boxes (summary) == product of the three slot F-domains
  (as sets, no duplicates); (b) every record box has positive volume and lies in exactly one init box;
  (c) record boxes in the same init box have pairwise disjoint interiors; (d) per init box the volumes sum to the
  init box volume.  (b)-(d) imply the closed record boxes cover every init box (a finite union of closed boxes of full
  measure in a closed box is the whole box), i.e. an exact tiling of the product of the F-domains.  Also counts
  the Farkas/empty leaves ('f'/'e' nodes, recursing through 'b' options and 'z' splits) and compares to the summary.
  Writes cc_tile_<tag>.json.
'derived': for the 3 derived jobs, compares (sorted) record boxes with the perm [0,2,1] image of the source boxes,
  and init_boxes/signs/regions likewise. Writes cc_derived.json."""
import gzip, hashlib, itertools, json, os, sys
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
FZ = 'teams/team-a/runs/20260924-06/c14r3-moving/work4/certs'
MG = 'teams/team-a/runs/20260923-03/c14r2-merge'
MMIN, MMAX = Q(1, 128), Q(41422, 100000)
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def iv(x): return (Q(x[0]), Q(x[1]))
def box(b): return tuple(iv(x) for x in b)
def vol(b):
    v = Q(1)
    for a, c in b: v *= (c - a)
    return v
def inside(b, B): return all(B[i][0] <= b[i][0] and b[i][1] <= B[i][1] for i in range(len(b)))
def overlap(b, c): return all(max(b[i][0], c[i][0]) < min(b[i][1], c[i][1]) for i in range(len(b)))
def singles():
    mf = json.load(open(os.path.join(MG, 'MERGED_R2_CERT_MANIFEST.json')))['certs']['files']
    assert sha(os.path.join(MG, 'certs', 'msingles_summary.json')) == mf['msingles_summary.json']['sha256']
    assert sha(os.path.join(FZ, 'msingles_summary.json')) == mf['msingles_summary.json']['sha256']
    S = [r for r in json.load(open(os.path.join(MG, 'certs', 'msingles_summary.json'))) if int(r['si']) == 4]
    assert len(S) == 24
    fd, labels = {}, set()
    for r in S:
        p = os.path.join(MG, 'certs', r['job'] + '.jsonl.gz')
        assert sha(p) == mf[r['job'] + '.jsonl.gz']['sha256'], r['job']
        leaves = [iv(json.loads(l)['box'][0]) for l in gzip.open(p, 'rt')]
        assert len(leaves) == int(r['boxes']), r['job']
        opens = []
        for o in r['open']:
            labels.add(o[1]); opens.append(iv(o[0]))
        allv = sorted(leaves + opens)
        assert allv[0][0] == MMIN and allv[-1][1] == MMAX, r['job']
        for (a, b), (c, d) in zip(allv, allv[1:]):
            assert b == c, ('gap/overlap', r['job'], b, c)
        assert all(a < b for a, b in allv)
        key = (tuple(r['regions'][0]), r['signs'][0])
        fd[json.dumps(key)] = [[str(a), str(b)] for a, b in sorted(opens)]
    json.dump({'fdomains': fd, 'open_labels': sorted(labels)}, open(os.path.join(HERE, 'cc_fdomains.json'), 'w'), indent=0)
    print('SINGLES PARTITION OK', len(fd), 'open labels', sorted(labels),
          'nonempty F-domains', sum(1 for v in fd.values() if v))
def count_leaves(t):
    n, z, st = 0, 0, [t]
    while st:
        x = st.pop()
        if 'f' in x or 'e' in x:
            n += 1
        elif 'z' in x:
            z += 1; st.append(x['lo']); st.append(x['hi'])
        else:
            st.extend(x['c'].values())
    return n, z
def job(tag):
    j = 'mtriples_04_' + tag
    fdj = json.load(open(os.path.join(HERE, 'cc_fdomains.json')))['fdomains']
    fd = {k: [iv(x) for x in v] for k, v in fdj.items()}
    s = [r for r in json.load(open(os.path.join(FZ, 'mtriples_summary.json'))) if r['job'] == j]
    assert len(s) == 1; s = s[0]
    slots = [fd[json.dumps((tuple(s['regions'][q]), s['signs'][q]))] for q in range(3)]
    expect = set(itertools.product(*slots))
    init = [box(b) for b in s['init_boxes']]
    res = {'job': j, 'init_eq_product': set(init) == expect and len(init) == len(expect)}
    tot_init = sum(vol(b) for b in init)
    groups = {i: [] for i in range(len(init))}
    nrec = leaves = zs = 0
    bad_in = []
    for line in gzip.open(os.path.join(FZ, j + '.jsonl.gz'), 'rt'):
        r = json.loads(line); b = box(r['box']); nrec += 1
        assert len(b) == 3 and all(a < c for a, c in b), ('degenerate box', b)
        hit = [i for i, B in enumerate(init) if inside(b, B)]
        if len(hit) != 1: bad_in.append(str(b)); continue
        groups[hit[0]].append(b)
        n, z = count_leaves(r['tree']); leaves += n; zs += z
    ov = 0; volbad = 0
    for i, bs in groups.items():
        if sum(vol(b) for b in bs) != vol(init[i]): volbad += 1
        bs.sort()
        for a in range(len(bs)):
            for c in range(a + 1, len(bs)):
                if bs[c][0][0] >= bs[a][0][1]: break
                if overlap(bs[a], bs[c]): ov += 1
    res.update(records=nrec, summary_boxes=int(s['boxes']), leaves=leaves, zsplits=zs,
               summary_leaves=int(s['farkas_leaves']), not_in_exactly_one_init=len(bad_in), overlaps=ov,
               init_boxes_volume_mismatch=volbad, empty_init_boxes=sum(1 for v in groups.values() if not v),
               init_total_volume=str(tot_init))
    res['TILING_OK'] = (res['init_eq_product'] and not bad_in and ov == 0 and volbad == 0 and nrec == res['summary_boxes']
                        and leaves == res['summary_leaves'])
    json.dump(res, open(os.path.join(HERE, 'cc_tile_' + tag + '.json'), 'w'), indent=1)
    print(tag, 'TILING OK' if res['TILING_OK'] else 'TILING FAIL', {k: v for k, v in res.items() if k not in ('job',)}, flush=True)
def derived():
    S = {r['job']: r for r in json.load(open(os.path.join(FZ, 'mtriples_summary.json')))}
    out = {}
    for j, r in S.items():
        d = r.get('derived')
        if not d or not os.path.exists(os.path.join(FZ, j + '.jsonl.gz')): continue   # round-2 derived records live in c14r2-merge
        src = S[d['from']]; P = d['perm']
        assert P == [0, 2, 1] and d.get('map') == 'none'
        ok_meta = (r['regions'] == [src['regions'][p] for p in P] and r['signs'] == [src['signs'][p] for p in P]
                   and sorted(box(b) for b in r['init_boxes']) == sorted(tuple(box(b)[p] for p in P) for b in src['init_boxes']))
        bs = sorted(box(json.loads(l)['box']) for l in gzip.open(os.path.join(FZ, j + '.jsonl.gz'), 'rt'))
        bsrc = sorted(tuple(box(json.loads(l)['box'])[p] for p in P) for l in gzip.open(os.path.join(FZ, d['from'] + '.jsonl.gz'), 'rt'))
        same_bytes = sha(os.path.join(FZ, j + '.jsonl.gz')) == sha(os.path.join(FZ, d['from'] + '.jsonl.gz'))
        out[j] = {'from': d['from'], 'meta_permuted': ok_meta, 'boxes_are_permuted_source_boxes': bs == bsrc,
                  'n': len(bs), 'bytes_identical_to_source': same_bytes,
                  'same_order_free_key_as_source': sorted(zip(map(tuple, r['regions']), r['signs'])) == sorted(zip(map(tuple, src['regions']), src['signs']))}
        print(j.split('_', 2)[2], out[j], flush=True)
    json.dump(out, open(os.path.join(HERE, 'cc_derived.json'), 'w'), indent=1)
    print('DERIVED CHECK', 'PASS' if all(v['meta_permuted'] and v['boxes_are_permuted_source_boxes'] and not v['bytes_identical_to_source'] for v in out.values()) and len(out) == 3 else 'FAIL')
if __name__ == '__main__':
    if sys.argv[1] == 'singles': singles()
    elif sys.argv[1] == 'job':
        for t in sys.argv[2:]: job(t)
    elif sys.argv[1] == 'derived': derived()
