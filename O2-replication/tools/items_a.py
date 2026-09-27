"""Item specifications 01-05 (see genlib.py for the step format)."""
import json, os, re
from genlib import R, L, WSO, read

# ------------------------------------------------------------------------------------------------ 01 LOCAL-E1
A2 = "phase1/A/a2-radius"
A3 = "phase1/A/a3-checker"
S33 = "phase2/S3/s33-checker"
A1B = "phase1/A/a1b-chartBprime"
A4B = "phase1/A/a4b-slot-exact"

BOOTS = ["bootstrap_eps0_1_d1_100.json", "bootstrap_eps0_1_d1_125.json", "bootstrap_eps6741_1000000_d1_200.json",
         "bootstrap_eps6741_1000000_d7_1000.json", "bootstrap_eps6_1000_d1_125.json", "bootstrap_eps337_100000_d1_100.json",
         "bootstrap_eps55_10000_d1_125_hinf101_100.json", "bootstrap_eps3_1000_d1_100_hinf101_100.json",
         "bootstrap_2s_eps6741_1000000_d1_125.json", "bootstrap_2s_eps6_1000_d1_100.json"]


def _s33_times():
    t = {}
    for fn in ("logs/exit_codes.txt", "logs/exit_codes_extra.txt"):
        for line in open(os.path.join(WSO, S33, fn)):
            m = re.match(r"(\S+) exit (\d+) expected (\S+) \S+ \((\d+)s\)", line)
            if m:
                t[m.group(1)] = int(m.group(4))
    return t


def _a3_time(name):
    txt = read(os.path.join(WSO, A3, "logs/final", name + ".log")) or ""
    m = re.findall(r"([\d.]+)s\s*$", txt.strip())
    return float(m[-1]) if m else None


