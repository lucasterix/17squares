"""cons-frame retention negative-control check, version retention_control_v4_check (own code; stdlib; never run with
-O).  Checks the outputs of `--retentionControl` (tools/retention_inject_v1.py injections) for runner fe_search_v4.js
and comparator/cons_free_search_ret_v1.js, i.e. the CONSTRUCTION_RULES_v2 section 1 negative controls run through each
runner's own per-start pipeline finishStart():
  R1  U_FLOAT - 1e-12 (case A) is retained in FROZEN and U_FLOAT + 5e-7 (case B) in NEAR_U (rules v2 wording);
  R2  every case's record class and numeric-stage class are as expected; the clear case D writes nothing;
  R3  RAW RETENTION: every retained record holds the raw numeric original BEFORE repair/dilation ('mbh_end' and
      'numeric' stages) ALONGSIDE the repaired/dilated export ('repaired' stage with its export config); the raw
      configuration equals the injected binary64 state exactly (mbh_end always; numeric too when polish is off);
  R4  the start log (starts.jsonl) records the raw numeric original (config_numeric_raw) equal to the lineage's numeric stage;
  S   sensitivity (emulation of the v1-v3 call sites: retain_v1 applied to the repaired and SLP outputs only): the
      same injections would have lost the raw numeric original in every retained case, would have stored case A only as
      NEAR_U (the FROZEN apparent-improvement state lost), and would have retained nothing for case C.
usage: python tools/retention_control_v4_check.py OUT.json INJECTIONS.json RUNDIR [RUNDIR ...]
"""
import glob
import json
import os
import sys

U_FLOAT = 4.675530093604551


def cls_v1(L, w, p):  # lib/retain_v1.js classify (same thresholds as retain_v2)
    if L < U_FLOAT:
        return 'FROZEN'
    if L <= U_FLOAT + 1e-6:
        return 'NEAR_U'
    if (-1e-9 < w < 0) or (-1e-9 < p < 0):
        return 'NEAR_U'
    return None


def cfg_floats(c):
    return float(c['L']), [v for s in c['squares'] for v in (float(s['x']), float(s['y']), float(s['theta']))]


def main():
    out_path, inj_path = sys.argv[1], sys.argv[2]
    inj = json.load(open(inj_path, encoding='utf-8'))
    res = {'tool': 'tools/retention_control_v4_check.py', 'injections': inj_path.replace(os.sep, '/'), 'runners': []}
    all_ok = True
    for rd in sys.argv[3:]:
        logs = {}
        for line in open(os.path.join(rd, 'starts.jsonl'), encoding='utf-8'):
            r = json.loads(line)
            logs[r['case']] = r
        rr = {'run_dir': rd.replace(os.sep, '/'), 'cases': [], 'ok': True}
        for c in inj['cases']:
            files = sorted(glob.glob(os.path.join(rd, 'retained', '*', 'CONTROL_%s*.json' % c['id'])))
            e = c['expect']
            row = {'case': c['id'], 'files': [os.path.relpath(f, rd).replace(os.sep, '/') for f in files]}
            ok = True
            if e['record_class'] is None:
                ok = ok and not files and 'retained' not in logs[c['id']]
                row['nothing_retained'] = not files
            else:
                ok = ok and len(files) == 1
                rec = json.load(open(files[0], encoding='utf-8')) if files else {}
                st = {s['stage']: s for s in rec.get('lineage', [])}
                row['record_class'] = rec.get('retention_class')
                row['stage_classes'] = rec.get('stage_classes')
                ok = ok and rec.get('retention_class') == e['record_class']
                if 'numeric_class' in e:
                    ok = ok and st.get('numeric', {}).get('stage_class') == e['numeric_class']
                # R3 raw original alongside the repaired export
                raw_present = 'mbh_end' in st and 'numeric' in st and 'repaired' in st and 'export_config' in st['repaired']
                Lm, zm = cfg_floats(st['mbh_end']['config']) if 'mbh_end' in st else (None, None)
                mbh_equal = (Lm == c['L'] and zm == c['z'])
                num_equal = None
                if not c['production']:
                    Ln, zn = cfg_floats(st['numeric']['config'])
                    num_equal = (Ln == c['L'] and zn == c['z'])
                row.update({'raw_original_alongside_repaired': raw_present, 'mbh_end_equals_injection_bitwise': mbh_equal,
                            'numeric_equals_injection_bitwise': num_equal})
                ok = ok and raw_present and mbh_equal and (num_equal is None or num_equal)
                # R4 log
                lg = logs[c['id']]
                row['log_config_numeric_raw_equal'] = lg.get('config_numeric_raw') == st['numeric']['config']
                ok = ok and row['log_config_numeric_raw_equal']
                # S: emulation of the v1-v3 call sites (retain_v1 on repaired and slp only)
                v3 = {}
                for sname in ('repaired', 'slp'):
                    if sname in st:
                        v3[sname] = cls_v1(st[sname]['L_float'], st[sname]['min_wall'], st[sname]['min_pair'])
                v3cls = 'FROZEN' if 'FROZEN' in v3.values() else ('NEAR_U' if 'NEAR_U' in v3.values() else None)
                row['v1_v3_emulation'] = {'stage_classes': v3, 'record_class': v3cls, 'raw_numeric_original_retained': False,
                                          'class_downgraded_or_lost': v3cls != rec.get('retention_class')}
            row['ok'] = ok
            rr['ok'] = rr['ok'] and ok
            rr['cases'].append(row)
        byid = {r['case']: r for r in rr['cases']}
        rr['R1_below_U_frozen'] = byid['A_below_U'].get('record_class') == 'FROZEN'
        rr['R1_near_U_retained'] = byid['B_near_U'].get('record_class') == 'NEAR_U'
        rr['S_v3_would_downgrade_A'] = byid['A_below_U']['v1_v3_emulation']['record_class'] != 'FROZEN'
        rr['S_v3_would_lose_C'] = byid['C_residual']['v1_v3_emulation']['record_class'] is None
        rr['ok'] = rr['ok'] and rr['R1_below_U_frozen'] and rr['R1_near_U_retained']
        all_ok = all_ok and rr['ok']
        res['runners'].append(rr)
    res['all_ok'] = all_ok
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
        f.write('\n')
    for rr in res['runners']:
        print(rr['run_dir'], 'ok', rr['ok'], 'R1', rr['R1_below_U_frozen'], rr['R1_near_U_retained'], 'S', rr['S_v3_would_downgrade_A'], rr['S_v3_would_lose_C'])
    print('all_ok', all_ok)


if __name__ == '__main__':
    main()
