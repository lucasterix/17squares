#!/opt/homebrew/bin/python3
"""wp147-merge: completeness accounting of the independent 147/32 replay (Team A run 20260923-02).

Written by the merge worker; imports NOTHING from the kernel (wp_indep.py) or from the producer
(wp_verify.py). Exact integers / Fractions only. Checks:
  H  hashes: kernel files vs the assignment list and SHA256SUMS.txt; certificate vs PROVENANCE.json
     (04b96a7), vs the kernel's copy and vs every shard's copy; every shard output vs the hash the
     shard reported.
  A  certificate checks re-derived here: syntax, positive weights, points in [0,L']^2, distinct points,
     invariance under each of the 8 symmetries of [0,L']^2 separately, total weight < 17 W0.
  C  coverage accounting: every range file is RANGE_VERIFIED, 0 failures, empty failure_details,
     tasks_completed == tasks_assigned == range length, per-task indices == its declared range, every
     task CLOSED, same kernel hash / certificate hash / params / N in every file; union of ranges ==
     0..N-1 exactly; overlaps (if any) must agree entry by entry.
  T  totals recomputed from the per-task lists; internal identities (nodes = closed + empty + internal,
     nodes = 2*internal + #tasks); agreement with the kernel author's full run (determinism only).
  G  top-task grid re-derived from the formula in KERNEL.txt sec. 4: N = 3200 boxes, index bijection,
     the boxes tile D = [1/2,L'/2]^2 x [0,1]; root-EMPTY tasks (1 node, no slack) re-checked by an
     independent exact wall test (the whole box lies outside the wall-feasible set Omega).
Run from the worktree root:  /opt/homebrew/bin/python3 <this file>
"""
import hashlib, json, os, sys
from fractions import Fraction as Fr

RUN = "teams/team-a/runs/20260923-02"
KER = RUN + "/wp147-kernel"
SH = RUN + "/wp147-shards"
ME = RUN + "/wp147-merge"

ASSIGNED_KERNEL = {
    "wp_indep.py": "10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746",
    "inputs/WP_L1176_256.txt": "b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f",
    "tests/validate.py": "258922560176750873c07b2a1a660c674f0bbe09e6eee43f55f82d6c0e5f3b8e",
    "tests/e1_witness.py": "57725a1d2def05830162547583c7b1f35f2f26ec04df1586c47f1893eb5b852f",
    "tests/make_e1_control.py": "2a133071b899be70fb5294cd2077266da20cde8a8ba381369dae4ccfc4ff6976",
    "out/full_author_run.json": "57aad34e962208fa2853fcc38b6f38f487fdaa36fc822de46929e6e0cb734cb0",
}
# (path, sha256 reported by the shard worker)
SHARD_OUT = [
    (SH + "/shard-0/out_0000_0686.json", "6c7c02f29dc705b64242b8599e9b77a2bac3d150b2c8cf6d1f52daabddf76abd"),
    (SH + "/shard-0/out_0687_1373.json", "e7df6ef8671c5a96fd726bcd393c15ab1e258c83952b24b529183bd014229038"),
    (SH + "/shard-1/shard1_a_1374_1450.json", "5d63e2186e6e8455559a6f7f66ab1b7171f6af6063f61cab554194e67d757f01"),
    (SH + "/shard-1/shard1_b_1451_1525.json", "71516080054de6097769e2716ba35577eaa86236009787b40dd88a11d52023c5"),
    (SH + "/shard-1/shard1_c_1526_1597.json", "e9322ea620ba1389e5c2c62acea7f2653609c73f90d52e06763cea2b964e53f9"),
    (SH + "/shard-2/out_1598_1677.json", "7bdea38db4be79e582782be524011bd6c45d71c070bfdb76b2c11ba15a57dcfc"),
    (SH + "/shard-2/out_1678_1757.json", "7223297c4d956fb13c696bc0f958da2271b6bf5e8e3802dd5fd04ce157e2e256"),
    (SH + "/shard-3/out/shard3_a_1758_1830.json", "9f8dcc381c73e4437bf399dce4b58def9628be0f1ca668a6373ce6d4b673fc35"),
    (SH + "/shard-3/out/shard3_b_1831_1902.json", "8260247b197dff43db5c3a8261b5021933dd752665ba2a3475d18cb77fad7d7a"),
    (SH + "/shard-4/out_1903_2400.json", "b8279d878edd470bdad4c505e3b9874eaf19ff11042083e76d311d9f9acbeeae"),
    (SH + "/shard-4/out_2401_3031.json", "b5e281c57faaa4ff74155986494d6d7692b3870b6daf68dbce25a14f80f3f53b"),
    (SH + "/shard-5/shard5_a_3032_3115.json", "4dd7018f3f1eccda60e4a55418564f849334f54f4d021bcc9ee93df0c6c794b6"),
    (SH + "/shard-5/shard5_b_3116_3199.json", "2556e06848e3d9c2cdd9961d125d7f8629a2ef087e0ccfad5632e2bbbbcb949f"),
]
SHARD_RANGES = [(0, 1373), (1374, 1597), (1598, 1757), (1758, 1902), (1903, 3031), (3032, 3199)]