def item01():
    steps = []
    # (A) a2's own independent checker
    steps.append(dict(comment="(A) a2 checker check_a2.py (Python: gmpy2, sympy, mpmath.iv; own K arithmetic, own replay) "
                              "- replays all 10 bootstrap certificates, face LP, genuine configurations, 46 negative controls"))
    steps.append(dict(name="a2_check_a2", exp=0, cwd=A2, argv=["$PY", "check_a2.py"], log=A2 + "/check_a2_final.log",
                      expect=["CHECKER: 430 checks, 0 failures, negative controls rejected 46/46", "EXIT 0",
                              R(r"bootstrap fixed_side_d100: ACCEPTED [^\[]*"),
                              R(r"two-sided bootstrap side_growth_2s_c2_d125: ACCEPTED [^\[]*"),
                              R(r"two-sided bootstrap side_growth_2s_006_d100: ACCEPTED [^\[]*")],
                      cpu=437, cpu_note="checker's own timer (437s, check_a2_final.log)"))
    steps.append(dict(name="a2_smoke_boot_d100", exp=0, cwd=A2, smoke="only",
                      argv=["$PY", "-c", "import check_a2 as C; r = C.check_bootstrap('bootstrap_eps0_1_d1_100.json'); "
                                         "print('SMOKE a2 bootstrap_eps0_1_d1_100 n_classes=%d max_beta=%.6f failures=%d' % "
                                         "(r['n_classes'], r['max_beta'], C.NCHK[1])); "
                                         "raise SystemExit(0 if r['n_classes'] == 32 and C.NCHK[1] == 0 else 1)"],
                      expect=[L("SMOKE a2 bootstrap_eps0_1_d1_100 n_classes=32 max_beta=0.000000 failures=0")],
                      note="smoke only: imports check_a2 and replays ONE certificate with its check_bootstrap()"))
    # (B) A3 Node.js checker
    steps.append(dict(comment="(B) A3 independent checker (Node.js, BigInt; own K arithmetic, own rows/Hessian bounds; "
                              "only a2's multipliers are taken) = a3-checker/run_all.sh + run_extra.sh (exact steps)"))
    a3 = [("e1check", ["e1check.mjs"], 0, [R(r"e1check: \d+ checks, \d+ failures")], 1, True),
          ("certcheck", ["certcheck.mjs"], 0, [R(r"certcheck: \d+ checks, \d+ failures"), "negctl 16/16 rejected"], 1, False),
          ("extracheck", ["extracheck.mjs"], 0, [R(r"\d+ checks, \d+ failures")], 1, False),
          ("secondorder", ["secondorder.mjs"], 0, ['{"raw":128,"first_order_distinct":32,"second_order_distinct":128}'], 1, False),
          ("hessbound", ["hessbound.mjs"], 0, [R(r"hessbound: \d+ checks, \d+ failures")], 1, False),
          ("facecheck", ["--max-old-space-size=8000", "facecheck.mjs"], 0, [R(r"facecheck: 2496 faces, own rho_face min \S+ \([^)]*\); \d+ checks, \d+ failures")], 8, False),
          ("genuinecheck", ["genuinecheck.mjs"], 0, [R(r"genuinecheck: \d+ checks, \d+ failures")], 1, False)]
    for name, args, exp, ex, mem, smoke in a3:
        est = {"e1check": 5, "extracheck": 10, "secondorder": 10, "hessbound": 30, "facecheck": 60, "genuinecheck": 5}
        c = _a3_time(name)
        steps.append(dict(name="a3_" + name, exp=exp, cwd=A3, argv=["$NODE"] + args, log=A3 + "/logs/final/%s.log" % name,
                          expect=ex, mem=mem, smoke=smoke, cpu=c if c is not None else est.get(name),
                          cpu_note="node wall time printed by the checker" if c is not None else "estimate (not printed)"))
    rp = [("rp_eps0_d100", BOOTS[0], []), ("rp_eps0_d125", BOOTS[1], []), ("rp_c2_d200", BOOTS[2], []),
          ("rp_c2_d7", BOOTS[3], []), ("rp_006_d125", BOOTS[4], []), ("rp_00337_d100", BOOTS[5], []),
          ("rp_0055_d125_h101", BOOTS[6], ["--hinf", "101/100"]), ("rp_003_d100_h101", BOOTS[7], ["--hinf", "101/100"]),
          ("rp2s_c2_d125", BOOTS[8], []), ("rp2s_006_d100", BOOTS[9], []),
          ("rp2s_c2_d125_widen", BOOTS[8], ["--widen", "1/100"]), ("rp2s_006_d100_widen", BOOTS[9], ["--widen", "1/100"]),
          ("rp2s_c2_AT_d100", BOOTS[8], ["--delta", "1/100", "--rcap", "1/100"]),
          ("rp2s_c2_AT_d100_widen", BOOTS[8], ["--delta", "1/100", "--rcap", "1/100", "--widen", "1/100"])]
    exits = {"rp2s_c2_AT_d100_widen": 1}
    for name, cert, extra in rp:
        steps.append(dict(name="a3_" + name, exp=exits.get(name, 0), cwd=A3,
                          argv=["$NODE", "bootreplay.mjs", "$WS/%s/%s" % (A2, cert)] + extra,
                          log=A3 + "/logs/final/%s.log" % name,
                          expect=[R(r"replay: \d+/\d+ classes succeed; worst class \d+ max beta \S+ \(\S+; producer \S+\); \d+ checks \d+ failures")],
                          smoke=(name == "rp_eps0_d100"), cpu=_a3_time(name), cpu_note="node wall time printed by the checker",
                          note="robustness probe (not a claim), recorded exit code" if name.startswith("rp2s_c2_AT") else ""))
    neg = [("NEG_rp_eps0_dropS4", BOOTS[0], ["--drop-row", "strut:8:3:16:1"]),
           ("NEG_rp_eps0_dropS13", BOOTS[0], ["--drop-row", "strut:3:3:12:1"]),
           ("NEG_rp_eps0_dropshelf", BOOTS[0], ["--drop-row", "shelfmid:6"]),
           ("NEG_rp_eps0_delta17", BOOTS[0], ["--delta", "17/1000", "--rcap", "17/1000"]),
           ("NEG_rp_eps0_hess_x3", BOOTS[0], ["--hinf", "3/1"]),
           ("NEG_rp2s_dropS4", BOOTS[8], ["--drop-row", "strut:8:3:16:1"]),
           ("NEG_rp2s_false_eps0137", BOOTS[8], ["--eps", "137/10000"])]
    for name, cert, extra in neg:
        steps.append(dict(name="a3_" + name, exp=1, cwd=A3, argv=["$NODE", "bootreplay.mjs", "$WS/%s/%s" % (A2, cert)] + extra,
                          log=A3 + "/logs/final/%s.log" % name, expect=[R(r"replay: 0/32 classes succeed")],
                          smoke=(name == "NEG_rp_eps0_dropS4"), cpu=_a3_time(name), cpu_note="node wall time printed by the checker"))
    for tag in ("rho0.005_L4", "rho0.008_L4", "rho0.01_L5"):
        steps.append(dict(name="a3_slot_" + tag, exp=0, cwd=A3, mem=8,
                          argv=["$NODE", "--max-old-space-size=8000", "slotcheck.mjs", tag, "100000000000", "100000000000", "11"],
                          log=A3 + "/logs/final/slot_%s.log" % tag, expect=[R(r"slotcheck %s: \d+ checks, \d+ failures" % re.escape(tag))],
                          cpu=_a3_time("slot_" + tag), cpu_note="node wall time printed by the checker",
                          note="SLOT-CONFINEMENT replay of a4b's certificate incl. the TAMPERSLOT negative control"))
    for tag in ("rho0.005_L4", "rho0.008_L4", "rho0.01_L5"):
        for kind in ("slotcombi", "slotsat"):
            steps.append(dict(name="a3_%s_%s" % (kind, tag), exp=0, cwd=A3, mem=8,
                              argv=["$NODE", "--max-old-space-size=8000", kind + ".mjs", tag],
                              log=A3 + "/logs/final/%s_%s.log" % (kind, tag),
                              expect=[R(r"%s %s: \d+ checks, \d+ failures" % (kind, re.escape(tag)))],
                              cpu=_a3_time("%s_%s" % (kind, tag)), cpu_note="node wall time printed by the checker"))
    steps.append(dict(name="a3_coresat_r17_1000", exp=0, cwd=A3, argv=["$NODE", "coresat.mjs", "rho0.005_L4"],
                      log=A3 + "/logs/final/coresat_r17_1000.log", expect=[R(r"17/1000: \d+ checks, \d+ failures")], cpu=1))
    steps.append(dict(name="a3_d4exact", exp=0, cwd=A3, argv=["$NODE", "d4exact.mjs"], log=A3 + "/logs/final/d4exact.log",
                      expect=['"max_N_upper":8,"identity_N":13,"ok_leq_8":true,"negctl_identity_rejected":true'], cpu=1))
    # (C) S3.3 Rust
    steps.append(dict(comment="(C) S3.3 foreign checker (Rust, num-bigint; own K, own dyadic intervals 2^-320) = "
                              "s33-checker/run_all.sh + run_extra.sh without the INFO probes"))
    T = _s33_times()
    B = "./rust/target/release/s33check"
    L33 = S33 + "/logs/%s.log"

    def s33(name, exp, args, ex, smoke=False, env=None):
        argv = (["env"] + env + [B] if env else [B]) + args
        steps.append(dict(name="s33_" + name, exp=exp, cwd=S33, argv=argv, log=L33 % name, expect=ex, smoke=smoke,
                          cpu=T.get(name), cpu_note="wall seconds per step in s33-checker/logs/exit_codes*.txt (single-threaded)"))

    s33("selftest", 0, ["selftest"], [R(r"selftest: \d+ checks, \d+ failures")], smoke=True)
    for rn, rd in (("1", "100"), ("1", "125"), ("1", "200"), ("7", "1000"), ("3", "250"), ("17", "1000")):
        args = ["hess", rn, rd, "$WS/%s/hess_bounds_%s_%s.json" % (A2, rn, rd)]
        ex = [R(r"own Hessian box bounds r = \S+: 63 rows, max K_p = \S+ \(\S+\)")]
        if os.path.exists(os.path.join(WSO, A2, "hess_signed_%s_%s.json" % (rn, rd))):
            args.append("$WS/%s/hess_signed_%s_%s.json" % (A2, rn, rd))
            ex.append(R(r"a2 signed enclosures containing mine: \d+/\d+"))
        s33("hess_%s_%s" % (rn, rd), 0, args, ex)
    s33("hessval_1_100", 0, ["hessval", "1", "100", "$WS/%s/hess_bounds_1_100.json" % A2], [R(r"hessval r=1/100 \(file as is\).*")])
    s33("NEG_hessval_tamper90", 1, ["hessval", "1", "100", "$WS/%s/hess_bounds_1_100.json" % A2, "--tamper", "pair:8:1:7:3", "7:t", "7:t", "9", "10"],
        [R(r"hessval r=1/100 TAMPERED.*")])
    s33("NEG_hessval_tamper999", 1, ["hessval", "1", "100", "$WS/%s/hess_bounds_1_100.json" % A2, "--tamper", "shelfmid:6", "6:t", "6:t", "999", "1000"],
        [R(r"hessval r=1/100 TAMPERED.*")])
    s33("configs", 0, ["configs", "$WS/%s/genuine_configs.json" % A2], [R(r"configs: \d+ checks, \d+ failures")])
    reps = [("R01_fixed_d100", BOOTS[0], []), ("R02_fixed_d125", BOOTS[1], []), ("R03_c2_d200", BOOTS[2], []),
            ("R04_c2_d7", BOOTS[3], []), ("R05_006_d125", BOOTS[4], []), ("R06_00337_d100", BOOTS[5], []),
            ("R07_0055_d125_h101", BOOTS[6], ["--hinf", "101/100"]), ("R08_003_d100_h101", BOOTS[7], ["--hinf", "101/100"]),
            ("R09_2s_c2_d125", BOOTS[8], []), ("R10_2s_006_d100", BOOTS[9], [])]
    rx = R(r"replay \S+: \d+/\d+ classes succeed; worst class \d+ max beta \S+ \(\S*\); \d+ checks \d+ failures")
    for name, cert, extra in reps:
        s33(name, 0, ["replay", "$WS/%s/%s" % (A2, cert)] + extra, [rx], smoke=(name == "R01_fixed_d100"))
    negs = [("NEG_R01_hess_x3", BOOTS[0], ["--hinf", "3/1"]), ("NEG_R01_drop_S4", BOOTS[0], ["--drop", "strut:8:3:16:1"]),
            ("NEG_R01_drop_S13", BOOTS[0], ["--drop", "strut:3:3:12:1"]), ("NEG_R01_drop_shelf", BOOTS[0], ["--drop", "shelfmid:6"]),
            ("NEG_R01_vertexshelf", BOOTS[0], ["--replace", "shelfmid:6=shelf:6:2"]),
            ("NEG_R01_rowlist", BOOTS[0], ["--tamper-rowlist"]), ("NEG_R01_neglam", BOOTS[0], ["--tamper-lam"]),
            ("NEG_R01_delta17", BOOTS[0], ["--delta", "17/1000", "--rcap", "17/1000"]),
            ("NEG_R01_eps0136", BOOTS[0], ["--eps", "136/10000"]),
            ("NEG_R04_delta100", BOOTS[3], ["--delta", "1/100", "--rcap", "1/100"]),
            ("NEG_R09_drop_S4", BOOTS[8], ["--drop", "strut:8:3:16:1"]), ("NEG_R09_eps0137", BOOTS[8], ["--eps", "137/10000"]),
            ("NEG_R09_eps_G2", BOOTS[8], ["--eps", "13708/1000000"]), ("NEG_R10_drop_shelf", BOOTS[9], ["--drop", "shelfmid:6"])]
    for name, cert, extra in negs:
        s33(name, 1, ["replay", "$WS/%s/%s" % (A2, cert)] + extra, [rx], smoke=(name == "NEG_R01_drop_S4"))
    s33("NEG_selftest_rows_tamper", 1, ["selftest"], [R(r"selftest: \d+ checks, \d+ failures")],
        env=["S33_ROWS_EXACT=neg_inputs/rows_exact_TAMPER_grad.json"])
    s33("NEG_selftest_e1_tamper", 1, ["selftest"], [R(r"selftest: \d+ checks, \d+ failures")],
        env=["S33_E1_PATH=neg_inputs/e1_exact_TAMPER_x7.json"])
    s33("NEG_R01_e1_tamper", 1, ["replay", "$WS/%s/%s" % (A2, BOOTS[0]), "--tag", "NEGE1TAMPER_bootstrap_eps0_1_d1_100"],
        [R(r"replay \S+: \d+/\d+ classes succeed.*?failures")], env=["S33_E1_PATH=neg_inputs/e1_exact_TAMPER_x7.json"])
    s33("NEG_R01_missing_class13", 1, ["replay", "neg_inputs/bootstrap_eps0_1_d1_100_MISSING_CLASS13.json", "--tag",
                                       "NEGMISSCL13_bootstrap_eps0_1_d1_100"], [rx])
    s33("NEG_R01_delta_1_50", 1, ["replay", "$WS/%s/%s" % (A2, BOOTS[0]), "--delta", "1/50", "--rcap", "1/50"], [rx])

    src = [A2 + "/check_a2.py"]
    src += [A3 + "/" + f for f in ("klib.mjs", "geom.mjs", "hessbound.mjs", "e1check.mjs", "certcheck.mjs", "extracheck.mjs",
                                    "secondorder.mjs", "facecheck.mjs", "genuinecheck.mjs", "bootreplay.mjs", "slotcheck.mjs",
                                    "slotcombi.mjs", "slotsat.mjs", "coresat.mjs", "d4exact.mjs", "run_all.sh", "run_extra.sh")]
    src += [S33 + "/rust/" + f for f in ("Cargo.toml", "Cargo.lock", "src/cert.rs", "src/chart.rs", "src/classes.rs", "src/dy.rs",
                                          "src/e1.rs", "src/kf.rs", "src/main.rs")]
    src += [S33 + "/run_all.sh", S33 + "/run_extra.sh"]
    data = ["phase1/shared/e1_exact.json", "phase1/shared/e1_exact.json.sha256"]
    data += [A1B + "/" + f for f in ("certs_Bprime.json", "moduli_Bprime.json", "rows_exact_Bprime.json", "cones_extra_Bprime.json")]
    data += [A2 + "/" + f for f in BOOTS]
    data += [A2 + "/" + f for f in ("radius_face_1_125.json", "genuine_configs.json", "hess_bounds_1_100.json",
                                    "hess_bounds_1_125.json", "hess_bounds_1_200.json", "hess_bounds_7_1000.json",
                                    "hess_bounds_3_250.json", "hess_bounds_17_1000.json", "hess_signed_1_100.json",
                                    "hess_signed_1_125.json")]
    data += [A4B + "/" + f for f in ("cert_bb_rho0.005_L4.npz", "cert_bb_rho0.008_L4.npz", "cert_bb_rho0.01_L5.npz",
                                     "cert_slot_rho0.005_L4.npz", "cert_slot_rho0.008_L4.npz", "cert_slot_rho0.01_L5.npz",
                                     "cert_slot_rho0.005_L4_TAMPERSLOT.npz")]
    data += [S33 + "/neg_inputs/" + f for f in sorted(os.listdir(os.path.join(WSO, S33, "neg_inputs")))]
    data += ["DIR:" + S33 + "/cargo_home"]
    build = r'''
# (C) Rust checker S3.3: exactly as in s33-checker/run_all.sh: cargo build --release --offline with CARGO_HOME=cargo_home
#     (vendored crates num-bigint 0.4, num-integer, num-traits, serde_json, sha2; versions pinned by Cargo.lock).
cd "$WS/phase2/S3/s33-checker"
mkdir -p out logs
[ -n "$CARGO" ] || { echo "cargo missing (see RUST_TOOLCHAIN.md)"; exit 1; }
if ! (cd rust && CARGO_HOME="$PWD/../cargo_home" "$CARGO" build --release --offline); then
  echo "offline build failed (different cargo version?); retrying ONLINE with the same Cargo.lock (--locked)"
  (cd rust && CARGO_HOME="$REPL_WORK/cargo_home_online" "$CARGO" build --release --locked) || exit 1
fi
"$PY_SYS" -c "import hashlib,sys;print('s33check sha256', hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" rust/target/release/s33check
# (B) A3: extract a4b's npz certificates exactly as a3-checker/run_all.sh (qB) does
cd "$WS/phase1/A/a3-checker"
mkdir -p out logs/final
A4B="$WS/phase1/A/a4b-slot-exact"
unz() { if command -v unzip >/dev/null 2>&1; then unzip -o -q "$1" -d "$2"; else "$PY_SYS" -m zipfile -e "$1" "$2"; fi; }
for r in rho0.005_L4 rho0.008_L4 rho0.01_L5; do
  mkdir -p a4b_npz/$r; unz "$A4B/cert_bb_$r.npz" a4b_npz/$r/bb; unz "$A4B/cert_slot_$r.npz" a4b_npz/$r/slot
done
mkdir -p a4b_npz/TAMPERSLOT; unz "$A4B/cert_slot_rho0.005_L4_TAMPERSLOT.npz" a4b_npz/TAMPERSLOT/slot
[ -n "$NODE" ] || { echo "node missing"; exit 1; }
"$NODE" -e 'if (typeof 10n !== "bigint") process.exit(1); console.log("node", process.version, "BigInt ok")'
# (A) a2: pure Python, nothing to build
"$PY" -c "import gmpy2, sympy, mpmath; print('a2 imports ok: gmpy2', gmpy2.version(), 'sympy', sympy.__version__, 'mpmath', mpmath.__version__)"
'''
    return dict(id="01-local-e1", title="LOCAL-E1 (radius 1/100, side growth): three independent checkers (a2 Python, A3 Node.js, S3.3 Rust)",
                src=src, data=data, build=build, steps=steps,
                readme="phase1/A/LOCAL_E1_ASSEMBLED.md, phase1/A/a2-radius/STATE.md, phase1/A/a3-checker/STATE.md, "
                       "phase2/S3/s33-checker/RESULT.md",
                cpu_extra_note="A3 times are the node wall clocks printed by the checkers (single-threaded); S3.3 times "
                               "are the per-step wall seconds of run_all.sh (single-threaded Rust).")


