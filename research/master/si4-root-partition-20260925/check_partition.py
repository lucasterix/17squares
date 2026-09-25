"""Complete selected root-box tiling and record binding, NOT Farkas replay.

Uses only the already cached immutable release, standard library and Fraction.
One process, 45-second elapsed cap. Does not import or execute a tree kernel.
"""
from pathlib import Path
from fractions import Fraction as F
import gzip, hashlib, io, json, signal, time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
JOB = 'mtriples_04_0e111e11-0e111e22-0e111e22_ppp'
SHA = '259dfb56000810830ab23e78418f72769c9cde097b2460b12abeaf5eb7aff197'
OUT = {'status': 'RUNNING', 'scope': 'complete root partition, structural counts and old-record binding only',
       'geometric_inequalities_replayed': False, 'SI4_admitted': False}
start, cpu = time.monotonic(), time.process_time()


def require(c, m):
    if not c:
        raise ArithmeticError(m)


def alarm(*args):
    raise TimeoutError('45-second elapsed cap')


def box(raw):
    require(isinstance(raw, list) and len(raw) == 3, 'dimension')
    out = tuple(tuple(map(F, pair)) for pair in raw)
    require(all(len(p) == 2 and p[0] < p[1] for p in out), 'positive widths')
    return out


def volume(b):
    v = F(1)
    for lo, hi in b:
        v *= hi-lo
    return v


def overlaps(a, b):
    return all(max(x, u) < min(y, v) for (x, y), (u, v) in zip(a, b))


def check_boxes(roots, targets):
    require(len(roots) == len(set(roots)), 'duplicate root')
    require(len(targets) == len(set(targets)), 'duplicate target')
    for i, a in enumerate(targets):
        require(all(not overlaps(a, b) for b in targets[i+1:]), 'target overlap')
    groups = [[] for _ in targets]
    for root in roots:
        hit = [i for i, t in enumerate(targets)
               if all(a <= u < v <= b for (a, b), (u, v) in zip(t, root))]
        require(len(hit) == 1, 'root not in exactly one target')
        groups[hit[0]].append(root)
    details = []
    for index, (target, cells) in enumerate(zip(targets, groups)):
        require(cells, 'empty target')
        cells.sort()
        for i, a in enumerate(cells):
            for b in cells[i+1:]:
                if b[0][0] >= a[0][1]:
                    break
                require(not overlaps(a, b), 'root overlap')
        actual = sum(map(volume, cells), F(0))
        require(actual == volume(target), 'volume mismatch')
        details.append({'target': index, 'roots': len(cells), 'volume': str(actual)})
    return details, groups


def count_tree(tree):
    # Count structure only. No row admissibility, branch exhaustiveness,
    # split-value validity, emptiness or Farkas positivity is asserted here.
    stack = [tree]
    leaves = splits = empty = branches = 0
    while stack:
        node = stack.pop()
        require(isinstance(node, dict), 'non-object tree node')
        kinds = [k for k in ('e', 'f', 'z', 'b') if k in node]
        require(len(kinds) == 1, 'ambiguous/unknown node type')
        kind = kinds[0]
        if kind in ('e', 'f'):
            leaves += 1
            empty += kind == 'e'
        elif kind == 'z':
            splits += 1
            stack.extend((node['lo'], node['hi']))
        else:
            branches += 1
            require(isinstance(node['c'], dict) and node['c'], 'empty branch dictionary')
            stack.extend(node['c'].values())
    return leaves, splits, empty, branches


