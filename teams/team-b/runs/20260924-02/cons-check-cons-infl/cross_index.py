"""Cross-check the producer's exact/INDEX*.json against results_exact.json, NEAR_U coverage,
and numeric originals (NEAR_U lines) against the exact/*_numeric*.json copies. Writes cross_index.json."""
import json, glob, os, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
OBJ = HERE.parent / 'cons-infl'
BS = chr(92)
r = json.loads((HERE / 'results_exact.json').read_text(encoding='utf-8'))
out = {}
for idxf in ['exact/INDEX.json', 'exact/INDEX_v2.json']:
    d = json.loads((OBJ / idxf).read_text(encoding='utf-8'))
    mism = []; classes = collections.Counter()
    for e in d['decisions']:
        classes[e['class']] += 1
        key = e['exact'].replace(BS, '/')
        v = r.get(key)
        if v is None:
            mism.append((e['id'], 'missing')); continue
        if (v['sha256'] != e['exact_sha256'] or v['own_L'] != e['L_exact'] or v['master_cmpU'] != e['master_comparison']
                or e['master_geometry'] != 'PASS' or e['own_check']['cmpU'] != 'greater'):
            mism.append((e['id'], 'mismatch'))
    out[idxf] = {'n': len(d['decisions']), 'classes': dict(classes), 'mismatch': mism}
idx = json.loads((OBJ / 'exact/INDEX.json').read_text(encoding='utf-8'))['decisions']
idx2 = json.loads((OBJ / 'exact/INDEX_v2.json').read_text(encoding='utf-8'))['decisions']
src = collections.defaultdict(list)
byid = {}
for e in idx + idx2:
    byid[e['id']] = e
    s = e['source']
    if 'file' in s and s['file'].replace(BS, '/').startswith('NEAR_U'):
        src[(s['file'].replace(BS, '/'), s['line'])].append(e['id'])
tot = 0; missing = []; rawmissing = []; numeric_mismatch = []; nrunner = 0
for f in sorted(glob.glob(str(OBJ / 'NEAR_U' / '*.jsonl'))):
    rel = 'NEAR_U/' + os.path.basename(f)
    lines = Path(f).read_text(encoding='utf-8').splitlines()
    for i, l in enumerate(lines, 1):
        tot += 1
        rec = json.loads(l)
        ids = src.get((rel, i), [])
        v1 = [x for x in ids if not x.startswith('RAW_')]
        raw = [x for x in ids if x.startswith('RAW_')]
        if not v1:
            missing.append((rel, i))
        if 'raw_container1' in rec:
            nrunner += 1
            if not raw:
                rawmissing.append((rel, i))
        # numeric originals: exported numeric copy must equal the NEAR_U line
        for x in v1:
            num = json.loads((OBJ / byid[x]['numeric'].replace(BS, '/')).read_text(encoding='utf-8'))
            orig = rec.get('config') or rec.get('config_unit_repaired')
            if num['squares'] != orig['squares'] or num['L'] != orig['L']:
                numeric_mismatch.append((x, 'v1'))
        for x in raw:
            num = json.loads((OBJ / byid[x]['numeric_raw'].replace(BS, '/')).read_text(encoding='utf-8'))
            if num['raw_container1'] != rec['raw_container1']:
                numeric_mismatch.append((x, 'raw'))
out['NEAR_U'] = {'records': tot, 'runner_records': nrunner, 'slp_records': tot - nrunner,
                 'without_v1_decision': missing, 'runner_without_raw_decision': rawmissing,
                 'numeric_copy_mismatch': numeric_mismatch}
frozen = [p for p in glob.glob(str(OBJ / 'FROZEN' / '*')) if os.path.getsize(p) > 0]
out['FROZEN_nonempty_files'] = [os.path.basename(p) for p in frozen]
Path(HERE / 'cross_index.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
print(json.dumps(out, indent=1)[:3000])
