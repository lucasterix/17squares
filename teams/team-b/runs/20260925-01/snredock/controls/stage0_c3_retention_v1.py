"""Stage-0 control (3) and proposal item (d), version stage0_c3_retention_v1.

Runs AFTER the preregistered Stage-0 task 'c3_run' (the real controller, pilot_controller_v1.py run-test, on
controls/c3_plan_v1.json with its own ledger controls/c3/ledger.jsonl).  Checks, from that ledger and its files:
  * ledger hash chain intact; 4 starts run (max_starts = 4), 2 listed UNRUN with seed, seed source and caps;
  * the failed start keeps its metadata (seed, caps, stop reason, E) and its raw record;
  * synthetic side U - 1e-12 (C3-FROZEN-002) retained in FROZEN/ and synthetic side U + 5e-7 (C3-NEARU-003) retained
    in NEAR_U/, each a byte copy of the raw engine record plus a sidecar with reasons, seed, runner hashes
    (CONSTRUCTION_RULES_v2 negative control);
  * BEST_identity.json points to C3-ID-000 (lowest E) and BEST_P2.json to C3-FAIL-001;
  * every start_end carries the recomputed float classification (k, edges, components) of its best state (M4);
Negative controls against false admission (sn_admit_v1.decide, the actual wiring):
  * both retained synthetic records, normal path: FAILURE_NO_RIGID_ZERO; forced exact path: rejected, no exact file
    at side <= V, no L < U, S3 false;
  * a LYING copy of the U - 1e-12 record whose rigid_zero_overlap flag is set to true: still not SUCCESS, S3 false
    (the exact path, not the flag, decides).
usage: python controls/stage0_c3_retention_v1.py [--out controls/results/c3_retention.json]
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_common_v1 as K  # noqa: E402
import sn_admit_v1 as A  # noqa: E402
import pilot_controller_v1 as P  # noqa: E402

LEDGER = 'controls/c3/ledger.jsonl'
OUT = 'controls/c3/out'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=K.p('controls/results/c3_retention.json'))
    a = ap.parse_args()
    t = K.Timer()
    events, problems, _, torn = P.read_ledger(K.p(LEDGER))
    ends = {e['id']: e for e in events if e.get('event') == 'start_end'}
    stage_end = [e for e in events if e.get('event') == 'stage_end']
    checks = {'ledger_chain_intact': not problems and not torn, 'stage_end_present': len(stage_end) == 1}
    se = stage_end[0] if stage_end else {'unrun': []}
    unrun = {u['id']: u for u in se.get('unrun', [])}
    checks['four_starts_run'] = sorted(ends) == ['C3-FAIL-001', 'C3-FROZEN-002', 'C3-ID-000', 'C3-NEARU-003']
    checks['two_unrun_with_metadata'] = sorted(unrun) == ['C3-UNRUN-004', 'C3-UNRUN-005'] and all(
        all(k in u for k in ('seedA', 'seedB', 'seed_source', 'arm', 'index')) for u in unrun.values())
    f = ends.get('C3-FAIL-001', {})
    checks['failed_start_metadata'] = (f.get('outcome') == 'FAILURE' and all(k in f for k in ('seedA', 'seedB', 'seed_source', 'caps', 'stop_reason', 'E'))
                                       and os.path.exists(K.p(f.get('record', 'missing'))))
    ret = {}
    for sid, klass, reason in (('C3-FROZEN-002', 'FROZEN', 'container side < U'), ('C3-NEARU-003', 'NEAR_U', 'container side in [U, U+1e-6]')):
        copy = K.p(f'{OUT}/{klass}/{sid}.json')
        side = K.p(f'{OUT}/{klass}/{sid}.retention.json')
        rec = K.p(f'{OUT}/records/{sid}.json')
        ok = os.path.exists(copy) and os.path.exists(side) and open(copy, 'rb').read() == open(rec, 'rb').read()
        meta = json.load(open(side)) if os.path.exists(side) else {}
        ok = ok and reason in meta.get('reasons', []) and all(k in meta for k in ('seedA', 'seedB', 'seed_source', 'runner', 'algorithm', 'caps'))
        ret[sid] = {'retained_in': klass, 'ok': ok, 'reasons': meta.get('reasons')}
        checks[f'{sid}_retained_{klass}'] = ok
    b1 = json.load(open(K.p(f'{OUT}/BEST_identity.json'))) if os.path.exists(K.p(f'{OUT}/BEST_identity.json')) else {}
    b2 = json.load(open(K.p(f'{OUT}/BEST_P2.json'))) if os.path.exists(K.p(f'{OUT}/BEST_P2.json')) else {}
    checks['best_identity_is_C3-ID-000'] = b1.get('best', {}).get('id') == 'C3-ID-000'
    checks['best_P2_is_C3-FAIL-001'] = b2.get('best', {}).get('id') == 'C3-FAIL-001'
    checks['M4_classification_on_every_start'] = all('k' in e.get('classification_float_best', {}) and 'short_neighbour_edges' in e['classification_float_best']
                                                     for e in ends.values())
    # negative controls against false admission
    adm = {}
    work = K.p('controls/c3/admission')
    for sid in ('C3-FROZEN-002', 'C3-NEARU-003'):
        rec = K.p(f'{OUT}/records/{sid}.json')
        d0 = A.decide(rec, os.path.join(work, sid + '_normal'))
        d1 = A.decide(rec, os.path.join(work, sid + '_forced'), force=True)
        adm[sid] = {'normal': d0['decision'], 'forced': d1['decision'], 'forced_L_exact': d1.get('L_exact'), 'S3': d0['S3'] or d1['S3'],
                    'forced_master_cmp_U': (d1.get('master_verifier') or {}).get('comparison_to_reference_U')}
        checks[f'{sid}_no_false_admission'] = (d0['decision'] == 'FAILURE_NO_RIGID_ZERO' and d1['decision'].startswith('CONTROL_FORCED_REJECTED_')
                                               and not d1.get('L_exact_le_V', False) and not d0['S3'] and not d1['S3']
                                               and adm[sid]['forced_master_cmp_U'] != 'less')
    lying = json.load(open(K.p(f'{OUT}/records/C3-FROZEN-002.json')))
    lying['rigid_zero_overlap'] = True
    lying['job']['id'] = 'C3-LYING-FROZEN'
    lying['synthetic_control'] = True
    lp = os.path.join(work, 'C3-LYING-FROZEN_record.json')
    K.dump(lp, lying)
    dl = A.decide(lp, os.path.join(work, 'lying'))
    adm['C3-LYING-FROZEN'] = {'decision': dl['decision'], 'L_exact': dl.get('L_exact'), 'S3': dl['S3']}
    checks['lying_zero_flag_not_admitted'] = dl['decision'] != 'SUCCESS' and not dl['S3'] and not dl.get('L_exact_le_V', False)
    res = {'control': '(3)/(d) retention of best/failed/unrun/FROZEN/NEAR_U; negative controls cannot produce a false admission',
           'tool': 'controls/stage0_c3_retention_v1.py', 'ledger': LEDGER, 'ledger_problems': problems, 'retention': ret, 'admission_negative_controls': adm,
           'checks': checks, 'PASS': all(checks.values()), 'cost': t.done()}
    K.write_result(a.out, res)
    print({'PASS': res['PASS'], 'checks': checks})
    return 0 if res['PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
