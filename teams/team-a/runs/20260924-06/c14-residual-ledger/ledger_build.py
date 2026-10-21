"""ledger_build.py -- c14-residual-ledger (Team A run 20260924-06, A-20260923-007 rev 5).

Per-orbit C14 residual evidence ledger. Bookkeeping only: it recomputes, with its own closure code, the
per-orbit status of all 21 constant and 190 moving C14 orbits at several evidence levels, from the verdict
files of the two kernels, and cross-checks every count against the producer (c14r2-merge) and the
non-author coverage audit (c14r2-coverage-audit). It runs no Farkas arithmetic and imports no kernel or
producer/auditor code.

Evidence levels (see LEDGER):
  L1  decoupled job levels only (singles, pairs, msingles, mpairs, mtriples); a job counts iff kernel A
      (xa_replay for singles/pairs, the non-author kc for triples) AND kernel B report it complete.
  L2  all job levels, adding cpairs, mcpairs, mctriples (kernel A = non-author kc coupled extension).
  L3  the earlier ("preliminary") two-kernel criterion: the round-1 merge (cbdaffe) job set, a job counts iff
      the round-1 kernel A AND the round-1 kernel B report it complete (decoupled; kernel A had no coupled
      level).  This is the state behind "175/190 moving, 15 open orbits".
  SI20 the separate strengthened-relaxation release team-a-si20-20260924 (si 20 only); taken from the release
      note, not recomputed here.

Closure rule (refined, order-free; proved in c14r2-merge REPORT step 3-4 and audited SOUND in
c14r2-coverage-audit item 3): an orbit si is excluded at a level iff for every multiset {c1,c2,c3} of its cells
(combinations with replacement) and every sign vector (s1,s2,s3) some nonempty sub-multiset of the (cell,sign)
pairs is the key of a counted job.

Usage (from the worktree root; stdlib only; never -O):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14-residual-ledger/ledger_build.py
Writes ledger.json, ledger_jobs.json and LEDGER.txt next to this file and prints LEDGER BUILD PASS if every cross-check holds.
"""
import hashlib
import itertools
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
R2 = "teams/team-a/runs/20260923-03/c14r2-merge"
R1 = "teams/team-a/runs/20260923-01/c14-merge"
AUD = "teams/team-a/runs/20260924-06/c14r2-coverage-audit"

DEC_LEVELS = {"singles", "pairs", "triples", "msingles", "mpairs", "mtriples"}
CPL_LEVELS = {"cpairs", "ctriples", "mcpairs", "mctriples"}
ALL_LEVELS = DEC_LEVELS | CPL_LEVELS
TRI_LEVELS = {"triples", "mtriples", "ctriples", "mctriples"}
PREF = ["singles", "msingles", "pairs", "mpairs", "triples", "mtriples",
        "cpairs", "mcpairs", "ctriples", "mctriples"]  # preference when picking a closing job

PROBLEMS = []
JOBIDS = {}

DEP_LEGEND = {
    "TOK-c": "C14-TOK parts (c),(e),(g) as used for constant holes; candidate TEAM-A-R02-C14-TOK, non-author audited SOUND, "
             "NOT master-accepted beyond the scoped C14-FOUND (MASTER_LEMMAS.tex @ f2ed548).",
    "TOK-m": "C14-TOK parts (c),(e) for moving patterns ((d) is cited by producers but not needed, c14-dep-audit); candidate, "
             "audited SOUND, not master-accepted beyond the scoped C14-FOUND.",
    "C14X": "C14X.md ss1-4, 6 (W14, X14, typing, G14, sub-labels, rows B1-B3/pk/tt/tc, Farkas semantics, closure, Lemma M); "
            "TEAM-A-R03-C14X-W14/-CONST/-MOVE candidates, audited SOUND (xaudit-c14-struct-decide).",
    "TRI": "triple-level job semantics (mtriples/mctriples; X13 in c14-dep-audit); kernel A = non-author kc "
           "(c14r2-kernelA-coupled), kernel B = producer verifier.",
    "CPL": "coupled rows on the cores (ch, coupled tc, pk lc/hc); derived non-author in c14r2-kernelA-coupled/DERIVATION.md "
           "(candidate, not master-accepted).",
    "not used anywhere in L1/L2/L3": "S1, S2, W+ (only in the separate SI20 level), rank cut, WP147, CM9, F15, RC1, "
                                     "RP3/RP4, MP6/MP7, H16-R3, EXT461.",
}