problems = []


def bad(msg):
    problems.append(msg)
    print("PROBLEM:", msg)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


# ---------------- H: hashes ----------------
print("== H: hashes")
for rel, h in ASSIGNED_KERNEL.items():
    got = sha(os.path.join(KER, rel))
    if got != h:
        bad("kernel file %s sha %s != assigned %s" % (rel, got, h))
n_sums = 0
with open(os.path.join(KER, "SHA256SUMS.txt")) as f:
    for line in f:
        if not line.strip():
            continue
        h, rel = line.split()
        n_sums += 1
        got = sha(os.path.join(KER, rel))
        if got != h:
            bad("SHA256SUMS entry %s: %s != %s" % (rel, got, h))
        if rel in ASSIGNED_KERNEL and ASSIGNED_KERNEL[rel] != h:
            bad("SHA256SUMS disagrees with assignment for %s" % rel)
print("kernel: 6 assigned hashes checked; SHA256SUMS.txt %d entries checked" % n_sums)

prov = json.load(open(ME + "/inputs/PROVENANCE_04b96a7.json"))
prov_cert = [e for e in prov["files"] if e["path"].endswith("inputs/WP_L1176_256.txt")]
assert len(prov_cert) == 1
PROV_SHA = prov_cert[0]["sha256"]
CERT = ME + "/inputs/WP_L1176_256.txt"
cert_sha = sha(CERT)
print("certificate (git show 04b96a7) sha256", cert_sha, "PROVENANCE", PROV_SHA)
if cert_sha != PROV_SHA:
    bad("certificate hash != PROVENANCE.json")
for copy in [KER + "/inputs/WP_L1176_256.txt"] + [SH + "/shard-%d/WP_L1176_256.txt" % i for i in range(6)]:
    if sha(copy) != PROV_SHA:
        bad("certificate copy %s differs" % copy)
print("kernel copy + 6 shard copies of the certificate compared with PROVENANCE")
for p, h in SHARD_OUT:
    got = sha(p)
    if got != h:
        bad("shard output %s sha %s != reported %s" % (p, got, h))
print("13 shard output files compared with the hashes reported by the shards")

# ---------------- A: certificate, re-derived ----------------
print("== A: certificate checks (own parser)")
toks = open(CERT).read().split()
for t in toks:
    if not (t.isdigit() or (t[0] == "-" and t[1:].isdigit())):
        bad("non-integer token %r" % t)
K, Lint, W0, n = (int(t) for t in toks[:4])
body = [int(t) for t in toks[4:]]
if len(body) != 3 * n:
    bad("token count %d != 3n" % len(body))
pts = [tuple(body[3 * i:3 * i + 3]) for i in range(n)]
Lp = Fr(Lint, 1 << K)
print("K=%d Lint=%d L'=%s (=%.6f) W0=%d n=%d" % (K, Lint, Lp, float(Lp), W0, n))
if Lp != Fr(147, 32):
    bad("L' != 147/32")
if W0 <= 0 or Lint <= 0:
    bad("nonpositive W0 or Lint")
wmap = {}
for (x, y, w) in pts:
    if w <= 0:
        bad("weight <= 0 at %s" % ((x, y),))
    if not (0 <= x <= Lint and 0 <= y <= Lint):
        bad("point outside [0,L']^2: %s" % ((x, y),))
    if (x, y) in wmap:
        bad("duplicate point %s" % ((x, y),))
    wmap[(x, y)] = w
syms = {
    "id": lambda x, y: (x, y), "rx": lambda x, y: (Lint - x, y), "ry": lambda x, y: (x, Lint - y),
    "rot180": lambda x, y: (Lint - x, Lint - y), "swap": lambda x, y: (y, x),
    "antiswap": lambda x, y: (Lint - y, Lint - x), "rot90": lambda x, y: (Lint - y, x),
    "rot270": lambda x, y: (y, Lint - x),
}
for name, g in syms.items():
    for (x, y), w in wmap.items():
        if wmap.get(g(x, y)) != w:
            bad("not invariant under %s at %s" % (name, (x, y)))
            break