# ------------------------------------------------------------------------------------------------ 02 SEMI-E1
S13 = "phase2/S1/s13-semi"


def _check_line(logrel):
    """expected line of a checker A/B/C/s4x run: the CHECK summary up to the cpu field, else the rejection line."""
    txt = read(os.path.join(WSO, logrel)) or ""
    m = re.search(r'CHECK-[ABC3] \{.*?(?=, ?"cpu_s")', txt)
    if m:
        return [m.group(0)]
    for pat in (r"CHECK-[ABC] REJECT:[^\n]*", r"AssertionError:[^\n]*", r"[A-Za-z]*Error:[^\n]*"):
        m = re.findall(pat, txt)
        if m:
            return [m[-1].rstrip()]
    raise SystemExit("no expected line found in " + logrel)


def _cpu_from_check(logrel):
    txt = read(os.path.join(WSO, logrel)) or ""
    m = re.search(r'"cpu_s": ?([\d.]+)', txt)
    return float(m.group(1)) if m else None


def item02():
    steps = []
    CD = S13 + "/code"
    runs = [("main0", "leaves", ["../data/main0", "0"], "final_check%s_leaves_main0.log", ""),
            ("central_main0", "central", ["../cert/central_main0", "0", "1/100"], "final_check%s_central_main0.log", "")]
    levels = [("g030", "27/100000", "3/100"), ("g0275", "27/100000", "11/400"), ("g0250", "121/500000", "1/40"),
              ("g0225", "43/200000", "9/400"), ("g0200", "189/1000000", "1/50"), ("g0175", "33/200000", "7/400"),
              ("g0150", "141/1000000", "3/200"), ("g0125", "59/500000", "1/80"), ("g0100", "12/125000", "1/100"),
              ("g0275h", "3/10000", "11/400")]
    for L_, G, DK in levels:
        runs.append((L_, "level", ["../data/" + L_, G, DK], "check%s_level_" + L_ + ".log", ""))
    runs += [("main05", "leaves", ["../data/main05", "0", "--profile", "D05"], "check%s_leaves_main05.log", "D05"),
             ("central05", "central", ["../cert/central05_main05", "0", "1/100", "--profile", "D05"], "check%s_central05.log", "D05"),
             ("g05_030", "level", ["../data/g05_030", "27/100000", "3/100", "--profile", "D05"], "check%s_level_g05_030.log", "D05"),
             ("g05_030h", "level", ["../data/g05_030h", "3/10000", "3/100", "--profile", "D05"], "check%s_level_g05_030h.log", "D05")]
    steps.append(dict(comment="node certificates of SEMI-E1 (Theorems C, D, x): checkers A (python-flint arb), "
                              "B (pure Python integers), C (Node.js BigInt) - run_queue2/4b/_hi/_d05g/_d05h.sh"))
    for tag, mode, args, logpat, prof in runs:
        for ck in ("A", "B", "C"):
            logrel = S13 + "/logs/" + (logpat % ck)
            argv = (["$NODE", "checkC.mjs"] if ck == "C" else ["$PY", "check%s.py" % ck]) + [mode] + args
            c = None
            from genlib import parse_cpu
            c = parse_cpu(read(os.path.join(WSO, logrel)))
            steps.append(dict(name="check%s_%s" % (ck, tag), exp=0, cwd=CD, argv=argv, log=logrel,
                              expect=_check_line(logrel), cpu=c if c is not None else _cpu_from_check(logrel),
                              cpu_note="/usr/bin/time in the original log" if c is not None else "checker's cpu_s",
                              smoke=(tag == "central_main0"), mem=2 if tag in ("main05", "g05_030", "g05_030h") else 1))
    steps.append(dict(name="checkC_inventory", exp=0, cwd=CD, argv=["$NODE", "checkC.mjs", "inventory"],
                      log=S13 + "/logs/final_checkC_inventory.log", expect=_check_line(S13 + "/logs/final_checkC_inventory.log"),
                      cpu=0.1, smoke=True))
    # negative controls (run_negchecks_final.sh, run_neg_hi.sh, run_queue4b.sh)
    steps.append(dict(comment="negative controls: 34 controls x checkers A, B, C (run_negchecks_final.sh, run_neg_hi.sh, "
                              "run_queue4b.sh); tampered certificates in data/neg/"))
    ncs = [("main0_as_DL1e-3", 1, "leaves", ["../data/main0", "1/1000"])]
    for T in ("TA", "TB", "TC", "TD", "TE", "TF", "TG", "TI", "TJ"):
        ncs.append((T, 1, "leaves", ["../data/neg/" + T, "1/1000" if T == "TD" else "0"]))
    for k in range(9):
        dlp = json.load(open(os.path.join(WSO, S13, "data/neg/probeX_%d/shard_0000.json" % k)))["leaves"][0]["DL"]
        dlf = json.load(open(os.path.join(WSO, S13, "data/neg/forgeX_%d/shard_0000.json" % k)))["leaves"][0]["DL"]
        ncs.append(("probeX_%d" % k, 0, "nodes", ["../data/neg/probeX_%d" % k, dlp]))
        ncs.append(("forgeX_%d" % k, 1, "nodes", ["../data/neg/forgeX_%d" % k, dlf]))
    ncs += [("forgeE1", 1, "nodes", ["../data/neg/forgeE1", "0"]),
            ("D02_box30_as_D03", 1, "nodes", ["../data/neg/D02_box30", "0"]),
            ("main05_as_D03", 1, "leaves", ["../data/main05", "0"]),
            ("g0275h_TD", 1, "level", ["../data/neg/g0275h_TD", "1/1000", "11/400"]),
            ("g0275h_TZ", 1, "level", ["../data/neg/g0275h_TZ", "3/10000", "11/400"]),
            ("g0275h_as_DL1e-3", 1, "level", ["../data/g0275h", "1/1000", "11/400"])]
    from genlib import parse_cpu
    for name, exp, mode, args in ncs:
        for ck in ("A", "B", "C"):
            logrel = S13 + "/logs/negF_check%s_%s.log" % (ck, name)
            argv = (["$NODE", "checkC.mjs"] if ck == "C" else ["$PY", "check%s.py" % ck]) + [mode] + args
            c = parse_cpu(read(os.path.join(WSO, logrel)))
            note = "/usr/bin/time"
            if c is None:
                c, note = _cpu_from_check(logrel), "checker's cpu_s"
            if c is None:
                c = {"A": 60, "B": 45, "C": 10}[ck] if mode != "nodes" and "DL1e-3" not in name else 2
                note = "estimate (like the corresponding main run)"
            steps.append(dict(name="NEG_check%s_%s" % (ck, name), exp=exp, cwd=CD, argv=argv, log=logrel,
                              expect=_check_line(logrel), cpu=c, cpu_note=note,
                              smoke=(name == "main0_as_DL1e-3" and ck == "C"),
                              mem=2 if name == "main05_as_D03" else 1))
    # s4x: STRUT-4 certificate D034 (check1, check2 = s12a checkers + domain lines; check3 = new JavaScript checker)
    SX = S13 + "/s4x/code"
    steps.append(dict(comment="s4x: STRUT-4 certificates D034 (Theorem s4x) and s12a's D03: check1 (python-flint arb), "
                              "check2 (s12a, Fractions + arb), check3 (JavaScript BigInt) - run_s4x.sh, run_s4x_neg.sh, run_check3.sh"))

    def s4json(logrel):
        txt = read(os.path.join(WSO, logrel)) or ""
        m = re.search(r'\{"cert".*?(?=, "cpu_s")', txt)
        return [m.group(0)] if m else []

    for ck in ("check1", "check2"):
        steps.append(dict(name="s4x_%s_D034" % ck, exp=0, cwd=SX, argv=["$PY", ck + ".py", "../cert/cert_D034.npz", "D034"],
                          log=S13 + "/s4x/logs/%s_D034.json" % ck, time=S13 + "/s4x/logs/%s_D034.time" % ck,
                          expect=s4json(S13 + "/s4x/logs/%s_D034.json" % ck), mem=3))
    for tag, cert in (("D034", "../cert/cert_D034.npz"), ("D03", "$WS/phase2/S1/s12a-strut4/cert/cert_D03.npz")):
        logrel = S13 + "/s4x/logs/check3_%s.log" % tag
        steps.append(dict(name="s4x_check3_%s" % tag, exp=0, cwd=SX, argv=["$NODE", "check3.mjs", cert, tag], log=logrel,
                          expect=[re.search(r'CHECK-3 \{.*?(?=,"cpu_s")', read(os.path.join(WSO, logrel))).group(0)], mem=3,
                          smoke=(tag == "D03")))
    for name, cert, dom in (("XTE_as_D034u20", "tamper_XTE.npz", "D034u20"), ("XTA", "tamper_XTA.npz", "D034"),
                            ("XTB", "tamper_XTB.npz", "D034"), ("XTC", "tamper_XTC.npz", "D034"),
                            ("D034_as_D035", "cert_D034.npz", "D035")):
        for ck in ("check1", "check2"):
            logrel = S13 + "/s4x/logs/neg_%s_%s.json" % (ck, name)
            steps.append(dict(name="NEG_s4x_%s_%s" % (ck, name), exp=1, cwd=SX, argv=["$PY", ck + ".py", "../cert/" + cert, dom],
                              log=logrel, time=S13 + "/s4x/logs/neg_%s_%s.time" % (ck, name),
                              expect=s4json(logrel) or [R(r'"exit": 1')], mem=3))
        logrel = S13 + "/s4x/logs/check3_neg_%s.log" % name.split("_as_")[0] if name != "D034_as_D035" else S13 + "/s4x/logs/check3_neg_D034_as_D035.log"
        m = re.search(r'CHECK-3 \{.*?(?=,"cpu_s")', read(os.path.join(WSO, logrel)) or "")
        steps.append(dict(name="NEG_s4x_check3_%s" % name, exp=1, cwd=SX, argv=["$NODE", "check3.mjs", "../cert/" + cert, dom],
                          log=logrel, expect=[m.group(0)] if m else [R(r"(REJECT|mismatch|Error)[^\n]*")], mem=3))
    src = [CD + "/" + f for f in ("checkA.py", "checkB.py", "checkC.mjs", "kfield.py", "chart.py", "run_queue2.sh",
                                  "run_queue4b.sh", "run_queue_hi.sh", "run_queue_d05g.sh", "run_queue_d05h.sh",
                                  "run_negchecks_final.sh", "run_neg_hi.sh")]
    src += [SX + "/" + f for f in ("check1.py", "check2.py", "check3.mjs", "check1.py.orig", "check2.py.orig",
                                   "run_s4x.sh", "run_s4x_neg.sh", "run_check3.sh")]
    data = [CD + "/e1_exact.json", CD + "/inventory.json", S13 + "/data/systems.json", "phase1/shared/e1_exact.json",
            "DIR:" + S13 + "/cert", "DIR:" + S13 + "/data/main0", "DIR:" + S13 + "/data/main05", "DIR:" + S13 + "/data/neg"]
    data += ["DIR:%s/data/%s" % (S13, L_) for L_, _, _ in levels] + ["DIR:%s/data/g05_030" % S13, "DIR:%s/data/g05_030h" % S13]
    data += [SX + "/e1_exact.json", "DIR:" + S13 + "/s4x/cert", "phase2/S1/s12a-strut4/cert/cert_D03.npz"]
    build = r'''
cd "$WS/phase2/S1/s13-semi"
mkdir -p logs s4x/logs
"$PY" -c "import flint, numpy, mpmath; print('python-flint', flint.__version__, 'numpy', numpy.__version__, 'mpmath', mpmath.__version__)"
[ -n "$NODE" ] || { echo "node missing"; exit 1; }
"$NODE" -e 'if (typeof 10n !== "bigint") process.exit(1); console.log("node", process.version, "BigInt ok")'
'''
    return dict(id="02-semi-e1", title="SEMI-E1 at 3/100 and 17/500 (S1.3): node certificates with checkers A/B/C, STRUT-4 D034/D03 with check1/2/3",
                src=src, data=data, build=build, steps=steps, readme="phase2/S1/s13-semi/RESULT.md, logs/, s4x/logs/",
                cpu_extra_note="Steps without /usr/bin/time use the checker's own cpu_s field. The type-side inputs "
                               "(s12a STRUT-4 D03 checks, s12b T1-T3, s12c SLIDE-4) are not part of this item.")