LEVEL_DEPS = {
    "L1": "CONDITIONAL on TOK + C14X (+ TRI for si 155 and for the si 4 reduction). Arithmetic: both kernels complete "
          "on every counted job; coverage audit SOUND (c14r2-coverage-audit).",
    "L2": "CONDITIONAL on TOK + C14X + CPL (+ TRI). The coupled verdicts come from the non-author kc plus kernel B.",
    "L3": "Historical (round-1 cbdaffe, both kernels, decoupled). Differs from L1 ONLY by the round-2 certificates added "
          "since (a timing difference, not a criterion change; c14r2-coverage-audit item 4). Same analytic dependencies as L1.",
    "SI20": "CONDITIONAL on C14-FOUND (accepted, incl. S1, W+) + Lemma S2 (candidate) + the certificate premise; separate "
            "strengthened relaxation; si 20 only; not merged into L1/L2.",
    "accepted": "Master-accepted: only the scoped C14-FOUND analytic foundations (and the twelve orbit-20 point "
                "certificates). No level here is master-accepted as an exclusion; no theorem promotion.",
}

# Next concrete obstacles per open orbit, transcribed from the shard reports (sources cited; these are the
# producers' statements, labelled as they label them; float findings are DISCOVERY only).
OBSTACLES = {
    ("constant", 12): [
        "EXACT witness (inherited, replayed WITNESS PASS): coupled pair 0102-0102 mm "
        "(c14r2-shards/const12/witness/wit_12_c_0102-0102_mm.json) and round-1 decoupled witnesses for pairs 0102-0102 mm and "
        "triples 0001-0002-0102 pmp: those jobs can never be complete in this relaxation.",
        "Loose tilt-box enclosures (DISCOVERY, floats, not a witness): sampled point tilts are LP-infeasible but boxes stay "
        "LP-feasible down to m-width 2.4e-4 (0101-0102) and 6.1e-5..3.05e-5 (0101-0B02 pp); 0101-0102 open counts grow with depth.",
        "cpairs_12_0101-0102_pm NOT RUN: producer flt_lp raises 'unbounded dual' at depth 7 (numerical failure of the discovery "
        "LP; mov-a's rt_run.py guard is a known workaround, not applied to const12).",
        "Planning statement (proved only for the witnessed jobs): 22 sign vectors in 12 multisets need coupled triple jobs "
        "(3200 initial boxes; none run). Sources: c14r2-shards/const12/RESULT_RUN04.md 'Obstacles', REPORT.txt ss69-130.",
    ],
    ("constant", 20): [
        "8 EXACT coupled relaxation witnesses (c14-orbit20 R2, re-derived there: points of the coupled R14^X14) for the same-cell "
        "pair jobs 0101-0101 and 0202-0202 (pp, mm, pm, mp): those PAIR jobs can never be complete at L1/L2. A pair witness does "
        "not make the containing triples feasible, so closing si 20 at L1/L2 would need (coupled) triple jobs, none run. The SI20 "
        "release instead closes si 20 in the strengthened relaxation (S1, W+ and Lemma S2 [candidate]). Sources: "
        "c14-orbit20/REPORT.txt R2-R3, si20-release/SI20_RELEASE.md.",
    ],
    ("moving", 4): [
        "{a,h,h} = {0e001e11, 0e111e22, 0e111e22}: only sign class (a-, h-, h+) open; job mtriples_04_0e001e11-0e111e22-0e111e22_mpm "
        "has 31 open time-limit (T) boxes; obstacle TIME only, no LP-feasible centre (mov-d RESULT_RUN04.md).",
        "{c,h,h} = {0e111e11, 0e111e22, 0e111e22}: 6 sign classes; ppp (19 T boxes) and ppm (22 T boxes) partial, pmm/mpp/mpm/mmm "
        "not started; est. 8-9 CPU h; TIME only (mov-d).",
        "Why triples are needed: the decoupled pair h-h has an LP-feasible centre near 42.5 deg for signs mm, mp, pm "
        "(DISCOVERY, floats); coupled mcpairs h-h pp/pm are incomplete (mov-d).",
    ],
    ("moving", 138): [
        "All 11 L2-open multisets contain the hole cell E = 1e220e22 (AEE, BDE, BEE, BEG, BEH, CDE, CEE, DEE, EEE, EEG, EEH). "
        "Obstacle COST, not an LP-feasible point: no 'F' leaf in any run-04 job, no exact witness (mov-a RESULT_RUN04.md).",
        "Partial resumable jobs: CDE 5/8 signs complete, mpm 29/32 boxes, mmp partial, mmm not started; BEG ppp 21/32 boxes; "
        "EEG ppp 27 boxes certified/106 leaves open; mcpairs E-E pp 59 open leaves. Est. cost (2 procs): one-E triples "
        "0.7-0.9 h/sign, EE-X triples ~3 h/sign, EE pair ~5 h/sign.",
        "flt_lp 'unbounded dual' crash (ABE pmm, CDE ppm) handled by the rt_run.py guard (box reported uncertified and bisected); "
        "both jobs then completed and verified.",
        "At L1 (decoupled only) 39 multisets are open; the extra 28 are closed only by mcpairs/mctriples.",
    ],
    ("moving", 111): [
        "L1 residual {0e000e11, 0e001e22, 0e110e00} (8 sign classes): EXACT decoupled triple witnesses for sign ppp "
        "(w111_tri_*_ppp_decoupled.json, WITNESS PASS; witness_subpairs.py ALL SUB-MULTISET RESTRICTIONS PASS; validity taken "
        "from the producer, not re-derived here): no decoupled job can close its ppp class, so the multiset stays open at L1. Closed at L2 by "
        "mcpairs_111_0e000e11-0e001e22 (4 signs). Source: mov-coupled RESULT_RUN04.md.",
    ],
    ("moving", 120): [
        "L1 residual {x, 0e001e22, 1e220e00}, x in 6 cells (48 sign classes): EXACT decoupled triple witnesses "
        "for sign ppp (w120_tri_0[0-5]_ppp_decoupled.json; producer-verified): no decoupled job can close these ppp classes. Closed at L2 by 24 load-bearing mcpairs "
        "(6 families x 4 signs, coupled_needed.json). Source: mov-coupled RESULT_RUN04.md.",
    ],
    ("moving", 185): [
        "L1 residual {a_i, x, 0e220e00} (9 multisets, 72 sign classes): decoupled triples {a_i, x, b1} are LP-feasible at centre "
        "tilts (DISCOVERY, floats; no exact witness claimed). Closed at L2 by the coupled mcpairs {a1,a2,a3} x X (36 complete). "
        "Source: mov-c REPORT.txt.",
    ],
}


