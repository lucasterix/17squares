"""Item 3 (cons-frame-fix-check): verify the retention negative-control outputs of both runners.

For every injected case and each runner output directory:
  * the retained class equals the expected class (FROZEN for side < U_float, NEAR_U for [U_float, U_float+1e-6] or a
    residual in (-1e-9, 0), nothing for the clear case);
  * the record holds the raw numeric original BEFORE dilation (stage 'numeric'), and for non-production cases the
    stages 'mbh_end' and 'numeric' equal the injected binary64 values bit for bit (17-digit strings re-parsed);
  * the 'repaired' stage equals the dilation of the numeric stage, recomputed here from the recorded residuals with
    the cons-free formula k = max(1, 1/(1+min(pair,0)), 0.5/(0.5+min(wall,0))) (bit-equal products);
  * starts.jsonl logs config_numeric_raw equal to the numeric stage.
Own code, stdlib; float comparisons are exact (==) on binary64 values.
Replay: python check3_verify.py ret/injections.json ret/fe_search_v4 ret/cmp_ret_v1 > ret/verify.json
"""
import glob
import json
import os
import sys

U_FLOAT = 4.675530093604551
EXPECT = {'K1_below_U': 'FROZEN', 'K2_near_U': 'NEAR_U', 'K3_residual': 'NEAR_U', 'K4_clear': None,
          'K5_prod_below_U': 'FROZEN', 'K6_reversed_below_U': 'FROZEN'}


def cfg_z(cfg):
    z = []
    for s in cfg['squares']:
        z += [float(s['x']), float(s['y']), float(s['theta'])]
    return float(cfg['L']), z


def main():
    inj = json.load(open(sys.argv[1], encoding='utf-8'))
    cases = {c['id']: c for c in inj['cases']}
    report = {'runners': {}, 'all_ok': True}
    for rdir in sys.argv[2:]:
        recs = {}
        for p in glob.glob(os.path.join(rdir, 'retained', '*', '*.json')):
            r = json.load(open(p, encoding='utf-8'))
            recs[r['case']] = (os.path.relpath(p, rdir).replace(os.sep, '/'), r)
        starts = {}
        for ln in open(os.path.join(rdir, 'starts.jsonl'), encoding='utf-8'):
            if ln.strip():
                s = json.loads(ln)
                starts[s['case']] = s
        rows = {}
        for cid, c in cases.items():
            row = {'expected': EXPECT[cid]}
            got = recs.get(cid)
            row['retained'] = got[1]['retention_class'] if got else None
            row['file'] = got[0] if got else None
            ok = row['retained'] == EXPECT[cid]
            if got:
                r = got[1]
                st = {s['stage']: s for s in r['lineage']}
                row['stage_classes'] = r['stage_classes']
                row['has_numeric_stage'] = 'numeric' in st
                ok &= row['has_numeric_stage']
                Ln, zn = cfg_z(st['numeric']['config'])
                ok &= (Ln == st['numeric']['L_float'])
                if not c['production']:
                    for sname in ('mbh_end', 'numeric'):
                        Ls, zs = cfg_z(st[sname]['config'])
                        eq = (Ls == c['L'] and zs == c['z'])
                        row['bit_equal_injection_' + sname] = eq
                        ok &= eq
                else:
                    Ls, zs = cfg_z(st['mbh_end']['config'])
                    eq = (Ls == c['L'] and zs == c['z'])
                    row['bit_equal_injection_mbh_end'] = eq
                    ok &= eq
                # repaired = dilation of numeric
                w, pr = st['numeric']['min_wall'], st['numeric']['min_pair']
                k = max(1.0, 1.0 / (1.0 + min(pr, 0.0)), 0.5 / (0.5 + min(w, 0.0)))
                Lr, zr = cfg_z(st['repaired']['config'])
                zk = [zn[i] * k if i % 3 != 2 else zn[i] for i in range(len(zn))]
                eqr = (Lr == Ln * k and zr == zk and st['repaired']['dilation_k'] == k)
                row['repaired_is_dilation_of_numeric'] = eqr
                row['dilation_k'] = k
                ok &= eqr
                # numeric stage class is the rule applied to the numeric state
                ncls = st['numeric']['stage_class']
                row['numeric_stage_class'] = ncls
                if not c['production']:
                    ok &= ncls == EXPECT[cid]
                # starts.jsonl raw numeric log
                sr = starts[cid].get('config_numeric_raw')
                eqs = sr is not None and cfg_z(sr) == (Ln, zn)
                row['starts_log_numeric_raw_equal'] = eqs
                ok &= eqs
                # trigger stage and top-level config
                trig = [s for s in r['lineage'] if s['stage_class'] == r['retention_class']][0]
                row['trigger'] = r['trigger_stage']
                ok &= (r['trigger_stage'] == trig['stage'] and r['config'] == trig['config'])
                row['meta_keys'] = sorted(k2 for k2 in r if k2 not in ('lineage', 'config'))
            else:
                row['starts_log_numeric_raw_present'] = starts.get(cid, {}).get('config_numeric_raw') is not None
            row['ok'] = bool(ok)
            report['all_ok'] &= bool(ok)
            rows[cid] = row
        report['runners'][rdir] = rows
    json.dump(report, sys.stdout, indent=1, sort_keys=True)
    sys.stdout.write('\n')
    return 0 if report['all_ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
