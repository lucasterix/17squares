#!/usr/bin/env python3
"""One named CUT3 angle partition; no geometric leaf verification or campaign.

One process, 30 CPU / 45 elapsed seconds. Read only the named old certificate
from --team-a. Inputs and witnesses are pinned; original files are not edited.
"""
import argparse
import bisect
from collections import Counter
from fractions import Fraction as Q
import gzip
import hashlib
import io
import itertools
import json
from pathlib import Path
import resource
import signal
import subprocess

PIN = 'cff8876fbd67862d0ec15985aa9881faf0eb2a80'
CUT_PIN = '64473d66b6b5ccd0f0995e8fc90182e3c5beded7'
PREFIX = 'teams/team-a/runs/20260923-03/c14r2-merge/'
CUT_PREFIX = 'teams/team-a/runs/20260924-07/'
JOB = 'pairs_12_0001-0B02_mp'
R3, R2, M = Q(110276394, 2**32), Q(54310919, 2**30), Q(20711, 50000)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def box(raw):
    return tuple(tuple(map(Q, interval)) for interval in raw[:2])


def area(b):
    return (b[0][1] - b[0][0]) * (b[1][1] - b[1][0])


def contains(b, point, strict=False):
    return all(a < v < z if strict else a <= v <= z for (a, z), v in zip(b, point))


def inside(b, outer):
    return all(c <= a < z <= d for (a, z), (c, d) in zip(b, outer))


