#!/usr/bin/env python3
"""Offline exact replay of one named partial single, capped at 45 seconds.

The pair theorem is reused, not rerun. No other single, pair, or triple trees.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import gzip
import hashlib
import importlib.util
import json
import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
JOB = 'msingles_04_0e111e12_m'


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(name, file):
    path = ROOT / 'research/master/si4-slot-review-20260925/inputs' / file
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def main():
    def timeout(*_):
        raise TimeoutError('45-second whole-script elapsed cap')
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(45)
    provenance = json.loads((HERE / 'PROVENANCE.json').read_text())
    for row in provenance['files']:
        need(sha((HERE / row['copy']).read_bytes()) == row['copy_sha256'], row['copy'])
    for row in provenance['reused']:
        need(sha((ROOT / row['path']).read_bytes()) == row['sha256'], row['path'])
    summary = json.loads((HERE / 'inputs/summary.json').read_text())
    need(summary['job'] == JOB and summary['si'] == 4, 'wrong summary')
    need(summary['regions'] == [[0, 'e11', 1, 'e12']] and summary['signs'] == [-1], 'wrong signed type')
    residual = [(F(a), F(b)) for (a, b), marker in summary['open'] if marker == 'F']
    need(len(summary['open']) == len(residual) == 1, 'wrong partial domain')
    need(residual == [(F(1162941, 3200000), F(20711, 50000))], 'wrong residual endpoints')
    raw = (HERE / ('inputs/' + JOB + '.jsonl.gz')).read_bytes()
    need(sha(raw) == 'b4f4fce13a511a4f0d52a54a55426484d5168f09f1eba96b97a9a2012780ade6', 'certificate binding')
    records = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    need(len(records) == summary['boxes'] == 70, 'root count')
    intervals = sorted(tuple(F(x) for x in r['box'][0]) for r in records)
    need(len(set(intervals)) == 70 and all(a < b for a, b in intervals), 'duplicate or empty interval')
    need(intervals[0][0] == F(1, 128) and intervals[-1][1] == residual[0][0], 'outer endpoints')
    need(all(b == c for (a, b), (c, d) in zip(intervals, intervals[1:])), 'gap or overlap')
    A, B = module('single_A', 'xa_lib.py'), module('single_B', 'c14x_verify.py')
    key = ((((0, 0), (0, 1)),), ((1, 2),))
    sa, sb = A.pattern_struct(key), B.pattern_structure(key)
    regs = [tuple(summary['regions'][0])]
    astats = {'leaves': 0, 'splits': 0, 'minmarg': None}
    nodes, row_families = Counter(), Counter()

    def inspect(tree):
        if 'f' in tree:
            nodes['farkas_leaves'] += 1
            for name, _ in tree['f']:
                row_families[name.split(':')[0]] += 1
        elif 'e' in tree:
            nodes['empty_leaves'] += 1
        elif 'z' in tree:
            nodes['spatial_splits'] += 1
            inspect(tree['lo'])
            inspect(tree['hi'])
        else:
            nodes['branches'] += 1
            need(tree['b'].split(':')[0] in ('pk', 'tc'), 'unexpected branch family')
            for child in tree['c'].values():
                inspect(child)

    for record in records:
        need(len(record['box']) == 1, 'not a single interval')
        inspect(record['tree'])
        A.check_tree(A.Inst(sa, regs, record['box'], [-1]), record['tree'], frozenset(), astats)
    need(set(row_families) == {'pk', 'tc'}, 'unexpected row families')
    need(astats['leaves'] == nodes['farkas_leaves'] == summary['farkas_leaves'] == 898, 'A leaves')
    need(astats['splits'] == nodes['spatial_splits'] == 2 and astats['minmarg'] > 0, 'A split or margin')
    B._W['structs'] = [None] * 4 + [sb]
    name, bresult, error, single_open = B.verify_job((str(HERE / 'inputs'), 'singles', summary, {}))
    need(name == JOB and error is None and bresult is not None, 'B driver failure')
    need(bresult['checked'] and not bresult['complete'] and not bresult['fdomain'], 'partial single misclassified')
    need(single_open == residual and bresult['boxes'] == 70 and bresult['leaves'] == 898 and bresult['zsplits'] == 2, 'B coverage/counts')
    oldb = json.loads((HERE / 'inputs/old-B-record.json').read_text())
    need(bresult == oldb, 'old B record differs')
    olda = json.loads((HERE / 'inputs/old-A-record.json').read_text())
    need(olda['job'] == JOB and olda['checked'] and not olda['complete'], 'old A status')
    need(olda['boxes'] == 70 and olda['leaves'] == 898 and olda['splits'] == 2, 'old A counts')
    need([(F(a), F(b)) for a, b in olda['open']] == residual, 'old A residual')
    pairbase = ROOT / 'research/master/si4-pair-binding-20260927'
    pair = json.loads((pairbase / 'PAIR_CHECK.json').read_text())
    ps = json.loads((pairbase / 'inputs/mpairs-summary-entry.json').read_text())
    need(pair['status'] == 'PASS' and pair['leaves_each_kernel'] == 8, 'pair not checked')
    need(ps['si'] == 4 and ps['regions'] == summary['regions'] * 2 and ps['signs'] == [-1, -1], 'pair type mismatch')
    need(ps['init_boxes'] == [[list(map(str, residual[0])), list(map(str, residual[0]))]], 'pair domain mismatch')
    ledger = json.loads((ROOT / 'research/master/si4-job-ledger-20260927/DEPENDENCY_LEDGER.json').read_text())
    assigned = [x for x in ledger['assignments'] if x['job'] == ps['job']]
    need(len(assigned) == 8, 'selected ledger consumers changed')
    result = {'status': 'PASS', 'job': JOB, 'partial_single': True,
              'complete_single_exclusion': False, 'roots_checked': 70,
              'A_stats': astats, 'B_record': bresult, 'node_counts': dict(nodes),
              'row_family_occurrences': dict(row_families),
              'certified_closed_interval': ['1/128', '1162941/3200000'],
              'safe_remaining_closed_interval': list(map(str, residual[0])),
              'pair_reused_not_replayed': pair['job'],
              'scoped_consumer': 'At most one negative SI4 square of type (0,e11,1,e12)',
              'ledger_assignments_using_this_pair': assigned,
              'full_SI4_exclusion': False, 'global_bound_change': None}
    (HERE / 'SINGLE_CHECK.json').write_text(json.dumps(result, default=str, indent=2) + '\n')
    signal.alarm(0)
    print('PASS: 70 roots, 898 leaves per kernel, 2 splits; partial status preserved; exact one-pair consumer closed.')


if __name__ == '__main__':
    main()
