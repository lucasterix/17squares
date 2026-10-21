"""sc1-audit-f0: exact evidence-integrity check for SC1 (own code; stdlib only; Fractions for all box arithmetic).

Replay (from this directory):  /opt/homebrew/bin/python3 -B check_evidence.py
Writes check_evidence.json (small) and record_manifest.json (sha256 pins of the surviving record).

Parts
 A  SHA256SUMS.txt of family-B: classify every entry as present+match / present+MISMATCH / absent.
    Also list present files that SHA256SUMS does not cover, and show (by parsing imports with ast) that no
    load-bearing file (checker.py, exact_core.py) imports any of them.
 B  Git history (read-only 'git log' / 'git diff'): the absent files were never committed; the family-B and
    xaudit-family-B directories are unchanged from their only commit to HEAD and in the worktree.
 C  Old auditor: the replay/attack logs its REPORT.md cites are absent.
 D  Cross-binding: master's committed update_certificate.json pins the same 16 certificate hashes and status counts.
 E  OWN EXACT TILING PROOF CHECK (slab-chain method; see REPORT for the proof that it implies cover + disjointness)
    of [-UMAX,UMAX]^2 by the leaf boxes of each of the 16 files, plus theta(UMAX) > pi/4.
 F  Consistency of the surviving sc1-audit replay record (out/replay_{own,prod}_k*r*.json, aggregate_*.json,
    logs/*.log) with the hash-verified certificate files: leaf counts, status counts, zero failures, exact
    minimal margins positive, the min-margin leaf exists in the certificate with status OK, aggregates recomputed.
 G  Manifest: sha256 of every file of the surviving sc1-audit record and of the certificate inputs.
"""
import ast, glob, hashlib, json, os, re, subprocess, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
FB_REL = 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B'
XA_REL = 'archive/packing17_proof_7pc6f5x7/responses/r3_20260922/xaudit-family-B'
MA_REL = 'archive/packing17_proof_7pc6f5x7/reviews/master_update_check_20260922_r3/update_certificate.json'
SA_REL = 'teams/team-a/runs/20260923-01/sc1-audit'
FB, XA, SA = (os.path.join(ROOT, p) for p in (FB_REL, XA_REL, SA_REL))
GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
UMAX = Fr(41422, 100000)
CELLS = [(k, r) for k in range(4) for r in range(4)]
res = {'pass': True, 'parts': {}}


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def need(cond, part, msg):
    if not cond:
        res['pass'] = False
        res['parts'].setdefault(part, {}).setdefault('errors', []).append(msg)
        print('  FAIL [%s] %s' % (part, msg))
    return cond


def git(*args):
    return subprocess.run([GIT, '-C', ROOT] + list(args), capture_output=True, text=True, check=True).stdout


# ---------------- A: SHA256SUMS -----------------------------------------------------------------------------------
sums = []
for line in open(os.path.join(FB, 'SHA256SUMS.txt')):
    if line.strip():
        h, name = line.split()
        sums.append((name.lstrip('*'), h))
match, mismatch, absent = [], [], []
for name, h in sums:
    p = os.path.join(FB, name)
    if not os.path.exists(p):
        absent.append(name)
    elif sha(p) == h:
        match.append(name)
    else:
        mismatch.append(name)
present = sorted(os.listdir(FB))
unlisted = sorted(set(present) - {n for n, _ in sums})
LOGS = ['driver_all.log'] + ['replay_%s.log' % g for g in
                             ('00_01', '02_03', '10_11', '12_13', '20_21', '22_23', '30_31', '32_33')]


def imports(path):
    tree = ast.parse(open(path).read())
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name.split('.')[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module.split('.')[0])
    return out


unlisted_modules = {n[:-3] for n in unlisted if n.endswith('.py')}
lb_imports = {f: sorted(imports(os.path.join(FB, f))) for f in ('checker.py', 'exact_core.py')}
need(len(sums) == 34, 'A', 'expected 34 SHA256SUMS entries, got %d' % len(sums))
need(len(match) == 25 and not mismatch, 'A', 'match %d mismatch %s' % (len(match), mismatch))
need(sorted(absent) == sorted(LOGS), 'A', 'absent set %s' % absent)
need(all(not (set(v) & unlisted_modules) for v in lb_imports.values()), 'A', 'load-bearing file imports unlisted module')
need(all(n.startswith('cert_k') or n.endswith('.py') or n.endswith('.tex') or n.endswith('.md') or n == 'replay.sh'
         for n in match), 'A', 'unexpected matched file type')
res['parts']['A'] = {'entries': len(sums), 'present_match': len(match), 'present_mismatch': mismatch,
                     'absent': sorted(absent), 'present_not_in_sums': unlisted, 'loadbearing_imports': lb_imports}