# ------------------------------------------------------------------------------------------------ 03 pocket window
S15 = "phase2/S1/s15-window"


def item03():
    steps = []
    EX = S15 + "/exact"
    SHA = "5c8ad7ebba15e9cf17d92d9ef69ba80fb5cdc9113e483955c1d11b6a26c200dc"
    steps.append(dict(comment="window lemma theta in [0.45, 0.65]: independent checker check_window.py (numpy outward "
                              "rounding + mpmath.iv) in relative mode and in v2's absolute-coordinate mode (depth 32)"))
    steps.append(dict(name="check_window_rel", exp=0, cwd=EX, smoke=True,
                      argv=["$PY", "check_window.py", "../runs/treeWIN.json", "--theta", "0.45", "0.65", "--sha256", SHA,
                            "--summary", "../runs/check_treeWIN_summary.json"],
                      log=S15 + "/logs/check_treeWIN.log",
                      expect=["WINDOW TREE VERIFIED", R(r"leaves verified directly \d+, after checker-side subdivision \d+, FAILED \d+"),
                              R(r"replay: \d+ splits, \d+ leaves, \d+ nodes \(json \d+\); leaves = splits \+ 1: True")]))
    steps.append(dict(name="check_window_v2abs_md32", exp=0, cwd=EX,
                      argv=["$PY", "check_window.py", "../runs/treeWIN.json", "--theta", "0.45", "0.65", "--sha256", SHA,
                            "--v2abs", "--maxdepth", "32", "--summary", "../runs/check_treeWIN_v2abs_md32_summary.json"],
                      log=S15 + "/logs/check_treeWIN_v2abs_md32.log",
                      expect=["WINDOW TREE VERIFIED", R(r"leaves verified directly \d+, after checker-side subdivision \d+, FAILED \d+")]))
    steps.append(dict(comment="b3's validity lemma (pinned copy b3copy/, arb + mpmath.iv) on the window"))
    steps.append(dict(name="validity_lemma_window", exp=0, cwd=S15 + "/b3copy",
                      argv=["env", "TH_LO=0.45", "TH_HI=0.65", "NONTIGHT=1", "EXT=1", "$PY", "validity_lemma.py"],
                      log=S15 + "/logs/validity_lemma_window.log", expect=["VALIDITY CHECKS PASS"], cpu=3.2,
                      cpu_note="zsh time in the transcript (3.13 s user)"))
    steps.append(dict(name="validity_lemma_window_yqgen", exp=0, cwd=S15 + "/b3copy",
                      argv=["env", "YQGEN=1", "TH_LO=0.45", "TH_HI=0.65", "NONTIGHT=1", "EXT=1", "$PY", "validity_lemma.py"],
                      log=S15 + "/logs/validity_lemma_window_yqgen.log", expect=["VALIDITY CHECKS PASS"], cpu=3.2,
                      cpu_note="like the first variant"))
    steps.append(dict(comment="negative controls: stored tampered trees (runs/nc_tamper, made by tamper_tests.py) "
                              "rejected in relative mode (--control) and in v2abs mode; perturbed relaxation rejected"))
    tl = read(os.path.join(WSO, S15, "logs/tamper_tests.log"))
    for T in ("T1_flip_a_code", "T2_drop_W_cell", "T3_halve_S", "T4_O1_to_C", "T5_domain_header", "T6_truncated",
              "T7_no_W_cells", "T8_K_to_O1", "T9_flip_d_code", "T10_split_dim", "P1_refine_K1_to_K2"):
        exp = 0 if T.startswith("P1") else 1
        m = re.search(r"^%s\s+expect \S+ exit (\d) +OK\s+\[.*'(WINDOW TREE VERIF[^']*)'\]" % re.escape(T), tl, re.M)
        assert m and int(m.group(1)) == exp, T
        steps.append(dict(name="NEG_rel_" + T if exp else "POS_rel_" + T, exp=exp, cwd=EX,
                          argv=["$PY", "check_window.py", "../runs/nc_tamper/%s.json" % T, "--theta", "0.45", "0.65", "--control"],
                          log=S15 + "/logs/tamper_tests.log", expect=[m.group(2).rstrip()],
                          smoke=(T == "T1_flip_a_code"), cpu=9.5, cpu_note="tamper_tests.log total 110 s / 11 runs"))
    for T in ("T1_flip_a_code", "T2_drop_W_cell", "T3_halve_S", "T7_no_W_cells", "T9_flip_d_code", "P1_refine_K1_to_K2"):
        exp = 0 if T.startswith("P1") else 1
        logrel = S15 + "/logs/tamper_v2abs_%s.log" % T
        steps.append(dict(name=("NEG_v2abs_" if exp else "POS_v2abs_") + T, exp=exp, cwd=EX,
                          argv=["$PY", "check_window.py", "../runs/nc_tamper/%s.json" % T, "--theta", "0.45", "0.65",
                                "--control", "--v2abs", "--maxdepth", "32"],
                          log=logrel, expect=[R(r"WINDOW TREE VERIF[^\n]*")], cpu=153, cpu_note="916 s / 6 runs (STATE.md)"))
    steps.append(dict(name="NEG_v2abs_perturb", exp=1, cwd=EX,
                      argv=["$PY", "check_window.py", "../runs/treeWIN.json", "--theta", "0.45", "0.65", "--sha256", SHA,
                            "--v2abs", "--perturb", "-0.08", "--maxdepth", "12", "--summary", "../runs/nc_perturb/check_v2abs_perturb_summary.json"],
                      log=S15 + "/logs/nc_perturb_v2abs_-0.08.log", expect=[R(r"WINDOW TREE VERIFICATION FAILED: perturb; \d+ leaves failed")]))
    steps.append(dict(name="NEG_rel_perturb_harness", exp=0, cwd=EX,
                      argv=["$PY", "nc_perturb.py", "-0.08", "../runs/nc_perturb", "../runs/treeWIN.json", "0.64", "0.55"],
                      log=S15 + "/logs/nc_perturb_-0.08.log", expect=["NEGATIVE CONTROLS (perturbation) AS REQUIRED"],
                      note="documented perturbation control (FLOAT search for a feasible pose, checker --perturb must reject, "
                           "generator must fail); harness exit 0 = all as required"))
    src = [EX + "/" + f for f in ("check_window.py", "check_tree_v2_pinned.py", "nc_perturb.py", "tamper_tests.py",
                                  "sample_leaves.py", "gen_window.py", "retry_leaf_v2abs.py")]
    src += [S15 + "/b3copy/validity_lemma.py", S15 + "/b3copy/e1exact.py", S15 + "/float/model_float.py",
            S15 + "/float/search_window.py"]
    data = [S15 + "/runs/treeWIN.json", "DIR:" + S15 + "/runs/nc_tamper"]
    build = r'''
cd "$WS/phase2/S1/s15-window"
mkdir -p logs runs/nc_perturb
"$PY" -c "import numpy, mpmath, flint; print('numpy', numpy.__version__, 'mpmath', mpmath.__version__, 'python-flint', flint.__version__)"
'''
    return dict(id="03-pocket-window", title="Pocket theorem window theta in (0.45, 0.65) rad (S1.5): check_window.py (2 modes) + validity lemma",
                src=src, data=data, build=build, steps=steps, readme="phase2/S1/s15-window/RESULT.md, STATE.md, logs/")


