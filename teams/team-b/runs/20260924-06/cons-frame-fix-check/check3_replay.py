"""Item 3 (cons-frame-fix-check): own replays of recorded starts through the repaired runners (real search paths).

Starts chosen by the checker (not among the producer's seven replays):
  R1 pilot 1, E1 stratum, feu, seed 993, start 4  (fe_search_v2 batch)  -> fe_search_v4 --compat v2
  R2 pilot 0, L2 stratum 2,2,2,1/1111, feu, seed 992, start 0 (fe_search_v1 batch) -> fe_search_v4 --compat v1
  R3 CMP1 insert, seed 4603, start 0 (cons-obst comparator batch; reached 4.6776483) -> cons_free_search_ret_v1
  R4 CENSUS1 K6, seed 6106, start 17 (fe_search_v3 batch; numeric residual -1.9e-13 but NOT retained by v3 because
     only the dilated repair was classified) -> fe_search_v4 --compat v3
For each: the new start record must equal the recorded one on every recorded field except timing ('ms', 'slp_ms') and
the runner version string ('version': fe_search_v4 instead of v1/v2); the only new
fields allowed are compat/retained/config_numeric_raw/core_band_deg/core_band_max_deg.  The start must be retained with
a lineage whose 'numeric' stage is the raw pre-dilation original (L equal to the recorded L_numeric, config equal to
config_numeric_raw) and whose 'repaired' stage export equals the recorded dilated export 'config'.
Replay: python check3_replay.py   (writes ret/replay/ and ret/replay_check.json; about 1 CPU-min)
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-05', 'cons-frame'))
OBST = os.path.normpath(os.path.join(HERE, '..', '..', '20260924-04', 'cons-obst'))
OUT = os.path.join(HERE, 'ret', 'replay')
NEW_OK = {'compat', 'retained', 'config_numeric_raw', 'core_band_deg', 'core_band_max_deg'}
CASES = [
    ('R1_pilot1_feu_s4', os.path.join(PROD, 'smoke', 'pilot1_e1_feu', 'starts.jsonl'), 4,
     ['node', os.path.join(PROD, 'fe_search_v4.js'), '--compat', 'v2', '--stratum', '2,1,1,2/1111', '--family', 'feu',
      '--seed', '993', '--first', '4', '--starts', '1', '--tag', 'CHK_P1']),
    ('R2_pilot0_l2_s0', os.path.join(PROD, 'smoke', 'pilot0_l2_feu', 'starts.jsonl'), 0,
     ['node', os.path.join(PROD, 'fe_search_v4.js'), '--compat', 'v1', '--stratum', '2,2,2,1/1111', '--family', 'feu',
      '--seed', '992', '--first', '0', '--starts', '1', '--tag', 'CHK_P0L2']),
    ('R3_cmp1_insert_s0', os.path.join(OBST, 'campaigns', 'CMP1', 'insert', 'starts.jsonl'), 0,
     ['node', os.path.join(PROD, 'comparator', 'cons_free_search_ret_v1.js'), '--seed', '4603', '--family', 'insert',
      '--first', '0', '--starts', '1', '--L0', '4.90', '--mode', 'cont', '--moveset', 'v1', '--slpBelow', '4.70', '--tag', 'CHK_CMP']),
    ('R4_census1_K6_s17', os.path.join(PROD, 'census1', 'K6', 'starts.jsonl'), 17,
     ['node', os.path.join(PROD, 'fe_search_v4.js'), '--compat', 'v3', '--stratum', '2,1,1,2/1111', '--family', 'feu',
      '--seed', '6106', '--first', '17', '--starts', '1', '--coreBand', '10', '--coreBandMax', '34', '--tag', 'CHK_K6']),
]


def recorded(path, start):
    for ln in open(path, encoding='utf-8'):
        if ln.strip():
            r = json.loads(ln)
            if r['start'] == start:
                return r
    raise RuntimeError('start not found')


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    res = {'cases': {}, 'all_ok': True}
    for name, path, start, cmd in CASES:
        od = os.path.join(OUT, name)
        p = subprocess.run(cmd + ['--out', od, '--quiet'], capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(name + ' failed: ' + p.stderr)
        new = [json.loads(l) for l in open(os.path.join(od, 'starts.jsonl'), encoding='utf-8') if l.strip()][0]
        old = recorded(path, start)
        diffs = sorted(k for k in set(old) | set(new)
                       if k not in ('ms', 'slp_ms', 'version') and not (k in NEW_OK and k not in old) and old.get(k) != new.get(k))
        extra = sorted(k for k in set(new) - set(old))
        row = {'version_old_new': [old.get('version'), new.get('version')]}
        row.update({'recorded_file': os.path.relpath(path, HERE).replace(os.sep, '/'), 'diff_fields': diffs,
               'new_fields': extra, 'L_numeric': new.get('L_numeric'), 'L_repaired': new.get('L_repaired'),
               'L_slp': new.get('L_slp'), 'retained': new.get('retained')})
        ok = not diffs and set(extra) <= NEW_OK
        ret = new.get('retained')
        if ret:
            rec = json.load(open(os.path.join(od, 'retained', ret['file']), encoding='utf-8'))
            st = {s['stage']: s for s in rec['lineage']}
            num = st.get('numeric')
            rep = st.get('repaired')
            row['stage_classes'] = rec['stage_classes']
            row['numeric_L_equals_recorded_L_numeric'] = num is not None and num['L_float'] == old['L_numeric']
            row['numeric_config_equals_config_numeric_raw'] = num is not None and num['config'] == new['config_numeric_raw']
            row['repaired_export_equals_recorded_config'] = rep is not None and rep.get('export_config') == old['config']
            row['numeric_L_parse'] = num is not None and float(num['config']['L']) == old['L_numeric']
            ok &= all(row[k] for k in ('numeric_L_equals_recorded_L_numeric', 'numeric_config_equals_config_numeric_raw',
                                       'repaired_export_equals_recorded_config', 'numeric_L_parse'))
            row['record_meta'] = {k: rec[k] for k in rec if k not in ('lineage', 'config')}
        else:
            ok = False
        row['ok'] = bool(ok)
        res['all_ok'] &= bool(ok)
        res['cases'][name] = row
        print(name, 'ok' if ok else 'FAIL', 'diffs', diffs, 'retained', ret and ret['cls'], row.get('stage_classes'))
    with open(os.path.join(HERE, 'ret', 'replay_check.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    print('all_ok', res['all_ok'])
    return 0 if res['all_ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