def prob(msg):
    PROBLEMS.append(msg)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def code(cell):
    # legacy producer records (08b11ad) write a region without sub-labels as (ix, iy) = (ix, '*', iy, '*')
    if len(cell) == 2:
        cell = (cell[0], "*", cell[1], "*")
    return f"{cell[0]}{cell[1]}{cell[2]}{cell[3]}"


def fam_of(level):
    return "moving" if level.startswith("m") else "constant"


def level_of(job):
    return job.split("_", 1)[0]


def jkey(fam, si, regions, signs):
    return (fam, si, tuple(sorted((code(r), int(s)) for r, s in zip(regions, signs))))


def last_records(path):
    out = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                r = json.loads(line)
                out[r["job"]] = r
    return out


# ---------------------------------------------------------------- inputs
def load_summaries(certdir):
    recs = {}
    for fn in sorted(os.listdir(certdir)):
        if fn.endswith("_summary.json"):
            for r in json.load(open(os.path.join(certdir, fn))):
                if r["job"] in recs:
                    prob(f"duplicate summary record {r['job']} in {certdir}")
                recs[r["job"]] = r
    return recs


def load_cells(verify):
    cells = {}
    for fam, key in (("constant", "closure"), ("moving", "closure_moving")):
        for e in verify.get(key, []):
            cells[(fam, e["si"])] = {"cells": [tuple(c) for c in e["cells"]], "holes": e["holes"]}
    return cells


def kernelB_final(r2recs, r1recs, r1verify, r2man, r1man):
    """Kernel B verdict per round-2 job: fresh kB_out views where present, else the cbdaffe verify.json,
    the latter only if the summary record AND the certificate bytes are unchanged since cbdaffe."""
    fresh = {}
    for fn in sorted(os.listdir(f"{R2}/kB_out")):
        d = json.load(open(f"{R2}/kB_out/{fn}"))
        if d.get("fail"):
            prob(f"kB view {fn} has failures")
        for j, r in d["jobs"].items():
            if j in fresh and fresh[j]["complete"] != r["complete"]:
                prob(f"kB views disagree on {j}")
            fresh[j] = r
    out, src = {}, Counter()
    for j in r2recs:
        if j in fresh:
            out[j] = bool(fresh[j]["complete"]) and bool(fresh[j].get("checked", True))
            src["kB_out"] += 1
            continue
        old = r1verify["jobs"].get(j)
        if old is None:
            out[j] = False
            src["missing"] += 1
            continue
        same_rec = r1recs.get(j) == r2recs[j]
        fn = j + ".jsonl.gz"
        a, b = r2man.get(fn), r1man.get(fn)
        same_bytes = (a is None and b is None) or (a is not None and b is not None and a["sha256"] == b["sha256"])
        if not (same_rec and same_bytes):
            prob(f"job {j}: no fresh kernel-B verdict and record/bytes changed since cbdaffe")
            out[j] = False
            continue
        out[j] = bool(old["complete"]) and bool(old.get("checked", True))
        src["cbdaffe_verify"] += 1
    return out, src