print('A: %d entries; %d present+match; %d mismatch; %d absent (%s); unlisted present: %s'
      % (len(sums), len(match), len(mismatch), len(absent), ', '.join(sorted(absent)), ', '.join(unlisted)))

# ---------------- B: git history --------------------------------------------------------------------------------------
hist_fb = git('log', '--all', '--format=%h', '--', FB_REL).split()
hist_xa = git('log', '--all', '--format=%h', '--', XA_REL).split()
ever_logs = git('log', '--all', '--format=', '--name-only', '--', *[FB_REL + '/' + n for n in LOGS]).split()
ever_xalogs = [n for n in git('log', '--all', '--format=', '--name-only', '--', XA_REL).split() if n.endswith('.log')]
wt_diff = git('diff', '--name-only', 'HEAD', '--', FB_REL, XA_REL, MA_REL).split()
hd_diff = git('diff', '--name-only', hist_fb[-1], 'HEAD', '--', FB_REL, XA_REL, MA_REL).split() if hist_fb else ['?']
head = git('rev-parse', '--short', 'HEAD').strip() if False else git('log', '-1', '--format=%h').strip()
need(len(hist_fb) == 1 and len(hist_xa) == 1, 'B', 'archive dirs have %d/%d commits' % (len(hist_fb), len(hist_xa)))
need(not ever_logs, 'B', 'a missing log was committed at some point: %s' % ever_logs)
need(not ever_xalogs, 'B', 'an old-auditor log was committed at some point: %s' % ever_xalogs)
need(not wt_diff and not hd_diff, 'B', 'archive changed: %s %s' % (wt_diff, hd_diff))
sa_tracked = git('ls-tree', '-r', '--name-only', 'HEAD', '--', SA_REL).split()
res['parts']['B'] = {'head': head, 'family_B_commits': hist_fb, 'xaudit_commits': hist_xa,
                     'missing_logs_ever_committed': ever_logs, 'old_auditor_logs_ever_committed': ever_xalogs,
                     'archive_diff_worktree_vs_HEAD': wt_diff, 'archive_diff_since_first_commit': hd_diff,
                     'sc1_audit_paths_tracked_at_HEAD': sa_tracked}
print('B: family-B/xaudit commits %s/%s; logs ever committed: %s; archive unchanged: %s; sc1-audit tracked at HEAD: %s'
      % (hist_fb, hist_xa, bool(ever_logs or ever_xalogs), not (wt_diff or hd_diff), sa_tracked))

# ---------------- C: old auditor's logs --------------------------------------------------------------------------------
xrep = open(os.path.join(XA, 'REPORT.md')).read()
cited = sorted(set(re.findall(r'[A-Za-z0-9_*/]+\.log', xrep)))
xa_present = sorted(os.listdir(XA))
xa_logs_present = [n for n in xa_present if n.endswith('.log')]
need(not xa_logs_present, 'C', 'old-auditor logs present: %s' % xa_logs_present)
res['parts']['C'] = {'cited_log_names': cited, 'log_files_present': xa_logs_present, 'files_present': xa_present}
print('C: old auditor cites %s; .log files present: %d' % (cited, len(xa_logs_present)))