def disjoint_interiors(boxes):
    """Exact sweep. Remove ending rectangles before adding starts at equal x.

The active y intervals are disjoint and sorted; only the predecessor and
successor of a newly inserted interval can intersect its interior.
"""
    events = []
    for i, ((a, b), (c, d)) in enumerate(boxes):
        if not (a < b and c < d):
            return False
        events.extend([(a, 1, c, d, i), (b, -1, c, d, i)])
    active = []
    for x, kind, c, d, i in sorted(events):
        item = (c, d, i)
        k = bisect.bisect_left(active, item)
        if kind == -1:
            assert k < len(active) and active[k] == item
            active.pop(k)
        else:
            if k and active[k-1][1] > c:
                return False
            if k < len(active) and active[k][0] < d:
                return False
            active.insert(k, item)
    assert not active
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--team-a', type=Path, required=True)
    args = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (30, 30))
    signal.alarm(45)
    root = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], text=True).strip())
    provenance = []

    def frozen(pin, path):
        raw = subprocess.check_output(['git', 'show', pin + ':' + path], cwd=root)
        provenance.append({'commit': pin, 'path': path, 'bytes': len(raw), 'sha256': sha(raw)})
        return raw

    manifest = json.loads(frozen(PIN, PREFIX + 'MERGED_R2_CERT_MANIFEST.json'))
    release = {path: digest for digest, path in
               (line.split(None, 1) for line in frozen(PIN, PREFIX + 'RELEASE_R2_FILES.txt').decode().splitlines())}
    summaries = {}
    for level in ['singles', 'pairs']:
        name = level + '_summary.json'
        raw = gzip.decompress((root / 'research/master/watchdog-review-20260924-04/release-inputs' / (name + '.gz')).read_bytes())
        assert sha(raw) == release[PREFIX + 'certs/' + name]
        summaries[level] = {r['job']: r for r in json.loads(raw)}
    summary = summaries['pairs'][JOB]
    expected = manifest['certs']['files'][JOB + '.jsonl.gz']
    path = args.team_a / PREFIX / 'certs' / (JOB + '.jsonl.gz')
    raw = path.read_bytes()
    assert len(raw) == expected['bytes'] and sha(raw) == expected['sha256']
    cert_boxes = []
    with gzip.open(io.BytesIO(raw), 'rt') as stream:
        for line in stream:
            rec = json.loads(line)
            assert len(rec['box']) == 2 and 'tree' in rec
            cert_boxes.append(box(rec['box']))
    assert len(cert_boxes) == summary['boxes'] == 2166
    opens = [box(b) for b in summary['open']]
    init = [box(b) for b in summary['init_boxes']]
    assert len(opens) == 1807 and len(init) == 16
    assert disjoint_interiors(init)
    combined = cert_boxes + opens
    assert disjoint_interiors(combined)
    sums = [Q(0) for b in init]
    counts = [0 for b in init]
    for b in combined:
        where = [i for i, ib in enumerate(init) if inside(b, ib)]
        assert len(where) == 1
        sums[where[0]] += area(b)
        counts[where[0]] += 1
    assert sums == [area(b) for b in init]
    names = ['singles_12_0001_m', 'singles_12_0B02_p']
    singles = [summaries['singles'][name] for name in names]
    F = [[tuple(map(Q, leaf[0])) for leaf in r['open']] for r in singles]
    assert sorted(itertools.product(*F)) == sorted(init)

    producer = json.loads(frozen(CUT_PIN, CUT_PREFIX + 'c14-cut3/cut3_result.json'))
    orbit = producer['orbits']['L2:constant:12']
    target_tokens = [('p' if s == 1 else 'm') + ''.join(map(str, r))
                     for r, s in zip(summary['regions'], summary['signs'])]
    projected, witness_rows = set(), []
    for label, c in orbit['classes'].items():
        assignments = [p for p in itertools.permutations(range(3), 2)
                       if [c['tokens'][i] for i in p] == target_tokens]
        for assignment in assignments:
            for level in ['C_with_certfile_jobs', 'U_all_residual_jobs']:
                m = tuple(map(Q, c[level]['witness_m']))
                assert all(R3 < x and x*x + 2*x - 1 < 0 for x in m)
                assert sum(x > R2 for x in m) >= 2
                v = tuple(m[i] for i in assignment)
                assert any(contains(b, v, strict=True) for b in opens)
                assert not any(contains(b, v) for b in cert_boxes)
                projected.add(v)
                witness_rows.append({'class': label, 'level': level,
                                     'assignment': list(assignment), 'm': list(map(str, m)),
                                     'projection': list(map(str, v))})
    assert projected and witness_rows
    cut_counts = Counter()
    kept_sum = Q(0)
    for b in opens:
        lengths = [max(Q(0), z-max(a, R3)) for a,z in b]
        low_lengths = [max(Q(0), min(z,R2)-max(a,R3)) for a,z in b]
        kept = lengths[0]*lengths[1] - low_lengths[0]*low_lengths[1]
        assert 0 <= kept <= area(b)
        cut_counts['removed' if kept == 0 else 'unchanged' if kept == area(b) else 'reduced'] += 1
        kept_sum += kept
    for key in ['removed', 'reduced', 'unchanged']:
        assert cut_counts[key] == orbit['jobs'][JOB][key]
    assert kept_sum == Q(orbit['jobs'][JOB]['kept_volume_after_cut'])
    # Equal area and containment alone do not establish a partition.
    bad = [((Q(0),Q(2,3)),(Q(0),Q(1))), ((Q(1,3),Q(2,3)),(Q(0),Q(1)))]
    assert sum(map(area, bad)) == 1 and not disjoint_interiors(bad)
    assert disjoint_interiors([((Q(0),Q(1,2)),(Q(0),Q(1))),
                               ((Q(1,2),Q(1)),(Q(0),Q(1)))])
    audit = json.loads(frozen(CUT_PIN, CUT_PREFIX + 'c14-cut3-audit/aud_domain.json'))
    assert audit['jobs'][JOB]['equal'] and audit['jobs'][JOB]['init_boxes'] == 16
    output = {'scope': 'One old keyed pair: exact angle-root partition and witness avoidance; no leaf arithmetic',
              'job': JOB, 'source_commit': PIN, 'cut_commit': CUT_PIN,
              'provenance': provenance, 'certificate_manifest_entry': expected,
              'certificate_bytes_checked': len(raw), 'summary_sha256': sha(json.dumps(summary,sort_keys=True).encode()),
              'certified_roots': len(cert_boxes), 'open_roots': len(opens), 'initial_boxes': len(init),
              'F_factor_counts': list(map(len,F)), 'combined_interior_disjoint': True,
              'all_roots_in_unique_initial_box': True, 'exact_volume_equal_per_initial_box': True,
              'partition_counts_per_initial_box': counts,
              'volumes_per_initial_box': list(map(str,sums)),
              'distinct_witness_projections': len(projected), 'witness_assignments': witness_rows,
              'closed_certified_root_hits': 0, 'cut_counts': dict(cut_counts), 'kept_open_volume': str(kept_sum),
              'equal_volume_overlap_control_rejected': True, 'shared_boundary_control_passes': True,
              'reported_farkas_leaves_not_replayed': summary['farkas_leaves'],
              'full_CUT3_certificate_avoidance_admitted': False, 'full_round2_geometry_admitted': False}
    signal.alarm(0)
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