def kernelA_final(r2recs, kadir, kcfile):
    ka = {}
    for lev in ("singles", "msingles", "pairs", "mpairs"):
        ka.update(last_records(f"{kadir}/{lev}.jsonl"))
    kc = last_records(kcfile) if kcfile else {}
    out = {}
    for j in r2recs:
        lev = level_of(j)
        if lev in ("singles", "msingles", "pairs", "mpairs"):
            r = ka.get(j)
            out[j] = bool(r and r.get("checked") and r.get("complete"))
        else:
            r = kc.get(j)
            out[j] = bool(r and r.get("verdict") == "PASS")
    return out


# ---------------------------------------------------------------- closure
def closure(cells, complete_keys, fam, si):
    """Return (open multisets -> list of open sign classes, used jobs) under the refined order-free rule."""
    cl = cells
    n = len(cl)
    open_ms = {}
    used = set()
    for ms in itertools.combinations_with_replacement(range(n), 3):
        opens = []
        for sv in itertools.product((1, -1), repeat=3):
            best = None
            for r in (1, 2, 3):
                for sub in itertools.combinations(range(3), r):
                    k = (fam, si, tuple(sorted((code(cl[ms[i]]), sv[i]) for i in sub)))
                    j = complete_keys.get(k)
                    if j is not None:
                        rank = min(PREF.index(level_of(x)) for x in j)
                        if best is None or rank < best[0]:
                            best = (rank, sorted(j, key=lambda x: PREF.index(level_of(x)))[0])
            if best is None:
                cls = " ".join(sorted(("p" if sv[i] > 0 else "m") + code(cl[ms[i]]) for i in range(3)))
                if cls not in opens:
                    opens.append(cls)
            else:
                used.add(best[1])
        if opens:
            open_ms["-".join(code(cl[i]) for i in ms)] = sorted(opens)
    return open_ms, used


def keyset(recs, verdicts, levels):
    ks = defaultdict(list)
    for j, r in recs.items():
        if level_of(j) in levels and verdicts.get(j):
            ks[jkey(fam_of(level_of(j)), r["si"], r["regions"], r["signs"])].append(j)
    return ks