# ---------------- D + E: certificates, master binding, own tiling check -------------------------------------------------
master = json.load(open(os.path.join(ROOT, MA_REL)))
mt = {tuple(t['cell']): t for t in master['SC1_tilings']}
sumsd = dict(sums)
# theta(u) = 2 atan(u) is increasing; tan(theta(UMAX)) = 2 UMAX/(1-UMAX^2) with 1-UMAX^2 > 0
need(1 - UMAX ** 2 > 0 and 2 * UMAX / (1 - UMAX ** 2) > 1, 'E', 'theta(UMAX) <= pi/4')
certs = {}
tot_status = {}
for (k, r) in CELLS:
    fn = 'cert_k%dr%d.jsonl' % (k, r)
    h = sha(os.path.join(FB, fn))
    L = [json.loads(l) for l in open(os.path.join(FB, fn))]
    st = {}
    for o in L:
        st[o['status']] = st.get(o['status'], 0) + 1
        tot_status[o['status']] = tot_status.get(o['status'], 0) + 1
    need(h == sumsd[fn] == mt[(k, r)]['sha256'], 'D', '%s hash binding' % fn)
    need(len(L) == mt[(k, r)]['leaves'] and st == mt[(k, r)]['statuses'], 'D', '%s counts vs master' % fn)
    need(all(o['k'] == k and o['r'] == r for o in L), 'E', '%s wrong cell label' % fn)
    boxes = []
    for o in L:
        a, b = Fr(o['u1'][0]), Fr(o['u1'][1]); c, d = Fr(o['u2'][0]), Fr(o['u2'][1])
        need(-UMAX <= a < b <= UMAX and -UMAX <= c < d <= UMAX, 'E', '%s box outside domain or degenerate' % fn)
        boxes.append((a, b, c, d))
    # slab-chain check
    X = sorted({x for bx in boxes for x in bx[:2]})
    need(X[0] == -UMAX and X[-1] == UMAX, 'E', '%s u1 endpoints do not reach +-UMAX' % fn)
    pos = {x: i for i, x in enumerate(X)}
    slabs = [[] for _ in range(len(X) - 1)]
    for (a, b, c, d) in boxes:
        for i in range(pos[a], pos[b]):
            slabs[i].append((c, d))
    chain_ok = True
    for i, S in enumerate(slabs):
        S.sort()
        ok = bool(S) and S[0][0] == -UMAX and S[-1][1] == UMAX and all(S[j][1] == S[j + 1][0] for j in range(len(S) - 1))
        chain_ok = chain_ok and ok
    need(chain_ok, 'E', '%s slab chain fails' % fn)
    area = sum((b - a) * (d - c) for (a, b, c, d) in boxes)
    need(area == (2 * UMAX) ** 2, 'E', '%s area identity fails' % fn)
    certs[(k, r)] = {'n': len(L), 'st': st, 'L': L, 'sha': h, 'slabs': len(slabs)}
need(tot_status == {'OK': 13336, 'F<=D': 2784}, 'D', 'total statuses %s' % tot_status)
res['parts']['D'] = {'certificate_hashes_bound': True, 'total_leaves': sum(c['n'] for c in certs.values()),
                     'total_statuses': tot_status}
res['parts']['E'] = {'UMAX': str(UMAX), 'tan_theta_UMAX': str(2 * UMAX / (1 - UMAX ** 2)),
                     'per_cell': {'%d%d' % kr: {'leaves': c['n'], 'slabs': c['slabs']} for kr, c in certs.items()},
                     'tiling_exact': all('E' not in x for x in [res['parts'].get('E', {}).get('errors', [])])}
print('D: 16 certificate hashes = SHA256SUMS = master pins; totals %s' % tot_status)
print('E: own slab-chain tiling of [-UMAX,UMAX]^2: %s (slabs per cell %s)'
      % ('PASS' if not res['parts']['E'].get('errors') else 'FAIL', sorted({c['slabs'] for c in certs.values()})))