# ------------------------------------------------------------------------------------------------ 04 E1 open type
S16 = "phase2/S1/s16-e1open"


def item04():
    steps = []
    steps.append(dict(comment="E1 open-type word theorem: second checker check_e1v3 (C++17, own outward-rounded double "
                              "intervals) on the six domains (run_phase12.sh / run_phase13.sh, final binary)"))
    doms = [("wide", "cert/wide.jsonl", "runs/final13_v3_wide.log"),
            ("far_chain", "cert/far_chain.jsonl", "runs/final12_v3_far_chain.log"),
            ("far_pocket", "cert/far_pocket_final.jsonl", "runs/final12_v3_far_pocket.log"),
            ("far_low", "cert/far_low.jsonl", "runs/final12_v3_far_low.log"),
            ("near", "cert/near_final.jsonl", "runs/final12_v3_near.log"),
            ("near_up", "cert/near_up.jsonl", "runs/final12_v3_near_up.log")]
    for d, f, lg in doms:
        steps.append(dict(name="check_e1v3_" + d, exp=0, cwd=S16, argv=["./checker/check_e1v3", d, f], log=S16 + "/" + lg,
                          expect=["ALL VERIFIED: " + d,
                                  R(r"total: nodes \d+ leaves \d+ node-certificates \d+; target \S+ \(U_HI \+ MU_C rounded up\); window \S+ deg")],
                          smoke=d in ("far_chain", "near_up")))
    steps.append(dict(comment="negative controls: code/negctl3.py builds 27 tampered certificate files (runs/negctl3/) and "
                              "runs the checker on each (28 controls incl. positive ones); exit 0 = all as expected"))
    steps.append(dict(name="negctl3", exp=0, cwd=S16, argv=["$PY", "code/negctl3.py"], log=S16 + "/runs/negctl3_final13.log",
                      expect=["NEGCTL_ALL_AS_EXPECTED", "U1 near_up one cell removed (coverage hole) exit 1 OK(rejected)",
                              R(r"W1 wide tampered M basis\s+exit 1 OK\(rejected\)")],
                      cpu=450, cpu_note="estimate (negctl3 runs: ~0.37 CPU-h over three runs, STATE.md)", mem=2))
    steps.append(dict(name="NEG_smoke_near_up_hole", exp=1, cwd=S16, smoke="only",
                      argv=["bash", "-c", "mkdir -p runs/smoke && tail -n +2 cert/near_up.jsonl > runs/smoke/u1_hole.jsonl && "
                                          "exec ./checker/check_e1v3 near_up runs/smoke/u1_hole.jsonl"],
                      expect=[L("NOT VERIFIED")],
                      note="smoke only: control U1 of negctl3.py (first near_up cell removed -> coverage hole) run directly"))
    src = [S16 + "/checker/" + f for f in ("check_e1v3.cpp", "core_interval.inc", "core_json.inc", "core_linalg.inc",
                                          "e1core.inc", "near_block.inc", "wide_block.inc")]
    src += [S16 + "/code/negctl3.py", S16 + "/run_phase12.sh", S16 + "/run_phase13.sh"]
    data = [S16 + "/cert/" + f for f in ("wide.jsonl", "far_chain.jsonl", "far_pocket_final.jsonl", "far_low.jsonl",
                                        "near_final.jsonl", "near_up.jsonl", "near.jsonl")]
    build = r'''
# second checker v3: compiled on the Mac as  clang++ -O2 -std=c++17 -ffp-contract=off -o check_e1v3 check_e1v3.cpp
# (a rebuild with these flags reproduces the original binary byte for byte)
cd "$WS/phase2/S1/s16-e1open/checker"
"$CXX" -O2 -std=c++17 -ffp-contract=off -o check_e1v3 check_e1v3.cpp
"$CXX" --version | head -1
mkdir -p ../runs/negctl3
'''
    return dict(id="04-e1-open-type", title="E1 open-type word theorem (S1.6): checker v3 (C++17) on six domains + 28 negative controls",
                src=src, data=data, build=build, steps=steps, readme="phase2/S1/s16-e1open/RESULT.md, STATE.md, runs/")