# ---------------------------------------------------------------- main
def main():
    inputs = {}
    for p in (f"{R2}/OPEN_SET_R2.json", f"{R2}/open_signs.json", f"{R2}/r2_closure.json",
              f"{R2}/MERGED_R2_CERT_MANIFEST.json", f"{R1}/MERGED_CERT_MANIFEST.json", f"{R1}/certs/verify.json",
              f"{R1}/OPEN_SET.json", f"{AUD}/aud_and_jobs.txt", f"{AUD}/aud_closure.json",
              f"{R2}/kc/kc_out/merged/coupled.jsonl"):
        inputs[p] = sha256(p)

    r2recs = load_summaries(f"{R2}/certs")
    r1recs = load_summaries(f"{R1}/certs")
    r1verify = json.load(open(f"{R1}/certs/verify.json"))
    r2man = json.load(open(f"{R2}/MERGED_R2_CERT_MANIFEST.json"))["certs"]["files"]
    r1man = json.load(open(f"{R1}/MERGED_CERT_MANIFEST.json"))["dirs"]["certs"]["files"]
    cells = load_cells(r1verify)
    # cross-check the cell lists against every round-2 kernel-B view
    for fn in sorted(os.listdir(f"{R2}/kB_out")):
        d = json.load(open(f"{R2}/kB_out/{fn}"))
        c2 = load_cells(d)
        for k, v in c2.items():
            if cells[k]["cells"] != v["cells"]:
                prob(f"cell list differs for {k} in {fn}")
    if len([k for k in cells if k[0] == "constant"]) != 21 or len([k for k in cells if k[0] == "moving"]) != 190:
        prob("orbit counts are not 21 + 190")

    # ---- final (round-2) verdicts
    kB, kBsrc = kernelB_final(r2recs, r1recs, r1verify, r2man, r1man)
    kA = kernelA_final(r2recs, f"{R2}/kA_out", f"{R2}/kc/kc_out/merged/coupled.jsonl")
    AND = {j: kA[j] and kB[j] for j in r2recs}
    one_only = sorted(j for j in r2recs if kA[j] != kB[j])
    and_set = sorted(j for j, v in AND.items() if v)
    aud_set = sorted(l.strip() for l in open(f"{AUD}/aud_and_jobs.txt") if l.strip())
    if and_set != aud_set:
        prob(f"AND set differs from the audit's: {len(set(and_set) ^ set(aud_set))} jobs")
    if one_only:
        prob(f"{len(one_only)} jobs complete in one kernel only")

    # ---- round-1 (L3) verdicts
    kA1 = kernelA_final(r1recs, f"{R1}/kernelA_out", None)
    kB1 = {j: bool(r1verify["jobs"].get(j, {}).get("complete")) and bool(r1verify["jobs"].get(j, {}).get("checked", True))
           for j in r1recs}
    AND1 = {j: kA1[j] and kB1[j] for j in r1recs}
    B1all = {j: kB1[j] for j in r1recs}

    modes = {
        "L1": keyset(r2recs, AND, DEC_LEVELS),
        "L1_pairs_only": keyset(r2recs, AND, DEC_LEVELS - TRI_LEVELS),
        "L2": keyset(r2recs, AND, ALL_LEVELS),
        "L2_no_triples": keyset(r2recs, AND, ALL_LEVELS - TRI_LEVELS),
        "L3": keyset(r1recs, AND1, DEC_LEVELS),
        "L3_B_with_coupled": keyset(r1recs, B1all, ALL_LEVELS),
    }

    # job origin (shard) per round-2 job file
    def origin(j):
        e = r2man.get(j + ".jsonl.gz")
        if e is None:
            return ["summary-only"]
        o = e.get("origin", "")
        if "/c14r2-shards/" in o:
            return ["r2:" + o.split("/c14r2-shards/")[1].split("/")[0]]
        if "/c14-merge/certs/" in o:
            e1 = r1man.get(j + ".jsonl.gz", {})
            srcs = []
            for h in e1.get("hard_link_of", []):
                if h.startswith("c14-shards/"):
                    srcs.append("r1:" + h.split("/")[1])
                elif "c14-struct-decide" in h or h.startswith("producer") or "08b11ad" in h:
                    srcs.append("r1:c14-struct-decide")
                else:
                    srcs.append("r1:" + h.split("/")[0])
            return sorted(set(srcs)) or ["r1:?"]
        return ["?"]

    orbits = []
    totals = defaultdict(Counter)
    for (fam, si) in sorted(cells, key=lambda k: (k[0] != "constant", k[1])):
        cl = cells[(fam, si)]["cells"]
        nms = len(list(itertools.combinations_with_replacement(range(len(cl)), 3)))
        row = {"family": fam, "si": si, "holes": cells[(fam, si)]["holes"], "n_cells": len(cl),
               "n_multisets": nms, "levels": {}}
        for m, ks in modes.items():
            op, used = closure(cl, ks, fam, si)
            ent = {"closed": not op, "open_multisets": len(op),
                   "open_sign_classes": sum(len(v) for v in op.values())}
            if m in ("L1", "L2", "L3"):
                ent["used_jobs"] = len(used)
                ent["used_by_level"] = dict(sorted(Counter(level_of(j) for j in used).items()))
                if m != "L3":
                    sc = Counter()
                    for j in used:
                        for o in origin(j):
                            sc[o] += 1
                    ent["used_by_origin"] = dict(sorted(sc.items()))
                    JOBIDS[f"{fam}:{si}:{m}"] = sorted(used)
                if op and m in ("L1", "L2"):
                    ent["open"] = op
                elif op:
                    ent["open_multiset_names"] = sorted(op)
            row["levels"][m] = ent
            totals[m]["closed_" + fam] += int(not op)
            totals[m]["open_multisets_" + fam] += len(op)
            totals[m]["open_sign_classes_" + fam] += ent["open_sign_classes"]
        L1, L2 = row["levels"]["L1"]["closed"], row["levels"]["L2"]["closed"]
        deps = ["TOK-c" if fam == "constant" else "TOK-m", "C14X"]
        need = []
        if L1:
            if not row["levels"]["L1_pairs_only"]["closed"]:
                need.append("TRI")
        elif L2:
            need.append("CPL")
            if not row["levels"]["L2_no_triples"]["closed"]:
                need.append("TRI")
        row["closure_needs"] = need
        row["analytic_dependencies"] = deps + need

        def attempted(level_name, levels_ok):
            opcls = set()
            for v in row["levels"][level_name]["open"].values():
                opcls.update(v)
            att = []
            for j, r in r2recs.items():
                lev = level_of(j)
                if r["si"] != si or fam_of(lev) != fam or AND[j] or lev not in levels_ok:
                    continue
                toks = Counter(("p" if s_ > 0 else "m") + code(c) for c, s_ in zip(r["regions"], r["signs"]))
                if any(not (toks - Counter(cls.split())) for cls in opcls) and lev not in ("singles", "msingles"):
                    att.append({"job": j, "kA": kA[j], "kB": kB[j], "origin": origin(j),
                                "open_boxes_in_summary": len(r.get("open") or [])})
            return sorted(att, key=lambda x: x["job"])
        if not L1:
            row["levels"]["L1"]["attempted_incomplete_jobs"] = attempted("L1", DEC_LEVELS)
        if not L2:
            row["levels"]["L2"]["attempted_incomplete_jobs"] = attempted("L2", ALL_LEVELS)
        row["next_obstacles"] = OBSTACLES.get((fam, si), [])
        orbits.append(row)

    # ---------------------------------------------------------- cross-checks against producer and audit
    os2 = json.load(open(f"{R2}/OPEN_SET_R2.json"))["open"]
    sg2 = json.load(open(f"{R2}/open_signs.json"))
    audc = json.load(open(f"{AUD}/aud_closure.json"))

    def canon_ms(s):
        return tuple(sorted(s.split("-")))

    for lvl, tag, sgk in (("L1", "AD_refined", "D"), ("L1", "BD_refined", "D"),
                          ("L2", "AC_refined", "C"), ("L2", "BC_refined", "C")):
        for row in orbits:
            fam, si = row["family"], row["si"]
            mine = row["levels"][lvl].get("open", {})
            theirs = os2[tag][fam].get(str(si), [])
            if sorted(canon_ms(x) for x in mine) != sorted(canon_ms(x) for x in theirs):
                prob(f"{lvl} vs OPEN_SET_R2 {tag} differs at {fam} {si}")
            pre = ("c" if fam == "constant" else "m") + str(si)
            ts = sg2[sgk].get(pre, {})
            a = {canon_ms(k): sorted(tuple(sorted(c.split())) for c in v) for k, v in mine.items()}
            b = {canon_ms(k): sorted(tuple(sorted(c.split())) for c in v) for k, v in ts.items()}
            if a != b:
                prob(f"{lvl} sign classes differ from open_signs {sgk} at {fam} {si}")
            ao = audc["open_lists"][sgk][fam].get(str(si), [])
            if sorted(canon_ms(x) for x in mine) != sorted(canon_ms(x) for x in ao):
                prob(f"{lvl} vs audit open_lists {sgk} differs at {fam} {si}")
    # L3 against the audit's reconstruction and the round-1 OPEN_SET.json
    pr = audc["prelim_reconstruction"]["AND_B_base_only_D"]
    l3m = {str(r["si"]): r["levels"]["L3"]["open_multisets"] for r in orbits
           if r["family"] == "moving" and not r["levels"]["L3"]["closed"]}
    l3c = {str(r["si"]): r["levels"]["L3"]["open_multisets"] for r in orbits
           if r["family"] == "constant" and not r["levels"]["L3"]["closed"]}
    if l3m != pr["moving_open"]:
        prob(f"L3 moving open differs from audit prelim reconstruction: {l3m} vs {pr['moving_open']}")
    if l3c != pr["const_open"]:
        prob(f"L3 constant open differs from audit prelim reconstruction: {l3c} vs {pr['const_open']}")
    l3bc = {str(r["si"]): r["levels"]["L3_B_with_coupled"]["open_multisets"] for r in orbits
            if r["family"] == "constant" and not r["levels"]["L3_B_with_coupled"]["closed"]}

    # ---------------------------------------------------------- SI20 (separate release; not recomputed)
    si20_note = ("SI20 (team-a-si20-20260924, candidate): si 20 closed, 0 of 1140 multisets open, under the "
                 "strengthened relaxation (C14-FOUND incl. S1, W+ + Lemma S2 [candidate] + certificate premise). "
                 "Evidence c14-orbit20-2 (producer), si20-kernel-check (non-author 4854/4854 PASS), "
                 "si20-closure-audit, xaudit-c14-orbit20-2. Not recomputed here.")
    for row in orbits:
        if row["family"] == "constant" and row["si"] == 20:
            # SI20 enumerates multisets of three (cell, sign) TYPES over the 9 cells listed in
            # c14-orbit20-2/closure20.py (CELLS); 18 types give C(20,3) = 1140 type multisets.
            si20_cells = ["0101", "0102", "010B", "0201", "0202", "020B", "0B01", "0B02", "0B0B"]
            src = open("teams/team-a/runs/20260923-04/c14-orbit20-2/closure20.py").read()
            mine = [code(c) for c in cells[("constant", 20)]["cells"]]
            ok = (sorted(mine) == sorted(si20_cells) and repr(si20_cells) .replace("'", '"') in src
                  and len(list(itertools.combinations_with_replacement(range(2 * len(mine)), 3))) == 1140)
            if not ok:
                prob("si 20 cells differ from the SI20 closure's CELLS or type count is not 1140")
            row["levels"]["SI20"] = {"closed": True, "open_multisets": 0, "source": si20_note,
                                     "cells_equal_SI20_CELLS_and_1140_type_multisets": ok}
        else:
            row["levels"]["SI20"] = {"closed": None, "note": "not in SI20 scope"}

    tot = {m: dict(sorted(v.items())) for m, v in totals.items()}
    out = {
        "note": ("CONDITIONAL bookkeeping ledger (no theorem promotion). Open = not excluded by the counted "
                 "certificates at that level; NOT a claim that a packing exists. Bounds 461300/99853 < s_17 <= U."),
        "inputs_sha256": inputs,
        "kernelB_verdict_sources": dict(kBsrc),
        "n_jobs_round2": len(r2recs), "n_and_complete_round2": len(and_set), "n_one_kernel_only": len(one_only),
        "n_jobs_round1": len(r1recs), "n_and_complete_round1": sum(AND1.values()),
        "totals": tot,
        "dependency_legend": DEP_LEGEND,
        "level_dependency_status": LEVEL_DEPS,
        "L3_kernelB_with_coupled_constant_open": l3bc,
        "problems": PROBLEMS,
        "orbits": orbits,
    }
    with open(os.path.join(HERE, "ledger.json"), "w") as f:
        json.dump(out, f, indent=None, separators=(",", ":"), sort_keys=False)
        f.write("\n")
    with open(os.path.join(HERE, "ledger_jobs.json"), "w") as f:
        f.write("{\n")
        items = sorted(JOBIDS.items())
        for i, (k, v) in enumerate(items):
            f.write(json.dumps(k) + ":" + json.dumps(v, separators=(",", ":")) + ("," if i < len(items) - 1 else "") + "\n")
        f.write("}\n")
    write_txt(out)
    print("jobs r2", len(r2recs), "AND", len(and_set), "one-kernel-only", len(one_only), "kB sources", dict(kBsrc))
    print("jobs r1", len(r1recs), "AND", sum(AND1.values()))
    for m in ("L1", "L2", "L3", "L3_B_with_coupled", "L1_pairs_only", "L2_no_triples"):
        print(m, tot[m])
    print("problems:", len(PROBLEMS))
    for p in PROBLEMS[:20]:
        print("  ", p)
    print("LEDGER BUILD PASS" if not PROBLEMS else "LEDGER BUILD FAIL")


