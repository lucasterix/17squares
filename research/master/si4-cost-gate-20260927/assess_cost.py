#!/usr/bin/env python3
"""Exact metadata accounting, not certificate execution or a runtime forecast.

The catalog lower bound concerns only the pinned complete decoupled records
and the signed-submultiset consumer. No new solver, team module or network.
"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import gzip
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads((ROOT / path).read_text())


def signed_key(r):
    regs = r['regions'] if 'regions' in r else [r['region']]
    signs = r['signs'] if 'signs' in r else [r['sign']]
    return tuple(sorted(zip(map(tuple, regs), signs)))


def parse_target(text):
    return tuple(sorted(((int(t[1]), t[2:5], int(t[5]), t[6:9]),
                         1 if t[0] == 'p' else -1) for t in text.split()))


def main():
    for row in json.loads((HERE / 'PROVENANCE.json').read_text())['reused']:
        need(sha((ROOT / row['path']).read_bytes()) == row['sha256'], row['path'])
    ledger = load('research/master/si4-job-ledger-20260927/DEPENDENCY_LEDGER.json')
    extract = load('research/master/si4-job-ledger-20260927/inputs/SI4_EXECUTION_RECORDS.json')
    manifest = load('research/master/si4-job-ledger-20260927/inputs/MERGED_R2_CERT_MANIFEST.json')['certs']['files']
    released = {Path(r['member']).name: r for r in load('research/master/si4-source-binding-20260925/ASSET_BINDING.json')['members']}
    acq = load('research/master/watchdog-review-20260924-04/ACQUISITION.json')
    summaries = {}
    for level in ('msingles', 'mpairs', 'mtriples'):
        meta = next(r for r in acq['members'] if r['member'].endswith('/' + level + '_summary.json'))
        raw = gzip.decompress((ROOT / 'research/master/watchdog-review-20260924-04' / meta['local_path']).read_bytes())
        need(sha(raw) == meta['sha256'], 'old summary binding')
        summaries[level] = {r['job']: r for r in json.loads(raw)}
    recent = {r['job']: r for r in load('research/master/si4-job-ledger-20260927/inputs/mtriples_summary.json')}
    checked = {load('research/master/si4-pair-binding-20260927/PAIR_CHECK.json')['job'],
               load('research/master/si4-single-binding-20260927/SINGLE_CHECK.json')['job']}
    jobs = []
    by_level, by_family = defaultdict(Counter), defaultdict(Counter)
    for dep in ledger['dependencies']:
        j = dep['job']; level = j.split('_')[0]
        r = extract['records'][dep['execution_record_index']]['record']
        js = (summaries[level] if dep['stage'] == 'r2' else recent)[j]
        leaves, roots = r['leaves'], r.get('records', r.get('boxes'))
        need(leaves == js['farkas_leaves'] and roots == js['boxes'], 'execution/summary count disagreement: ' + j)
        need(signed_key(r) == signed_key(js), 'summary type mismatch')
        meta = (manifest if dep['stage'] == 'r2' else released)[j + '.jsonl.gz']
        need(meta['sha256'] == dep['certificate_sha256'], 'certificate manifest disagreement')
        size = meta['bytes']
        counts = {'jobs': 1, 'reported_leaves': leaves, 'reported_roots': roots,
                  'reported_compressed_bytes': size}
        by_level[level].update(counts)
        family = ' '.join(sorted(''.join(map(str, c)) for c, _ in signed_key(r)))
        if level == 'mtriples':
            by_family[family].update(counts)
        jobs.append({'job': j, 'stage': dep['stage'], 'record_index': dep['execution_record_index'],
                     'reported_leaves': leaves, 'reported_roots': roots,
                     'reported_compressed_bytes': size, 'certificate_sha256': meta['sha256'],
                     'fresh_full_master_tree_check': j in checked,
                     'prior_A_input_digest_in_record': dep['A_record_binds_certificate']})
    total = Counter()
    remaining = Counter()
    for row in jobs:
        vals = {'jobs': 1, **{k: row[k] for k in ('reported_leaves', 'reported_roots', 'reported_compressed_bytes')}}
        total.update(vals)
        if row['job'] not in checked:
            remaining.update(vals)
    need(total['jobs'] == 222 and total['reported_leaves'] == 28860133, 'ledger total')
    # Follow the original designated streams and last-record rule, not the
    # coupled log's seeded copies of the single/pair records.
    designated = {}
    for i, row in enumerate(extract['records']):
        r = row['record']; level = r['job'].split('_')[0]
        source = extract['sources'][row['source_index']]['path']
        suffix = {'msingles': 'kA_out/msingles.jsonl', 'mpairs': 'kA_out/mpairs.jsonl',
                  'mtriples': 'kc/kc_out/merged/coupled.jsonl'}[level]
        if row['stage'] == 'r2' and not source.endswith(suffix):
            continue
        designated[row['stage'], r['job']] = (i, r)
    catalog = defaultdict(list)
    for (stage, job), (i, r) in designated.items():
        if r.get('verdict') == 'PASS' or (r.get('checked') and r.get('complete') and 'FAIL' not in r):
            catalog[signed_key(r)].append({'job': job, 'stage': stage, 'record_index': i,
                                          'reported_leaves': r['leaves']})
    proper = {key for key in catalog if len(key) < 3}
    forced = []
    for assignment in ledger['assignments']:
        key = parse_target(assignment['target'])
        sub = {tuple(key[i] for i in ix) for n in (1, 2) for ix in combinations(range(3), n)}
        if sub & proper:
            continue
        options = sorted(catalog[key], key=lambda r: (r['reported_leaves'], r['job'], r['stage']))
        need(options and len(key) == 3, 'uncovered catalog target')
        need(any(x['job'] == assignment['job'] for x in options), 'old assignment not an option')
        forced.append({'target': assignment['target'], 'options': options,
                       'minimum_reported_leaves': options[0]['reported_leaves']})
    lower = sum(r['minimum_reported_leaves'] for r in forced)
    need(len(forced) == 66 and lower == 28289042, 'catalog-only mandatory triple floor')
    candidate = load('research/master/si4-single-binding-20260927/RECTANGLE_CHECK.json')
    removed = set(candidate['direct_jobs_conditionally_removed'])
    conditional_saving = sum(r['reported_leaves'] for r in jobs if r['job'] in removed)
    need(conditional_saving == 56, 'candidate leaf saving')
    remaining_saving = sum(r['reported_leaves'] for r in jobs if r['job'] in removed and r['job'] not in checked)
    need(remaining_saving == 48, 'already completed pair must not count as future work saved')
    need(not {r['target'] for r in forced} & set(candidate['targets_conditionally_covered']), 'candidate changes triple bottleneck')
    small = [r for r in jobs if r['reported_leaves'] < 1000]
    large = [r for r in jobs if r['reported_leaves'] > 100000]
    result = {'status': 'METADATA_VERIFIED_NO_GEOMETRIC_EXECUTION',
              'totals': total, 'not_freshly_replayed_in_full_by_master': remaining,
              'by_level': by_level, 'triple_families': by_family,
              'small_jobs_under_1000': {'jobs': len(small), 'reported_leaves': sum(r['reported_leaves'] for r in small)},
              'large_jobs_over_100000': {'jobs': len(large), 'reported_leaves': sum(r['reported_leaves'] for r in large)},
              'catalog_only_forced_triple_keys': len(forced),
              'catalog_only_triple_leaf_floor': lower,
              'selected_triple_overhead_above_this_floor': by_level['mtriples']['reported_leaves'] - lower,
              'A031_conditional_reported_leaf_saving': conditional_saving,
              'A031_conditional_not_yet_freshly_replayed_leaf_saving': remaining_saving,
              'A031_changes_any_forced_triple': False,
              'runtime_estimate': None, 'new_campaign_authorized': False,
              'next_provenance_target': max((r for r in jobs if r['stage'] == 'r2' and r['job'].startswith('mtriples_')), key=lambda r: r['reported_leaves']),
              'jobs': jobs, 'forced_targets_and_catalog_options': forced,
              'bound_change': None}
    (HERE / 'COST_CHECK.json').write_text(json.dumps(result, indent=2) + '\n')
    print('PASS metadata: 222 jobs / 28,860,133 reported leaves; 66 catalog-forced triples / floor 28,289,042.')
    print('125 small jobs account for 25,413 leaves; A031 would save only 56. No geometry executed or new sweep authorized.')


if __name__ == '__main__':
    main()