# ------------------------------------------------------------------------------------------------ 05 Burns
S41 = "phase2/S4/s4-burns-scout"
S42 = "phase2/S4/s42-burns"


def item05():
    steps = []
    steps.append(dict(comment="S4.1: h(b) > 4.6755301 > U for all b in [0, pi/2] (Burns pocket bound), two exact paths "
                              "(sympy real roots; python-flint arb) with a built-in negative control"))
    steps.append(dict(name="s41_hmin_exact", exp=0, cwd=S41, argv=["$PY", "code/hmin_exact.py"], log=S41 + "/runs/hmin_exact.log",
                      expect=[R(r"U-bound 4\.6755301: path1 roots\(N in \[0,1\]\)=0 roots\(D\)=0 sign\(1/2\)=1 -> True \| path2 roots=0/0, arb eval on 2000 boxes positive=True"),
                              R(r"U-bound 4\.6756569: path1 roots\(N in \[0,1\]\)=2 roots\(D\)=0 sign\(1/2\)=1 -> False \| path2 roots=2/0, arb eval on 2000 boxes positive=False"),
                              "EXIT 0"], cpu=1.5, cpu_note="rerun in S4.2 (runs/hmin_exact_rerun.log: user 1.41 s)", smoke=True))
    steps.append(dict(comment="S4.2: open-type Burns word, window 0.1 deg: second checker check.cpp and its macro build "
                              "check_w10 (check_w.cpp, W=1/10) on the four certificate files (run_check.sh)"))
    certs = ["cert/pocket.jsonl", "cert/chain.jsonl", "cert/pocketfar.jsonl", "cert/chainfar.jsonl"]
    tot = R(r"total: nodes \d+ leaves \d+ node-certificates \d+; target \S+ \(U_HI \+ MU_C rounded up\); window \S+ deg")
    steps.append(dict(name="s42_check", exp=0, cwd=S42, argv=["./checker/check"] + certs, log=S42 + "/runs/check_full.log",
                      time=S42 + "/runs/check_full.err",
                      expect=["ALL VERIFIED: theorem for b in [10, 80] deg", tot,
                              R(r"pocket   : b in \[45, 50\.5\] deg, nodes \d+ leaves \d+ node-certificates \d+ failed 0")]))
    steps.append(dict(name="s42_check_w10", exp=0, cwd=S42, argv=["./checker/check_w10"] + certs, log=S42 + "/runs/check_w10_repro.log",
                      expect=["ALL VERIFIED: theorem for b in [10, 80] deg", tot]))
    steps.append(dict(comment="S4.2 negative controls on the stored tampered files runs/nc/*.jsonl (made by code/nc_all.py and "
                              "code/nc_extra.py); expected exit codes as recorded in runs/nc_results.json / nc_extra.json"))
    rec = {r["name"]: r for r in json.load(open(os.path.join(WSO, S42, "runs/nc_results.json")))}
    rec.update({r["name"]: r for r in json.load(open(os.path.join(WSO, S42, "runs/nc_extra.json")))})

    def last(name):
        r = rec[name]
        s = (r.get("stdout") or "").strip().splitlines()
        return s[-1].strip() if s else ""

    def find(prefix):
        k = [n for n in rec if n.startswith(prefix)]
        assert len(k) == 1, (prefix, k)
        return k[0]

    for t in range(20):
        n = find("NC3.%02d " % t)
        steps.append(dict(name="NEG_NC3_%02d" % t, exp=rec[n]["exit"], cwd=S42,
                          argv=["./checker/check", "--partial", "pocket", "runs/nc/tamper_row_%02d.jsonl" % t],
                          expect=[L(last(n))], cpu=2, cpu_note="small (single root)", note=n,
                          smoke=(t == 0)))
    ctl = [("NEG_NC4a_header_w", "NC4a ", ["--partial", "pocket", "runs/nc/tamper_w.jsonl"]),
           ("NEG_NC4b_header_target", "NC4b ", ["--partial", "pocket", "runs/nc/tamper_target.jsonl"]),
           ("POS_PC_slab21_root", "PC slab-21", ["--partial", "pocket", "runs/nc/slab21_one.jsonl"]),
           ("NEG_NC4c_target_LB", "NC4c ", ["--target", "4.677748294965133", "--partial", "pocket", "runs/nc/slab21_one.jsonl"]),
           ("NEG_NC5a_missing_root", "NC5a ", ["--fail-fast", "runs/nc/pocket_missing_root.jsonl", "cert/chain.jsonl"]),
           ("NEG_NC5c_hard_root_easy_tree", "NC5c ", ["--partial", "pocket", "runs/nc/nc5c.jsonl"]),
           ("INFO_NC5d_easy_root_hard_tree", "NC5d ", ["--partial", "pocket", "runs/nc/nc5d.jsonl"]),
           ("NEG_NC6_w20_tree_as_w10", "NC6 ", ["--partial", "pocket", "runs/nc/nc6.jsonl"]),
           ("NEG_NC7a_far_root_removed", "NC7a ", ["--fail-fast"] + certs[:2] + ["runs/nc/nc7a.jsonl", "cert/chainfar.jsonl"]),
           ("NEG_NC7b_far_root_duplicated", "NC7b ", ["--fail-fast"] + certs[:2] + ["runs/nc/nc7b.jsonl", "cert/chainfar.jsonl"])]
    for name, pref, args in ctl:
        n = find(pref)
        exp = rec[n]["exit"]
        steps.append(dict(name=name, exp=exp, cwd=S42, argv=["./checker/check"] + args, expect=[L(last(n))] if last(n) else [],
                          cpu=130 if name in ("NEG_NC5a_missing_root",) or name.startswith("NEG_NC7") else 3,
                          cpu_note="about one full check (127 s)" if name in ("NEG_NC5a_missing_root",) or name.startswith("NEG_NC7") else "small",
                          note=n + ("  (informational: a finer tree may legitimately certify an easier box)" if name.startswith("INFO") else ""),
                          smoke=(name == "NEG_NC4c_target_LB")))
    src = [S41 + "/code/hmin_exact.py", S42 + "/checker/check.cpp", S42 + "/checker/check_w.cpp", S42 + "/run_check.sh",
           S42 + "/code/nc_all.py", S42 + "/code/nc_extra.py"]
    data = [S42 + "/" + c for c in certs]
    data += [S42 + "/runs/nc/" + f for f in sorted(os.listdir(os.path.join(WSO, S42, "runs/nc")))
             if f not in ("pocket_slab_swap.jsonl",)]
    data += [S42 + "/runs/nc_results.json", S42 + "/runs/nc_extra.json"]
    build = r'''
# S4.2 second checker, exactly as on the Mac (rebuilds there reproduce the original binaries byte for byte):
#   clang++ -O2 -std=c++17 -ffp-contract=off -fno-fast-math -Wall -Wno-unused-function -o check check.cpp
#   clang++ -std=c++17 -O2 -ffp-contract=off -DW_DEG_V=0.1 -DW_STR='"1/10"' -DKAPPA_BB_V=0.0017454 -DKAPPA_FF_V=0.0034907 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -o check_w10 check_w.cpp
cd "$WS/phase2/S4/s42-burns/checker"
"$CXX" -O2 -std=c++17 -ffp-contract=off -fno-fast-math -Wall -Wno-unused-function -o check check.cpp
"$CXX" -std=c++17 -O2 -ffp-contract=off -DW_DEG_V=0.1 -DW_STR='"1/10"' -DKAPPA_BB_V=0.0017454 -DKAPPA_FF_V=0.0034907 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -o check_w10 check_w.cpp
"$CXX" --version | head -1
"$PY" -c "import sympy, flint, mpmath; print('sympy', sympy.__version__, 'python-flint', flint.__version__)"
'''
    return dict(id="05-burns", title="Burns: S4.1 h(b) > U exact (hmin_exact.py) and S4.2 open-type theorem, window 0.1 deg (check + check_w10)",
                src=src, data=data, build=build, steps=steps,
                readme="phase2/S4/s4-burns-scout/RESULT.md, phase2/S4/s42-burns/RESULT.md, runs/",
                cpu_extra_note="The single-box controls NC1/NC1b/NC1c/PC/NC2 and NC8 of nc_all.py/nc_extra.py need the "
                               "float-LP harness (primary code, HiGHS) to construct their boxes and are not replayed; "
                               "NC5b (slab swap) was re-classified as INFO locally and is omitted.")