total = sum(wmap.values())
print("total weight %d ; 17*W0 = %d ; deficit 17W0 - total = %d = %s W0" % (
    total, 17 * W0, 17 * W0 - total, Fr(17 * W0 - total, W0)))
if not total < 17 * W0:
    bad("total weight not < 17 W0")
print("8 symmetries checked separately; weights positive; points distinct and in [0,L']^2")

# ---------------- C: coverage accounting ----------------
print("== C: coverage accounting")
files = [json.load(open(p)) for p, _ in SHARD_OUT]
entry = {}          # task -> (status, nodes, slack)
src = {}
K_SHA = ASSIGNED_KERNEL["wp_indep.py"]
params0 = files[0]["params"]
N0 = files[0]["n_top_tasks"]
tot_int = tot_closed = tot_empty = 0
for (p, _), r in zip(SHARD_OUT, files):
    tag = os.path.basename(p)
    a, b = r["range_inclusive"]
    L = b - a + 1
    if r.get("schema") != "wp_indep-range/1": bad("%s schema %s" % (tag, r.get("schema")))
    if r["kernel"]["sha256"] != K_SHA: bad("%s kernel hash" % tag)
    if r["certificate"]["sha256"] != PROV_SHA: bad("%s certificate hash" % tag)
    if r["certificate"]["exact_checks"] != "PASS": bad("%s exact checks" % tag)
    if r["certificate"]["exact_check_details"]["total_weight"] != total: bad("%s total weight" % tag)
    if r["params"] != params0 or r["n_top_tasks"] != N0: bad("%s params/N differ" % tag)
    if r["status"] != "RANGE_VERIFIED": bad("%s status %s" % (tag, r["status"]))
    if r["failures"] != 0 or r["failure_details"]: bad("%s failures %s" % (tag, r["failures"]))
    if not (r["tasks_assigned"] == r["tasks_completed"] == L): bad("%s completed %s/%s" % (tag, r["tasks_completed"], L))
    idx = [t[0] for t in r["per_task"]]
    if idx != list(range(a, b + 1)): bad("%s per-task indices != declared range" % tag)
    fnodes = 0
    fslack = None
    for (ti, st, nd, sl) in r["per_task"]:
        if st != "CLOSED": bad("%s task %d status %s" % (tag, ti, st))
        if not (isinstance(nd, int) and nd >= 1 and nd % 2 == 1): bad("%s task %d nodes %r" % (tag, ti, nd))
        if sl is not None and not (isinstance(sl, int) and sl >= 0): bad("%s task %d slack %r" % (tag, ti, sl))
        if ti in entry:
            if entry[ti] != (st, nd, sl): bad("task %d: overlap with DIFFERENT results (%s, %s)" % (ti, src[ti], tag))
            else: print("note: task %d overlaps consistently (%s, %s)" % (ti, src[ti], tag))
        entry[ti] = (st, nd, sl)
        src[ti] = tag
        fnodes += nd
        if sl is not None and (fslack is None or sl < fslack): fslack = sl
    if fnodes != r["nodes"]: bad("%s node sum %d != nodes %d" % (tag, fnodes, r["nodes"]))
    if r["nodes"] != r["leaves_closed"] + r["leaves_empty"] + r["internal_nodes"]: bad("%s nodes != closed+empty+internal" % tag)
    if r["nodes"] != 2 * r["internal_nodes"] + L: bad("%s nodes != 2*internal + tasks" % tag)
    if fslack != r["min_slack"]: bad("%s min slack %s != %s" % (tag, fslack, r["min_slack"]))
    tot_int += r["internal_nodes"]; tot_closed += r["leaves_closed"]; tot_empty += r["leaves_empty"]
if N0 != 3200: bad("N != 3200")
missing = [i for i in range(N0) if i not in entry]
extra = [i for i in entry if not 0 <= i < N0]
print("files 13; tasks seen %d of N=%d; missing %d; outside %d" % (len(entry), N0, len(missing), len(extra)))
if missing: bad("missing tasks, first %s" % missing[:20])
if extra: bad("tasks outside 0..N-1: %s" % extra[:20])
for (a, b) in SHARD_RANGES:
    cnt = sum(1 for i in range(a, b + 1) if i in entry)
    print("  shard range [%d,%d]: %d/%d present" % (a, b, cnt, b - a + 1))