def write_txt(out):
    L = []
    A = L.append
    A("# C14 per-orbit residual evidence ledger")
    A("")
    A("Generated by ledger_build.py (do not edit by hand). Team A run 20260924-06, worker c14-residual-ledger,")
    A("task A-20260923-007 revision 5. Full per-orbit data (all 21 + 190 orbits): ledger.json; closing job ids: ledger_jobs.json.")
    A("")
    A("Scope. C14 = admissible packings of 17 closed unit squares in [0,L]^2, L <= V = 11689/2500 (treated in [0,V]^2),")
    A("interiors disjoint, boundary contact allowed, open chords, generic phases (C14-TOK), with EXACTLY three unsigned")
    A("tilts in (1/64, pi/4] (m = tan(t/2) in [1/128, 41422/100000], both signs) and fourteen tilts <= 1/64. 'Open' means")
    A("not excluded by the counted certificates at that level; it is NOT a claim that a packing exists. No theorem")
    A("promotion. Bounds unchanged: 461300/99853 < s_17 <= U. G is unresolved. E1 has 7 tilts > 1/64 and is outside C14.")
    A("")
    A("## Evidence levels and their dependency status")
    A("")
    A("Closure rule at every level (refined, order-free; proof: c14r2-merge REPORT steps 1-4; audited SOUND in")
    A("c14r2-coverage-audit item 3): orbit si is excluded iff for every multiset of three cells and every sign vector some")
    A("nonempty sub-multiset of (cell, sign) pairs is the key of a counted job.")
    A("")
    for k in ("L1", "L2", "L3", "SI20", "accepted"):
        A(f"- {k}: " + {"L1": "decoupled job levels (singles, pairs, msingles, mpairs, mtriples); a job counts iff kernel A "
                              "(xa_replay; kc for triples) AND kernel B report it complete. ",
                        "L2": "all job levels, adding cpairs, mcpairs, mctriples (kernel A = non-author kc). ",
                        "L3": "the earlier two-kernel criterion: the round-1 merge (cbdaffe), round-1 kernel A AND "
                              "kernel B, decoupled. ",
                        "SI20": "the separate SI20 release (si 20 only, strengthened relaxation). ",
                        "accepted": ""}[k] + out["level_dependency_status"][k])
    A("")
    A("Dependency codes (per-orbit column 'needs'):")
    for k, v in out["dependency_legend"].items():
        A(f"- {k}: {v}")
    A("")
    A("## Orbits open at some level")
    A("")
    A("Entry = open multisets / open sign classes, or x if excluded. SI20: x = closed by the SI20 release, - = out of its")
    A("scope. Every orbit not listed is excluded at L1, L2 and L3. 'closing jobs' = counted jobs used by the L2 closure")
    A("(for an open orbit: of its closed part), by origin shard (r1 = round-1 shard or producer c14-struct-decide,")
    A("r2 = round-2 shard).")
    A("")
    A("| family | si | holes | cells | multisets | L1 | L2 | L3 | SI20 | needs | closing jobs at L2 by origin |")
    A("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in out["orbits"]:
        lv = r["levels"]
        if lv["L1"]["closed"] and lv["L2"]["closed"] and lv["L3"]["closed"]:
            continue

        def cell(e):
            return "x" if e["closed"] else f"{e['open_multisets']}/{e['open_sign_classes']}"
        s20 = "x" if lv["SI20"].get("closed") else "-"
        org = ", ".join(f"{k} {v}" for k, v in lv["L2"].get("used_by_origin", {}).items())
        A(f"| {r['family']} | {r['si']} | {r['holes']} | {r['n_cells']} | {r['n_multisets']} | "
          f"{cell(lv['L1'])} | {cell(lv['L2'])} | {cell(lv['L3'])} | {s20} | {','.join(r['closure_needs']) or '-'} | {org} |")
    A("")
    A("Totals:")
    for m in ("L1", "L2", "L3"):
        t = out["totals"][m]
        A(f"- {m}: constant {t['closed_constant']}/21 excluded, moving {t['closed_moving']}/190 excluded; open multisets "
          f"constant {t['open_multisets_constant']}, moving {t['open_multisets_moving']}; open sign classes "
          f"constant {t['open_sign_classes_constant']}, moving {t['open_sign_classes_moving']}.")
    t1, t2 = out["totals"]["L1_pairs_only"], out["totals"]["L2_no_triples"]
    A(f"- Sub-levels: L1 without triples excludes {t1['closed_moving']}/190 moving (si 155 needs mtriples at L1); "
      f"L2 without triples excludes {t2['closed_moving']}/190 moving (si 155 also closes by mcpairs).")
    A("- SI20: si 20 excluded (separate candidate). L2 + SI20 would leave constant si 12 only, moving si 4 and si 138.")
    A(f"- L3 with kernel-B coupled cpairs (round 1, kernel A could not check): constant open {out['L3_kernelB_with_coupled_constant_open']}.")
    A("")
    A("## Exact remaining C14 complement (per level; cells written ix lx iy ly)")
    A("")
    for r in out["orbits"]:
        lv = r["levels"]
        for m in ("L2", "L1"):
            e = lv[m]
            if e["closed"]:
                continue
            if m == "L1" and not lv["L2"]["closed"]:
                extra = {k: v for k, v in e["open"].items() if lv["L2"]["open"].get(k) != v}
                if not extra:
                    continue
                A(f"- {r['family']} si {r['si']}, L1 only (in addition to / enlarging the L2 residual): {len(extra)} multisets")
                items = extra
            else:
                A(f"- {r['family']} si {r['si']}, {m}: {e['open_multisets']} multisets, {e['open_sign_classes']} sign classes")
                items = e["open"]
            for k, v in items.items():
                if len(v) == 8:
                    A(f"    {k}: all 8 sign vectors")
                else:
                    A(f"    {k}: {'; '.join(v)}")
    A("")
    A("## Attempted but incomplete jobs inside the residual (job, kernel A, kernel B, origin, open boxes in summary)")
    A("")
    A("'summary-only' = the merged summary holds a record but no certificate file (never load-bearing).")
    for r in out["orbits"]:
        for m in ("L2", "L1"):
            a = r["levels"][m].get("attempted_incomplete_jobs")
            if a is None:
                continue
            A(f"- {r['family']} si {r['si']} ({m} residual): {len(a)} jobs")
            for x in a:
                A(f"    {x['job']}  A={int(x['kA'])} B={int(x['kB'])}  {','.join(x['origin'])}  open={x['open_boxes_in_summary']}")
    A("")
    A("## Next concrete obstacles per open orbit (from the shard reports; floats are DISCOVERY only)")
    A("")
    for r in out["orbits"]:
        if r["next_obstacles"]:
            A(f"- {r['family']} si {r['si']}:")
            for o in r["next_obstacles"]:
                A(f"    * {o}")
    A("")
    A("## Cross-checks performed by ledger_build.py (all must hold for LEDGER BUILD PASS)")
    A("")
    A(f"- round-2 jobs {out['n_jobs_round2']}; AND-complete {out['n_and_complete_round2']} (equal to the audit's "
      f"aud_and_jobs.txt); complete in one kernel only: {out['n_one_kernel_only']}; kernel-B verdict sources "
      f"{out['kernelB_verdict_sources']} (cbdaffe verdicts only where summary record and certificate sha256 are unchanged).")
    A(f"- round-1 jobs {out['n_jobs_round1']}; AND-complete {out['n_and_complete_round1']}.")
    A("- cell lists: cbdaffe verify.json equals every round-2 kernel-B view (21 + 190 orbits).")
    A("- L1/L2 open multisets equal OPEN_SET_R2.json (AD/BD, AC/BC refined) and the audit's open_lists; sign classes equal")
    A("  open_signs.json (D, C). L3 equals the audit's reconstruction AND_B_base_only_D (15 moving orbits + si 12, si 20).")
    A("- si 20 cells equal the SI20 closure's CELLS (9 cells, 18 types, 1140 type multisets).")
    A(f"- problems: {len(out['problems'])}")
    with open(os.path.join(HERE, "LEDGER.txt"), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
