"""Reconcile recorded executions. This is not a fresh full geometric replay."""
import gzip
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
CERT = '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
GAMMA, BUDGET, N = 1000020517, 16998427356, 7853


def need(ok, message):
    if not ok:
        raise ValueError(message)


def raw(name):
    p = BASE / name
    return gzip.decompress(p.read_bytes()) if name.endswith('.gz') else p.read_bytes()


def read(name):
    return json.loads(raw(name))


def validate(rows):
    need(len(rows) == N, 'row count')
    need(Counter(r['row'] for r in rows) == Counter(range(N)), 'exact row partition')
    for r in rows:
        need(r['sha256'] == CERT[:16], 'certificate identity')
        need(type(r['min_units']) is int and r['min_units'] >= GAMMA, 'minimum')
        need(r['argmin_verified'] is True and r['witness_agree'] is True, 'witness')
        need(r['witness_fail_locate'] == 0, 'witness location')
        need(r['containment_min_quadratic_positive'] is True, 'containment')
    return {r['row']: r['min_units'] for r in rows}


def main():
    parts = [raw('records/ext461-full' + part + '.jsonl.gz') for part in ('A', 'B')]
    summary = read('inputs/a/ext461-indep/fullcover_summary.json')
    for part, data in zip(('A', 'B'), parts):
        need(hashlib.sha256(data).hexdigest() == summary['part_sha256']['full' + part + '.jsonl'], 'part hash')
    rows = [json.loads(line) for data in parts for line in data.splitlines()]
    minima = validate(rows)
    pyraw = raw('records/ext461-r2-python.json.gz')
    py = json.loads(pyraw)
    jsraw = raw('records/ext461-r2-secondary.json')
    js = json.loads(jsraw)
    post = read('inputs/a/ext461-replay-2/r2_small/09-postflight.json')
    need(hashlib.sha256(pyraw).hexdigest() == post['python_json_sha256'], 'fresh Python pin')
    need(hashlib.sha256(jsraw).hexdigest() == post['secondary_RESULT_sha256'], 'fresh JS pin')
    need(post['status'] == 'POSTFLIGHT PASS' and post['fails'] == [], 'postflight')
    need(all(x['returncode'] == 0 and not x['timed_out'] for x in post['guard_runs'].values()), 'completed runs')
    need(len(py['rows']) == N and Counter(x['row'] for x in py['rows']) == Counter(range(N)), 'Python rows')
    need(minima == {r['row']: r['minimum_units'] for r in py['rows']}, 'row equality')
    hist = dict(Counter(map(str, minima.values())))
    need(hist == py['histogram'] == js['histogram'], 'histogram equality')
    for result in (py, js):
        need(result['certificate_sha256'] == CERT, 'engine certificate')
        need(result['minimum_units'] == GAMMA and result['budget_units'] == BUDGET, 'engine constants')
    need(js['range'] == [0, N] and js['ranges'] == [[0, 3926], [3926, N]], 'JS range partition')
    need(js['escape_rows'] == [], 'JS escapes')
    need(17 * GAMMA - BUDGET == 1921433 > 0, 'counting contradiction')
    fresh = [json.loads(line) for line in raw('fresh_selected_rows.jsonl').splitlines()]
    need({r['row'] for r in fresh} == {0, 6237, 7852}, 'fresh selected scope')
    for r in fresh:
        need(r['min_units'] == minima[r['row']], 'fresh selected equality')
        need(r['argmin_verified'] and r['witness_agree'] and r['witness_fail_locate'] == 0, 'fresh witness')
    controls = []
    variants = [('missing row', rows[:-1]), ('duplicate row', rows[:-1] + [rows[0]])]
    for name, field, value in [('wrong hash', 'sha256', '0' * 16), ('low minimum', 'min_units', GAMMA-1), ('false witness', 'argmin_verified', False)]:
        variants.append((name, [{**rows[0], field: value}] + rows[1:]))
    for name, bad in variants:
        try:
            validate(bad)
        except ValueError:
            controls.append(name)
        else:
            raise ValueError('missed mutation ' + name)
    verdict = read('inputs/a/si20-kernel-check/VERDICTS.json')
    need(verdict['totals'] == dict(records=4854, PASS=4854, FAIL=0, UNSUPPORTED=0, MISSING=0, leaves=7732624, empty_leaves=0), 'SI20 audit totals')
    closure = read('inputs/a/si20-kernel-check/CLOSURE.json')
    singles = set(closure['closed_single_types'])
    pairs = {tuple(sorted(p.split(','))) for p in closure['closed_pair_types']}
    triples = list(itertools.combinations_with_replacement(closure['types'], 3))
    survivors = [t for t in triples if not (set(t) & singles) and not any(tuple(sorted(p)) in pairs for p in itertools.combinations(t, 2))]
    need(len(singles) == 14 and len(pairs) == 6 and len(triples) == 1140 and not survivors, 'conditional SI20 closure')
    result = dict(status='RECORDED_EXECUTIONS_RECONCILED',
        external_certificate_sha256=CERT, full_independent_rows=N,
        full_fresh_python_rows=N, fresh_js_histogram_rows=sum(js['histogram'].values()),
        all_row_minima_equal=True, minimum_units=GAMMA, budget_units=BUDGET,
        counting_surplus_units=17*GAMMA-BUDGET,
        master_fresh_selected_rows=[r['row'] for r in fresh],
        master_fresh_full_geometric_replay=False,
        exact_record_negative_controls_rejected=controls,
        si20_reported_records=4854, si20_reported_leaves=7732624,
        si20_master_conditional_multiset_check=dict(total=1140, open=0),
        si20_master_full_geometric_replay=False)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