# ---------------- T: totals ----------------
print("== T: totals")
nodes = sum(e[1] for e in entry.values())
sl = [(e[2], i) for i, e in entry.items() if e[2] is not None]
ms, mt = min(sl)
nulls = sorted(i for i, e in entry.items() if e[2] is None)
print("nodes %d = closed leaves %d + empty leaves %d + internal %d ; 2*internal+N = %d" % (
    nodes, tot_closed, tot_empty, tot_int, 2 * tot_int + N0))
if nodes != tot_closed + tot_empty + tot_int or nodes != 2 * tot_int + N0: bad("global node identities")
print("min slack %d weight units = %s W0 at task %d; tasks with no closed leaf (slack null): %d" % (
    ms, Fr(ms, W0), mt, len(nulls)))
print("top-5 smallest slacks:", sorted(sl)[:5])
auth = json.load(open(KER + "/out/full_author_run.json"))
same = [tuple(t) for t in auth["per_task"]] == [(i,) + entry[i] for i in range(N0)]
print("per-task list equals author full run: %s ; author nodes %d min slack %d task %d" % (
    same, auth["nodes"], auth["min_slack"], auth["min_slack_task"]))
if not same or auth["nodes"] != nodes or auth["min_slack"] != ms: bad("disagreement with author run")

# ---------------- G: grid and root-EMPTY tasks ----------------
print("== G: top-task grid (formula of KERNEL.txt sec. 4, re-implemented) and root-EMPTY tasks")
p = params0
gx, gy, gm = p["grid"]
S = K + p["extra_s"]; T = p["t_bits"]
lo = 1 << (S - 1); hi = Lint << (S - K - 1); TT = 1 << T
if Fr(lo, 1 << S) != Fr(1, 2) or Fr(hi, 1 << S) != Lp / 2: bad("grid endpoints")
bx = [lo + ((hi - lo) * i) // gx for i in range(gx + 1)]
bm = [(TT * i) // gm for i in range(gm + 1)]
if bx[0] != lo or bx[-1] != hi or any(bx[i] > bx[i + 1] for i in range(gx)): bad("x breakpoints")
if bm[0] != 0 or bm[-1] != TT or any(bm[i] > bm[i + 1] for i in range(gm)): bad("m breakpoints")
if gx * gy * gm != N0: bad("grid product != N")
# index bijection (ix*gy + iy)*gm + im
seen_idx = set((ix * gy + iy) * gm + im for ix in range(gx) for iy in range(gy) for im in range(gm))
if seen_idx != set(range(N0)): bad("index map not a bijection onto 0..N-1")


def box(idx):
    ix, rem = divmod(idx, gy * gm); iy, im = divmod(rem, gm)
    return (Fr(bx[ix], 1 << S), Fr(bx[ix + 1], 1 << S), Fr(bx[iy], 1 << S), Fr(bx[iy + 1], 1 << S),
            Fr(bm[im], TT), Fr(bm[im + 1], TT))


def wall_empty(bxx):
    """True iff min(x1,y1) < r(m0) exactly, r(m) = (1+m)/(2 sqrt(1+m^2)); then no (c,m) in the box has
    c_x >= r(m) and c_y >= r(m) (r nondecreasing on [0,1]), i.e. the box misses Omega entirely."""
    x0, x1, y0, y1, m0, m1 = bxx
    v = min(x1, y1)
    return v < 0 or 4 * v * v * (1 + m0 * m0) < (1 + m0) ** 2


root_empty = [i for i in nulls if entry[i][1] == 1]
multi_null = [i for i in nulls if entry[i][1] != 1]
ok_empty = [i for i in root_empty if wall_empty(box(i))]
print("null-slack tasks: %d single-node (root EMPTY), %d multi-node (all leaves EMPTY)" % (len(root_empty), len(multi_null)))
print("single-node null-slack tasks confirmed wholly outside Omega by own exact wall test: %d/%d" % (len(ok_empty), len(root_empty)))
if len(ok_empty) != len(root_empty): bad("root-EMPTY task not confirmed: %s" % sorted(set(root_empty) - set(ok_empty))[:10])
if multi_null: print("  multi-node all-EMPTY tasks (rely on kernel's inner clip):", multi_null[:20])
# converse, informational: tasks wholly outside Omega by the test must be null-slack
we = [i for i in range(N0) if wall_empty(box(i))]
print("tasks wholly outside Omega by own test: %d ; all of them null-slack: %s" % (len(we), all(entry[i][2] is None for i in we)))

print()
if problems:
    print("MERGE ACCOUNTING: NOT VERIFIED (%d problems)" % len(problems))
    sys.exit(1)
print("MERGE ACCOUNTING: VERIFIED - 3200/3200 top tasks CLOSED, exact cover 0..3199, no overlap, 0 failures")
