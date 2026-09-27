#!/usr/bin/env python3
"""Named R2 input/provenance check only: never execute a geometric tree.

Run from the repository root with --team-a PATH to the existing Team A
checkout. Only the named historical output/view files are read there.
The output records present-byte observations, not a historical attestation.
"""
import argparse
from fractions import Fraction
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import subprocess

PIN = 'cff8876fbd67862d0ec15985aa9881faf0eb2a80'
PREFIX = 'teams/team-a/runs/20260923-03/c14r2-merge/'
JOB = 'mtriples_04_0e001e11-0e111e22-0e111e22_pmp'
VIEW = 'm4_136_0'
SINGLES = ['msingles_04_0e001e11_p', 'msingles_04_0e111e22_m',
           'msingles_04_0e111e22_p']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--team-a', required=True, type=Path)
    args = parser.parse_args()
    root = Path(subprocess.check_output(
        ['git', 'rev-parse', '--show-toplevel'], text=True).strip())
    sources = {}

    def frozen(name):
        raw = subprocess.check_output(['git', 'show', PIN + ':' + PREFIX + name], cwd=root)
        sources[name] = {'bytes': len(raw), 'sha256': sha(raw)}
        return raw

    manifest = json.loads(frozen('MERGED_R2_CERT_MANIFEST.json'))
    integrity = json.loads(frozen('r2_integrity.json'))
    release = {}
    for line in frozen('RELEASE_R2_FILES.txt').decode().splitlines():
        digest, path = line.split(None, 1)
        release[path.strip()] = digest
    plan = json.loads(frozen('kB_views_plan.json'))
    plan_entry = next(p for p in plan if p['view'] == VIEW)
    assert plan_entry['levels']['mtriples'] == 10
    assert plan_entry['levels']['msingles'] == 24

    local = args.team_a / PREFIX
    present = {}

    def observe(name, expected=None):
        raw = (local / name).read_bytes()
        actual = sha(raw)
        if expected is not None:
            assert actual == expected, name
        present[name] = {'bytes': len(raw), 'sha256': actual,
                         'expected_sha256': expected,
                         'evidence': 'present bytes; not historical execution attestation'}
        return raw

    cert_records = {}
    for job in [JOB] + SINGLES:
        name = job + '.jsonl.gz'
        entry = manifest['certs']['files'][name]
        raw = observe('kB_views/' + VIEW + '/' + name, entry['sha256'])
        assert len(raw) == entry['bytes']
        cert_records[job] = entry
    initial = integrity['shards']['mov-d']['files'][JOB + '.jsonl.gz']
    assert initial['sha256'] == cert_records[JOB]['sha256']

    summaries = {}
    observed_views = {}
    for level in ['msingles', 'mtriples']:
        name = level + '_summary.json'
        snap = root / 'research/master/watchdog-review-20260924-04/release-inputs' / (name + '.gz')
        raw = gzip.decompress(snap.read_bytes())
        assert sha(raw) == release[PREFIX + 'certs/' + name]
        sources['previously_acquired/' + name] = {'bytes': len(raw), 'sha256': sha(raw)}
        merged = {s['job']: s for s in json.loads(raw)}
        view_rows = json.loads(observe('kB_views/' + VIEW + '/' + name))
        assert len({s['job'] for s in view_rows}) == len(view_rows)
        assert all(row == merged[row['job']] for row in view_rows)
        observed_views[level] = len(view_rows)
        summaries.update({j: merged[j] for j in [JOB] + SINGLES if j in merged})
    assert observed_views == {'msingles': 24, 'mtriples': 10}

    execution = {}
    for name, wanted in [('kc/kc_out/merged/coupled.jsonl', [JOB]),
                         ('kc/kc_out/merged/msingles.jsonl', SINGLES)]:
        for line_no, raw in enumerate(frozen(name).splitlines(), 1):
            row = json.loads(raw)
            if row['job'] in wanted:
                assert row['job'] not in execution
                execution[row['job']] = {'source': name, 'line': line_no,
                    'raw_line_sha256': sha(raw), 'record': row}
    assert set(execution) == set([JOB] + SINGLES)
    triple = summaries[JOB]
    a = execution[JOB]['record']
    assert a['cert_sha256'] == cert_records[JOB]['sha256']
    assert a['summary_entry_sha256'] == sha(json.dumps(triple, sort_keys=True).encode())
    assert a['verdict'] == 'PASS' and 'seed_from' not in a
    assert a['records'] == triple['boxes'] == 1036
    assert a['leaves'] == triple['farkas_leaves'] == 1297044
    assert a['splits'] == 275 and not triple['open']
    f_domains = {}
    for job in SINGLES:
        row = execution[job]['record']
        assert row['si'] == summaries[job]['si'] == 4
        assert [row['region']] == summaries[job]['regions']
        assert [row['sign']] == summaries[job]['signs']
        assert all(tag == 'F' for interval, tag in summaries[job]['open'])
        f_domains[job] = [interval for interval, tag in summaries[job]['open']]
        assert row['ok'] and row['open'] == f_domains[job]
        assert row['leaves'] == summaries[job]['farkas_leaves']
    canon = lambda box: tuple(tuple(Fraction(x) for x in interval) for interval in box)
    products = [canon(box) for box in itertools.product(*(f_domains[j] for j in SINGLES))]
    declared = [canon(box) for box in triple['init_boxes']]
    assert len(products) == len(set(products)) == len(declared) == len(set(declared)) == 128
    assert set(products) == set(declared) and a['targets'] == 128
    for job in SINGLES[1:]:
        intervals = sorted(tuple(map(Fraction, q)) for q in f_domains[job])
        assert len(intervals) == 8 and intervals[0][0] == Fraction(1, 128)
        assert intervals[-1][1] == Fraction(20711, 50000)
        assert all(lo < hi for lo, hi in intervals)
        assert all(intervals[i][1] == intervals[i+1][0] for i in range(7))
        assert summaries[job]['boxes'] == summaries[job]['farkas_leaves'] == 0

    name = 'kB_out/' + VIEW + '.json'
    b_output = json.loads(observe(name, release[PREFIX + name]))
    assert not b_output['fail']
    b = b_output['jobs'][JOB]
    assert b['complete'] and b['checked'] and b['fdomain']
    for key in ['si', 'regions', 'signs']:
        assert b[key] == triple[key]
    assert b['boxes'] == a['records'] and b['leaves'] == a['leaves']
    assert b['zsplits'] == a['splits']
    assert b['min_norm_margin'] == a['minmarg']

    for name in ['r2_integrity.py', 'merge_build.py', 'kB_views.py',
                 'r2_closure.py', 'seed_kc.py', 'kc/kc_replay.py']:
        frozen(name)
    for src, dst in [('kc/xa_lib.py', 'xa_lib.py'), ('kernelB/c14x_verify.py', 'c14x_verify.py')]:
        assert frozen(src) == (root / 'research/master/si4-slot-review-20260925/inputs' / dst).read_bytes()
    tree = set(subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', PIN, '--', PREFIX],
                                      text=True, cwd=root).splitlines())
    logs = {}
    for name in ['logs/stability.log', 'logs/kB_pipeline.log',
                 'logs/kB_views.log', 'logs/kB_m4_136_0.log']:
        logs[name] = {'content': observe(name).decode(),
                      'in_pinned_git_tree': PREFIX + name in tree,
                      'in_release_file_manifest': PREFIX + name in release}
    out = {'scope': 'Metadata and named byte observations only; no geometric arithmetic or root tiling replay',
           'source_commit': PIN, 'job': JOB, 'view': VIEW, 'source_files': sources,
           'present_file_observations': present, 'manifest_entries': cert_records,
           'initial_integrity_entry': initial, 'view_plan': plan_entry,
           'equal_view_summary_entries': observed_views, 'selected_summaries': summaries,
           'a_records': execution, 'b_record': b, 'b_report_failures': b_output['fail'],
           'exact_initial_F_product': {'factors': [2, 8, 8], 'distinct_boxes': 128},
           'local_unversioned_logs': logs,
           'launcher_in_pinned_git_tree': PREFIX + 'kB_run.sh' in tree,
           'launcher_in_release_file_manifest': PREFIX + 'kB_run.sh' in release,
           'launcher_present_in_named_local_location': (local / 'kB_run.sh').exists(),
           'fresh_geometric_jobs': 0, 'full_SI4_admitted': False}
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
