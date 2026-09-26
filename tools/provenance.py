#!/usr/bin/env python3
"""Dated SHA-256 record of the core 17squares-solo artifacts (user request 26 Sep 2026, item 2a).

Writes <WS>/provenance/PROVENANCE_<UTC-stamp>.tsv (canonical list: sha256<TAB>bytes<TAB>path, sorted by path,
paths relative to the workspace) and PROVENANCE_<UTC-stamp>.md (date, per-group hashes, total hash).

Definitions (stable, so anyone can recompute):
  group hash = SHA-256 of the canonical TSV lines of that group's files (sorted by path, '\n'-terminated)
  total hash = SHA-256 of the whole canonical TSV file (union of all groups, each path once)
Excluded: __pycache__ dirs, .DS_Store, *.pyc.  Nothing is sent anywhere.
"""
import datetime
import glob
import hashlib
import os
import sys

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
GROUPS = [
    ('LOCAL-E1 (assembled statement, manuscript, chart B\', certificates, A3 checker, A5 review, exact E1 data)',
     ['phase1/A/**', 'phase1/shared/**', 'phase2/S3/s3-tex/**']),
    ('Pocket theorem (tex v1/v2, 7 certificate trees, checkers v1/v2, reviewer code)',
     ['phase1/B/b3-max-tilt/**', 'phase1/B/rev-b3/**', 'phase2/S3/s3-repairs/b3/**',
      'phase2/S3/s3-repairs/tex/pocket_theorem_v2.*']),
    ('Burns-word proof (theorem "burns" in pocket_theorem.tex, algebra scripts, lead check)',
     ['phase1/B/b3-max-tilt/pocket_theorem.tex', 'phase1/B/b3-max-tilt/code/burns_*.py',
      'phase1/B/b3-max-tilt/code/check_hypotheses.py', 'phase1/lead-checks/burns_word_check.py',
      'phase2/S3/s3-repairs/tex/pocket_theorem_v2.*']),
    ('Layered-chain lemma and chain forcing (chain_lemma.tex v1/v2, forcing.tex v1/v2, review)',
     ['phase1/B/b1-chain-lemma/**', 'phase1/B/b4-forcing/**', 'phase1/B/rev-b1-b4/**',
      'phase2/S3/s3-repairs/tex/chain_lemma_v2.*', 'phase2/S3/s3-repairs/tex/forcing_v2.*']),
    ('Reports and plans (Phase-1 report, handoff, per-agent results, 25-Sep assessment, Phase-2 plan)',
     ['BERICHT_2026-09-25.md', 'phase1/BERICHT_2026-09-26.md', 'phase1/HANDOFF.md', 'phase1/results/**',
      'phase2/PLAN.md', 'phase2/PLAN_v1.md']),
]


def files_for(patterns):
    out = set()
    for pat in patterns:
        for p in glob.glob(os.path.join(WS, pat), recursive=True):
            if os.path.isfile(p) and '__pycache__' not in p and not p.endswith(('.DS_Store', '.pyc')):
                out.add(os.path.relpath(p, WS))
    return sorted(out)


def sha(path):
    h = hashlib.sha256()
    with open(os.path.join(WS, path), 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


now = datetime.datetime.now(datetime.timezone.utc)
stamp = now.strftime('%Y%m%dT%H%M%SZ')
outdir = os.path.join(WS, 'provenance')
os.makedirs(outdir, exist_ok=True)
cache = {}
line = {}
group_rows = []
for name, pats in GROUPS:
    fl = files_for(pats)
    lines = []
    for p in fl:
        if p not in cache:
            cache[p] = (sha(p), os.path.getsize(os.path.join(WS, p)))
        h, b = cache[p]
        line[p] = f'{h}\t{b}\t{p}\n'
        lines.append(line[p])
    gh = hashlib.sha256(''.join(lines).encode()).hexdigest()
    group_rows.append((name, len(fl), sum(cache[p][1] for p in fl), gh))
tsv = ''.join(line[p] for p in sorted(line))
tsv_path = os.path.join(outdir, f'PROVENANCE_{stamp}.tsv')
open(tsv_path, 'w').write(tsv)
total = hashlib.sha256(tsv.encode()).hexdigest()
assert total == sha(os.path.relpath(tsv_path, WS))
md = [f'# Dated artifact record {now.strftime("%Y-%m-%d %H:%M:%S UTC")}', '',
      f'**Total hash (SHA-256 of `PROVENANCE_{stamp}.tsv`):** `{total}`', '',
      f'The list has {len(line)} files and {sum(v[1] for v in cache.values())} bytes. Its format is `sha256<TAB>bytes<TAB>path`, sorted by path, with paths relative to the workspace `{WS}`.',
      'A group hash is the SHA-256 of that group\'s lines, sorted and newline-terminated. The same file can belong to several groups.',
      'Recompute with `python3 tools/provenance.py`. A later run writes a new stamped file and never overwrites an old one.', '',
      '| group | files | bytes | group hash |', '|---|---|---|---|']
md += [f'| {n} | {k} | {b} | `{h}` |' for n, k, b, h in group_rows]
md += ['', 'Status: local record only. Nothing has been sent externally; external attestation (OpenTimestamps or a private GitHub repo) requires the user\'s approval.']
md_path = os.path.join(outdir, f'PROVENANCE_{stamp}.md')
open(md_path, 'w').write('\n'.join(md) + '\n')
print('\n'.join(md))
print('\nfiles:', tsv_path, md_path)