# ---------------- F: surviving sc1-audit record -----------------------------------------------------------------------
Frec = {}
for mode in ('own', 'prod'):
    agg = {'cells': 0, 'leaves': 0, 'fd_confirmed': 0, 'ok_certified': 0, 'ok_refined': 0, 'failures': 0,
           'min': None, 'min_cell': None}
    per = {}
    logmatched = 0
    for (k, r) in CELLS:
        p = os.path.join(SA, 'out', 'replay_%s_k%dr%d.json' % (mode, k, r))
        if not need(os.path.exists(p), 'F', 'missing %s' % p):
            continue
        s = json.load(open(p)); c = certs[(k, r)]
        good = (s['mode'] == mode and s['cell'] == [k, r] and s['finished'] is True
                and s['done'] == s['total'] == c['n'] and s['fd_confirmed'] == c['st'].get('F<=D', 0)
                and s['ok_certified'] == c['st'].get('OK', 0) and s['fd_failed'] == 0 and s['ok_failed'] == 0
                and s['failures'] == [] and s['ok_certified_directly'] + s['ok_refined'] == s['ok_certified'])
        m = Fr(s['min_margin'])
        good = good and m > 0 and abs(float(m) - s['min_margin_float']) <= 1e-12 * abs(float(m))
        leaf = c['L'][s['min_margin_leaf']['idx']]
        good = good and leaf['u1'] == s['min_margin_leaf']['u1'] and leaf['u2'] == s['min_margin_leaf']['u2'] \
            and leaf['status'] == 'OK'
        need(good, 'F', '%s cell %d%d record inconsistent' % (mode, k, r))
        per['%d%d' % (k, r)] = {'min_margin_float': float(m), 'leaves': s['done']}
        agg['cells'] += 1 if good else 0
        agg['leaves'] += s['done']; agg['fd_confirmed'] += s['fd_confirmed']; agg['ok_certified'] += s['ok_certified']
        agg['ok_refined'] += s['ok_refined']; agg['failures'] += s['fd_failed'] + s['ok_failed']
        if agg['min'] is None or m < agg['min']:
            agg['min'] = m; agg['min_cell'] = [k, r, s['min_margin_leaf']]
        # the per-cell text log (if any) must agree with the JSON
        for lg in glob.glob(os.path.join(SA, 'logs', '%s_*.log' % mode)):
            for line in open(lg):
                mm = re.match(r'%s cell \((\d),(\d)\): done (\d+)/(\d+); F<=D confirmed (\d+); OK certified (\d+) '
                              r'\(direct (\d+), refined (\d+)\); failures (\d+);.* -> (\w+)' % mode, line)
                if mm and (int(mm.group(1)), int(mm.group(2))) == (k, r):
                    logmatched += 1
                    vals = [int(mm.group(i)) for i in range(3, 10)]
                    need(vals == [s['done'], s['total'], s['fd_confirmed'], s['ok_certified'],
                                  s['ok_certified_directly'], s['ok_refined'], s['fd_failed'] + s['ok_failed']]
                         and mm.group(10) == 'PASS', 'F', '%s log line disagrees with JSON' % lg)
    need(logmatched == 16, 'F', '%s: %d per-cell log lines matched, expected 16' % (mode, logmatched))
    rec = json.load(open(os.path.join(SA, 'out', 'aggregate_%s.json' % mode)))
    need(rec['pass'] is True and rec['cells'] == agg['cells'] == 16 and rec['leaves'] == agg['leaves'] == 16120
         and rec['fd_confirmed'] == agg['fd_confirmed'] == 2784 and rec['ok_certified'] == agg['ok_certified'] == 13336
         and rec['failures'] == agg['failures'] == 0 and rec['ok_refined'] == agg['ok_refined']
         and Fr(rec['min_margin']) == agg['min'] and rec['min_margin_cell'] == agg['min_cell'],
         'F', 'aggregate_%s.json disagrees with recomputation' % mode)
    Frec[mode] = {'cells': agg['cells'], 'leaves': agg['leaves'], 'fd_confirmed': agg['fd_confirmed'],
                  'ok_certified': agg['ok_certified'], 'ok_refined': agg['ok_refined'], 'failures': agg['failures'],
                  'min_margin_float': float(agg['min']), 'min_margin_ge_47_10000': agg['min'] >= Fr(47, 10000),
                  'min_margin_positive': agg['min'] > 0, 'log_lines_matched': logmatched}
    print('F: %s per-cell log lines matched and consistent: %d/16' % (mode, logmatched))
    print('F: %s record: %d/16 cells, %d leaves, F<=D %d, OK %d (refined %d), failures %d, exact min margin %.6g > 0%s'
          % (mode, agg['cells'], agg['leaves'], agg['fd_confirmed'], agg['ok_certified'], agg['ok_refined'],
             agg['failures'], float(agg['min']), ' and >= 47/10000' if agg['min'] >= Fr(47, 10000) else ''))
res['parts']['F'] = Frec

# ---------------- G: manifest pinning the surviving record ------------------------------------------------------------
man = {'purpose': 'sha256 pins of the surviving SC1 replay record (sc1-audit) and of its certificate inputs',
       'head_at_check': head, 'sc1_audit': {}, 'inputs': {}}
for dirpath, _, files in os.walk(SA):
    for f in sorted(files):
        p = os.path.join(dirpath, f)
        if '__pycache__' in p:
            continue
        man['sc1_audit'][os.path.relpath(p, ROOT)] = sha(p)
for (k, r) in CELLS:
    man['inputs'][FB_REL + '/cert_k%dr%d.jsonl' % (k, r)] = certs[(k, r)]['sha']
man['inputs'][FB_REL + '/SHA256SUMS.txt'] = sha(os.path.join(FB, 'SHA256SUMS.txt'))
man['inputs'][MA_REL] = sha(os.path.join(ROOT, MA_REL))
for f in ('sc1_exact.py', 'leaf_replay.py'):
    need(sha(os.path.join(HERE, 'copy_sc1audit', f)) == sha(os.path.join(SA, f)), 'G', 'copy of %s differs' % f)
json.dump(man, open(os.path.join(HERE, 'record_manifest.json'), 'w'), indent=1, sort_keys=True)
res['parts']['G'] = {'files_pinned': len(man['sc1_audit']) + len(man['inputs']), 'copies_identical': True}
print('G: manifest pins %d sc1-audit files + %d inputs; verifier copies byte-identical'
      % (len(man['sc1_audit']), len(man['inputs'])))

json.dump(res, open(os.path.join(HERE, 'check_evidence.json'), 'w'), indent=1, sort_keys=True, default=str)
print('EVIDENCE CHECK:', 'PASS' if res['pass'] else 'FAIL')
sys.exit(0 if res['pass'] else 1)