signal.signal(signal.SIGALRM, alarm)
signal.alarm(45)
try:
    cache = ROOT/'.git/master-cache/si4-20260925/members'
    certs = cache/'teams/team-a/runs/20260924-06/c14r3-moving/work4/certs'
    raw = (certs/(JOB+'.jsonl.gz')).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SHA, 'certificate hash')
    summaries = (certs/'mtriples_summary.json').read_bytes()
    require(hashlib.sha256(summaries).hexdigest() ==
            '5926d2f03d5f15f1cef2787f90cbc974d6e3b73de5772cbc76436a0605543d21', 'summary hash')
    matches = [r for r in json.loads(summaries) if r['job'] == JOB]
    require(len(matches) == 1, 'summary job ambiguity')
    js = matches[0]
    require(not js['open'], 'reported open roots')
    summary_sha = hashlib.sha256(json.dumps(js, sort_keys=True).encode()).hexdigest()
    targets = [box(b) for b in js['init_boxes']]
    roots, counts = [], [0, 0, 0, 0]
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as g:
        for line in g:
            rec = json.loads(line)
            require(set(rec) == {'box', 'tree'}, 'root record keys')
            roots.append(box(rec['box']))
            counts = [x+y for x, y in zip(counts, count_tree(rec['tree']))]
    require(len(roots) == js['boxes'] == 1322, 'root count')
    require(counts[0] == js['farkas_leaves'] == 1732693, 'leaf count')
    detail, groups = check_boxes(roots, targets)
    # Four controls exercise this NEW metadata checker, on only one target.
    chosen = next(i for i, group in enumerate(groups) if len(group) >= 2)
    cells, target = groups[chosen], targets[chosen]
    shrunk = list(cells[0]); lo, hi = shrunk[0]; shrunk[0] = ((lo+hi)/2, hi)
    shifted = list(cells[0]); shifted[0] = (target[0][1], target[0][1]+1)
    mutants = {'drop': cells[1:], 'duplicate': cells+[cells[0]],
               'shrink': [tuple(shrunk)]+cells[1:], 'shift': [tuple(shifted)]+cells[1:]}
    caught = {}
    for name, mutant in mutants.items():
        try:
            check_boxes(mutant, [target])
        except ArithmeticError as e:
            caught[name] = str(e)
    require(len(caught) == 4, 'mutant accepted')

    audit = json.loads((HERE/'inputs/cc_replay_ppp.json').read_text())
    old_records = [json.loads(s) for s in (HERE/'inputs/kernel_A_complete.jsonl').read_text().splitlines()]
    selected = [r for r in old_records if r['job'] == JOB]
    require(len(selected) == 1, 'old A record ambiguity')
    a = selected[0]
    for name, val in [('cert_sha256', SHA), ('summary_entry_sha256', summary_sha),
                      ('verdict', 'PASS'), ('records', len(roots)), ('leaves', counts[0]),
                      ('splits', counts[1]), ('targets', len(targets))]:
        require(a[name] == audit['kA'][name] == val, 'A binding mismatch: '+name)
    require(a['core_splits'] == a['leaves_using_ch_lc_hc'] == 0, 'wrong mode')
    require(a['level'] == 'mtriples' and a['si'] == js['si'] and
            a['regions'] == js['regions'] and a['signs'] == js['signs'], 'metadata mismatch')
    old_tile = json.loads((HERE/'inputs/cc_tile_ppp.json').read_text())
    require(old_tile['TILING_OK'] and old_tile['records'] == len(roots) and
            old_tile['leaves'] == counts[0] and old_tile['zsplits'] == counts[1] and
            old_tile['init_total_volume'] == str(sum(map(volume, targets), F(0))), 'old tiling mismatch')
    # B's old output is release-bound but does not contain its input's hash.
    bn = 'teams/team-a/runs/20260924-10/si4-verify/kB_out/kB_0e111e11-0e111e22-0e111e22_ppp.json'
    bindings = json.loads((ROOT/'research/master/si4-source-binding-20260925/ASSET_BINDING.json').read_text())['members']
    binding = next(x for x in bindings if x['member'] == bn)
    braw = (cache/bn).read_bytes()
    require(hashlib.sha256(braw).hexdigest() == binding['sha256'], 'old B output hash')
    bfull = json.loads(braw); b = bfull['jobs'][JOB]
    require(not bfull['fail'] and b['checked'] and b['complete'] and b['fdomain'], 'old B incomplete')
    require((b['boxes'], b['leaves'], b['zsplits']) == (len(roots), counts[0], counts[1]), 'B counts mismatch')
    (HERE/'ROOT_BOXES.json').write_text(json.dumps(roots, default=str, separators=(',', ':'))+'\n')
    OUT.update(status='PASS_COMPLETE_ROOT_PARTITION_AND_RECORD_BINDING', job=JOB,
               certificate_sha256=SHA, summary_entry_sha256=summary_sha,
               roots=len(roots), targets=len(targets), leaves_counted=counts[0],
               spatial_nodes_counted=counts[1], empty_nodes_counted=counts[2],
               branch_nodes_counted=counts[3], target_partitions=detail,
               total_volume=str(sum(map(volume, targets), F(0))), mutants_rejected=caught,
               old_A_complete_record_content_bound=True,
               old_B_metadata_matches=True, old_B_input_digest_present=False,
               old_B_old_auditor_reports_identical_full_replay=audit['kB_all_equal'])
except TimeoutError as e:
    OUT.update(status='INCOMPLETE_CAP', reason=str(e))
except Exception as e:
    OUT.update(status='FAILED', reason=repr(e))
    raise
finally:
    signal.alarm(0)
    OUT.update(elapsed_seconds=round(time.monotonic()-start, 3), cpu_seconds=round(time.process_time()-cpu, 3))
    (HERE/'ROOT_PARTITION.json').write_text(json.dumps(OUT, indent=2)+'\n')
    print(json.dumps({k: v for k, v in OUT.items() if k != 'target_partitions'}, indent=2))
