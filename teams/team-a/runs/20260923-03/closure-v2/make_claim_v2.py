#!/usr/bin/env python3
"""closure-v2: write claim_v2.json from the pinned claim.json (7bac6d4) with bookkeeping repairs
(D3: producer_commit, independent_audit array; T2 and D4 wording; status unchanged: candidate).
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/closure-v2/make_claim_v2.py
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'teams/team-a/runs/20260923-01/closure-writeup/claim.json')
PIN = '9288aa382753771dbbf7148c1d464f299f1483f023d5b8a5eec88215c16b1b20'
RUN1 = 'teams/team-a/runs/20260923-01/'
V2 = 'teams/team-a/runs/20260923-03/closure-v2/'

b = open(SRC, 'rb').read()
assert hashlib.sha256(b).hexdigest() == PIN, 'pinned claim.json changed'
c = json.loads(b)
assert c['status'] == 'candidate' and c['id'] == 'TEAM-A-R02-FIFTEEN'

c['version'] = 2
c['version_note'] = ('Documentary revision (run 20260923-03, worker closure-v2). The statement, domain, label, '
                     'dependencies and certificates are those of version 1; only bookkeeping and wording repairs '
                     '(Team B D3, D4; Team A T2) and the audit record were changed. No status upgraded.')
c['supersedes'] = {'claim': RUN1 + 'closure-writeup/claim.json', 'sha256': PIN, 'commit': '7bac6d4',
                   'tex': RUN1 + 'closure-writeup/FIFTEEN_CORE_CLOSURE.tex',
                   'tex_sha256': 'c3809c47c0e6132703a7ef85ad97545e11f6d33435f47eea7eb64e686ef89b68'}
c['producer_commit'] = '7bac6d4'
c['status'] = 'candidate'

# D4 wording in coverage_gain
cg = c['coverage_gain']
assert 'Three routes with separate code' in cg
c['coverage_gain'] = cg.replace('Three routes with separate code',
                                'Three routes with separate producers and non-author verifiers')

# T2: complete list of double failures
dr = c['dependency_robustness']
key = 'double failures breaking every route'
assert key in dr
dr[key] = ('exactly eight pairs: {SC1, STRUCT}, {SC1, R}, {SC1, T1}, {SC1, a step of Route I\'s analysis}, '
           '{SC1, the X-mode certificates}, {R, AH1}, {R, CF1}, {R, a step of Route III\'s own lemmas or '
           'certificates}; SC1 and R are the single-survivor dependencies (SC1 failing leaves I-X, CONDITIONAL on '
           'STRUCT; R failing leaves III)')

# remaining gap: pending items have reported
rg = c['remaining_gap']
old = ('The fresh common-mode audit of the archived derivation packing => R (audit-shared-deps), the falsification '
       'search (fifteen-core-sanity), the C2 wording resolver and this synthesis\'s own non-author adversary are pending.')
if old in rg:
    rg = rg.replace(old, 'The items pending at version 1 (audit-shared-deps, fifteen-core-sanity, the C2 wording '
                         'resolver, the non-author adversary of the synthesis) have reported; see independent_audit. '
                         'Master review and a non-author check of version 2 are pending.')
    c['remaining_gap'] = rg
else:
    c['remaining_gap'] = rg + (' [v2] The items listed as pending at version 1 have reported (see independent_audit); '
                               'master review and a non-author check of version 2 are pending.')

c['independent_audit'] = [
    {'auditor': RUN1 + 'xaudit-joint-x-decide/', 'team': 'A', 'commit': 'c6f8e6f', 'object': 'Route I (JX, JX-R, JX-PROPG, JX-SPRIME, JX-CONTROLS)',
     'verdict': 'SOUND (all five; notes N1-N3 not load-bearing)', 'report': RUN1 + 'xaudit-joint-x-decide/RESULT.md'},
    {'auditor': RUN1 + 'xaudit-joint-lp-decide/', 'team': 'A', 'commit': 'c6f8e6f', 'object': 'Route II (JB-COVER, Theorem J, JB-TILE-STRONG5, JB-COR, RUN01-W-BUG)',
     'verdict': 'SOUND; one non-load-bearing wording GAP (C2 near-miss), repaired by resolve/xaudit-joint-lp-decide-f0 (7bac6d4); Theorem J unaffected',
     'report': RUN1 + 'xaudit-joint-lp-decide/RESULT.md'},
    {'auditor': RUN1 + 'xaudit-core-plus-x/', 'team': 'A', 'commit': 'c6f8e6f', 'object': 'Route III (CORE-FACTS, CORE-CORNER, Lemma 6*/7, B1, B0, Corollary B)',
     'verdict': 'SOUND; objection O1 repaired in the adversary\'s xverify.py', 'report': RUN1 + 'xaudit-core-plus-x/RESULT.md'},
    {'auditor': RUN1 + 'xaudit-closure-writeup/', 'team': 'A', 'commit': '7bac6d4', 'object': 'this synthesis, version 1 (pinned sha256 c3809c47...)',
     'verdict': 'TEAM-A-R02-FIFTEEN SOUND relative to its named inputs; Route I-X SOUND, CONDITIONAL on STRUCT; E1 and s\' controls SOUND; '
                'CERT-PROVENANCE GAP (closed by closeout/pin-route2 and pin-route3); CONSTANTS GAP (resolved); text repairs T1-T4 (applied in v2)',
     'report': RUN1 + 'xaudit-closure-writeup/RESULT.md'},
    {'auditor': RUN1 + 'audit-shared-deps/', 'team': 'A', 'commit': '7bac6d4', 'object': 'common-mode inputs shared by the routes',
     'verdict': 'SOUND on every shared input (E0, TKPG, K1/K2, packing => R, typing, T1, T2, component lemma, class lists, window-limit rows, SAT, AH1, CF1, SC1 interface, artifact versions); no unresolved objection',
     'report': RUN1 + 'audit-shared-deps/RESULT.md'},
    {'auditor': RUN1 + 'resolve/xaudit-closure-writeup-fw5f0/', 'team': 'A', 'commit': '061367e', 'object': 'objection CONSTANTS',
     'verdict': 'repair (cosmetic): overclaim about closure_constants.py; every inequality proved or checked, rs_constants.py 228 checks PASS',
     'report': RUN1 + 'resolve/xaudit-closure-writeup-fw5f0/RESOLUTION.md'},
    {'auditor': RUN1 + 'resolve/xaudit-joint-lp-decide-f0/', 'team': 'A', 'commit': '7bac6d4', 'object': 'C2 near-miss wording GAP (Route II)',
     'verdict': 'repair (wording of a witness description); Theorem J unaffected', 'report': RUN1 + 'resolve/xaudit-joint-lp-decide-f0/RESOLUTION.md'},
    {'auditor': RUN1 + 'closeout/pin-route2/', 'team': 'A', 'commit': '061367e', 'object': 'CERT-PROVENANCE, Route II certificates (24 files)',
     'verdict': 'exact-replayed on full-SHA-256-pinned bytes with the adversary\'s unmodified xv_verify.py: certs/ 6/6 COMPLETE (3,086,627 leaves), certs_full 5/5 COMPLETE (2,756,014), certs_patch INCOMPLETE (230 boxes) as stated; reproducibility, not an analytic audit',
     'report': RUN1 + 'closeout/pin-route2/REPORT.txt'},
    {'auditor': RUN1 + 'closeout/pin-route3/', 'team': 'A', 'commit': '061367e', 'object': 'CERT-PROVENANCE, Route III cert2 (41 files)',
     'verdict': 'exact-replayed on pinned bytes with the adversary\'s kernel: B1 VALID (1,236 tasks, 3,206,184 leaves), B0 VALID (7,267 tasks, 16,750,399 leaves), 0 repairs, 0 failures; negative control fails as expected; reproducibility, not an analytic audit',
     'report': RUN1 + 'closeout/pin-route3/REPORT.txt'},
    {'auditor': 'teams/team-b/runs/20260923-01/xaudit-a-fifteen/', 'team': 'B', 'commit': '9bb200c', 'commit_note': 'AUDIT.md unchanged at ac19a81; reviewed Team A commit 3952f75',
     'object': 'Route I (both modes), the statement, and the document (version 1)',
     'verdict': 'TEAM-A-R02-JX SOUND (finding F1: condition could be narrowed to W1-W5 of STRUCT, for master decision); TEAM-A-R02-JX-R SOUND; statement SOUND on Route I evidence; '
                'document SOUND-WITH-REPAIR (documentary D1-D4, applied in v2); E1 control SOUND; Routes II and III NOT audited by Team B; SC1 not re-audited by Team B',
     'report': 'git show 9bb200c:teams/team-b/runs/20260923-01/xaudit-a-fifteen/AUDIT.md'},
    {'auditor': V2, 'team': 'A', 'commit': None, 'object': 'version 2 of the write-up',
     'verdict': 'pending (non-author check of version 2 not yet done); author-side structural check only (check_v2.py ALL PASS, no TeX engine)',
     'report': None},
]
c['cross_team_findings_F1'] = ('Team B (9bb200c, sec. 3.5 and 7): Route I-X depends on STRUCT only through W1-W5, Pin and the '
                               'X-lines, re-derived from TKPG and SAT. Recorded for the master\'s decision; not adopted; Route I-X '
                               'remains CONDITIONAL on TEAM-A-R01-STRUCT.')
c['evidence'] = [V2 + 'FIFTEEN_CORE_CLOSURE_v2.tex', V2 + 'CHANGES.md', V2 + 'REPORT.txt'] + c['evidence'] + [
    RUN1 + 'xaudit-closure-writeup/RESULT.md', RUN1 + 'audit-shared-deps/RESULT.md',
    RUN1 + 'resolve/xaudit-closure-writeup-fw5f0/RESOLUTION.md', RUN1 + 'resolve/xaudit-joint-lp-decide-f0/RESOLUTION.md',
    RUN1 + 'closeout/pin-route2/REPORT.txt', RUN1 + 'closeout/pin-route3/REPORT.txt',
    'teams/team-b/runs/20260923-01/xaudit-a-fifteen/AUDIT.md @ 9bb200c']
c['replay'] = c['replay'] + [
    '/opt/homebrew/bin/python3 ' + RUN1 + 'resolve/xaudit-closure-writeup-fw5f0/rs_constants.py   # RS-CONSTANTS PASS (228 checks)',
    'cd ' + RUN1 + 'closeout/pin-route2 && /opt/homebrew/bin/python3 pin_replay.py 4 && /opt/homebrew/bin/python3 compare_prior.py   # ALL IDENTICAL',
    'cd ' + RUN1 + 'closeout/pin-route3 && PROCS=5 bash run_all.sh r1_jb r0_jb ctl_r0_nojb && /opt/homebrew/bin/python3 pin_aggregate.py   # PINNED REPLAY ALL OK',
    '/opt/homebrew/bin/python3 ' + V2 + 'canonical_compare.py   # CANONICAL COMPARE: PASS',
    '/opt/homebrew/bin/python3 ' + V2 + 'make_v2.py   # MAKE V2: OK (25 replacements)',
    '/opt/homebrew/bin/python3 ' + V2 + 'check_v2.py   # CHECK V2: ALL PASS (structure only; no TeX engine)',
    '/opt/homebrew/bin/python3 ' + V2 + 'e1_control.py   # E1 CONTROL: near=10 far=7 unclear=0 L<V True -> outside the class',
]
with open(os.path.join(HERE, 'claim_v2.json'), 'w') as fh:
    json.dump(c, fh, indent=1, ensure_ascii=False)
    fh.write('\n')
print('CLAIM V2 WRITTEN: status', c['status'], 'producer_commit', c['producer_commit'],
      'audits', len(c['independent_audit']))
