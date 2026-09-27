#!/usr/bin/env python3
"""Offline exact check of ONE entire eight-leaf SI4 pair certificate.

No team worktree, network, solver, whole single tree, or other pair/triple tree.
The 45-second elapsed cap bounds this script, not a larger replay campaign.
"""
from pathlib import Path
from fractions import Fraction as F
import gzip
import hashlib
import importlib.util
import json
import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
JOB = 'mpairs_04_0e111e12-0e111e12_mm'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, text):
    if not ok:
        raise ArithmeticError(text)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def main():
    def timeout(*_):
        raise TimeoutError('45-second elapsed cap')
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(45)
    provenance = json.loads((HERE / 'PROVENANCE.json').read_text())
    for row in provenance['files']:
        need(sha((HERE / row['copy']).read_bytes()) == row['copy_sha256'], row['copy'])
    for row in provenance['reused']:
        need(sha((ROOT / row['path']).read_bytes()) == row['sha256'], row['path'])
    summary = json.loads((HERE / 'inputs/mpairs-summary-entry.json').read_text())
    single = json.loads((HERE / 'inputs/msingles-summary-entry.json').read_text())
    need(summary == json.loads((HERE / 'inputs/base-pair-summary.json').read_text()), 'base/round2 changed')
    need(summary['job'] == JOB and summary['si'] == single['si'] == 4, 'wrong job')
    need(summary['regions'] == single['regions'] * 2 and summary['signs'] == single['signs'] * 2 == [-1, -1], 'wrong signed types')
    residual = [[F(a), F(b)] for (a, b), marker in single['open'] if marker == 'F']
    need(len(single['open']) == len(residual) == 1, 'unexpected partial single domain')
    need(residual == [[F(1162941, 3200000), F(20711, 50000)]], 'unexpected F interval')
    product = [residual[0], residual[0]]
    raw = (HERE / ('inputs/' + JOB + '.jsonl.gz')).read_bytes()
    need(sha(raw) == '125ceba2393b6b32d5a53dc77b8dd1a2dad67b1e81fa7b6a30917bbfec7e248d', 'wrong certificate')
    records = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
    need(len(records) == summary['boxes'] == 1, 'not one entire root')
    record = records[0]
    parse = lambda box: [[F(a), F(b)] for a, b in box]
    need(parse(record['box']) == product == parse(summary['init_boxes'][0]), 'root/F-product differs')
    need(len(summary['init_boxes']) == 1 and not summary['open'], 'unexpected uncovered domain')
    A = module('pair_A', 'research/master/si4-slot-review-20260925/inputs/xa_lib.py')
    B = module('pair_B', 'research/master/si4-slot-review-20260925/inputs/c14x_verify.py')
    # This canonical key was admitted by C14-MOVING-INTERFACE; do not enumerate again.
    key = ((((0, 0), (0, 1)),), ((1, 2),))
    sa, sb = A.pattern_struct(key), B.pattern_structure(key)
    regs = [tuple(x) for x in summary['regions']]
    ia = A.Inst(sa, regs, record['box'], [-1, -1])
    ib = B.Inst(sb, regs, record['box'], [-1, -1])
    need(not ia.empty and not ib.empty, 'unexpected empty centre box')
    # Independently valid rational upper bounds on sqrt(2) differ between kernels.
    # Their outward centre enclosures and margins need not be identical.
    need(all(b <= a for a, b in zip(ia.lo, ib.lo)) and all(a <= b for a, b in zip(ia.hi, ib.hi)), 'unexpected enclosure relationship')
    # A separate geometric explanation: both centres fit in a box of diameter < 1.
    c0 = (1 - residual[0][0] ** 2) / (1 + residual[0][0] ** 2)
    a0 = 2 * residual[0][0] / (1 + residual[0][0] ** 2)
    ff = lambda w: w - F(1689, 2500) * (w*w - 1)
    m1 = residual[0][1]
    need((1 - m1*m1 + 2*m1)/(1 + m1*m1) >= c0 + a0, 'width minimum endpoint')
    need(2 * F(1689, 2500) * (c0 + a0) > 1, 'f decreasing')
    need(F(141421357, 100000000)**2 > 2, 'rational sqrt2 upper bound')
    need(ff(F(141421357, 100000000)) > F(1477, 2000), 'coarse f lower bound')
    need(ff(c0 + a0) < F(93, 125), 'coarse f upper bound')
    dx = F(172481, 64000) - F(3937, 4000) - F(1477, 2000)
    dy = F(93, 125) - F(3693, 5000)
    need(0 < ib.hi[0] - ib.lo[0] < dx < F(39, 40), 'metric x bound')
    need(0 < ib.hi[1] - ib.lo[1] < dy < F(1, 100), 'metric y bound')
    need(F(39, 40)**2 + F(1, 100)**2 == F(38029, 40000) < 1, 'metric diameter')
    tree = record['tree']
    need(tree['b'] == 'tt:0:1' and set(tree['c']) == set(ia.options('tt:0:1')) == set(ib.options('tt:0:1')), 'incomplete SAT alternatives')
    margins = {}
    for option, leaf in tree['c'].items():
        need(len(leaf['f']) == 1 and F(leaf['f'][0][1]) == 1, 'not a single-row contradiction')
        row = leaf['f'][0][0]
        need(ia.options('tt:0:1')[option] == [row] == ib.options('tt:0:1')[option], 'wrong branch row')
        ma = ia.farkas_margin([(row, F(1))])
        mb = ib.farkas([(row, F(1))])
        need(ma > 0 and mb > 0, 'nonpositive exact margin')
        margins[option] = {'A': str(ma), 'B': str(mb)}
    astats = {'leaves': 0, 'splits': 0, 'minmarg': None}
    bstats = {'leaves': 0, 'minmarg': F(10**9), 'boxes': 0}
    A.check_tree(ia, tree, frozenset(), astats)
    B.check_tree(ib, tree, set(), bstats)
    need(astats['leaves'] == bstats['leaves'] == summary['farkas_leaves'] == 8, 'leaf mismatch')
    B._W['structs'] = [None] * 4 + [sb]
    opens = {(4, regs[0], -1): [tuple(residual[0])]}
    name, bfull, error, _ = B.verify_job((str(HERE / 'inputs'), 'pairs', summary, opens))
    need(name == JOB and error is None and bfull['checked'] and bfull['complete'], 'complete B driver failed')
    old = json.loads((HERE / 'inputs/old-B-record.json').read_text())
    need(bfull == old, 'historical B record differs from fresh result')
    # Locate all old triple summary bodies in the ALREADY acquired pinned R2 file.
    acqbase = ROOT / 'research/master/watchdog-review-20260924-04'
    acq = json.loads((acqbase / 'ACQUISITION.json').read_text())
    r = next(x for x in acq['members'] if x['member'].endswith('/mtriples_summary.json'))
    raw = gzip.decompress((acqbase / r['local_path']).read_bytes())
    need(sha(raw) == r['sha256'], 'round2 triple summary binding')
    old_triples = {x['job']: x for x in json.loads(raw)}
    ledgerbase = ROOT / 'research/master/si4-job-ledger-20260927'
    new_triples = {x['job']: x for x in json.loads((ledgerbase / 'inputs/mtriples_summary.json').read_text())}
    ledger = json.loads((ledgerbase / 'DEPENDENCY_LEDGER.json').read_text())
    execution = json.loads((ledgerbase / 'inputs/SI4_EXECUTION_RECORDS.json').read_text())['records']
    bindings = []
    for dep in ledger['dependencies']:
        if not dep['job'].startswith('mtriples_'):
            continue
        js = (old_triples if dep['stage'] == 'r2' else new_triples)[dep['job']]
        digest = sha(json.dumps(js, sort_keys=True).encode())
        expected = execution[dep['execution_record_index']]['record']['summary_entry_sha256']
        need(digest == dep['summary_digest_in_record'] == expected, 'selected triple summary mismatch')
        bindings.append({'job': dep['job'], 'stage': dep['stage'], 'summary_entry_sha256': digest})
    need(len(bindings) == 66, 'missing selected triple body')
    result = {'status': 'PASS', 'scope': 'One entire pair F-product; all other geometric jobs remain pending',
              'job': JOB, 'closed_F_interval': list(map(str, residual[0])),
              'certificate_roots': 1, 'leaves_each_kernel': 8,
              'A_stats': astats, 'B_stats': bstats, 'old_B_matches_fresh': True,
              'A_centre_box_lo': ia.lo, 'A_centre_box_hi': ia.hi,
              'B_centre_box_lo': ib.lo, 'B_centre_box_hi': ib.hi,
              'coarse_rectangle_width_bounds': [str(dx), str(dy)],
              'squared_diameter_upper_bound': '38029/40000',
              'exact_branch_margins': margins, 'selected_triple_summary_bindings': bindings,
              'single_geometric_validity_replayed': False, 'SI4_exclusion_admitted': False}
    (HERE / 'PAIR_CHECK.json').write_text(json.dumps(result, default=str, indent=2) + '\n')
    signal.alarm(0)
    print('PASS: one whole pair, 8 exact leaves per kernel; 66/66 selected triple summary bodies bound. No full SI4 admission.')


if __name__ == '__main__':
    main()
