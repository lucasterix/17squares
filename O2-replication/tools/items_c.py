"""Item specifications 09-10 (see genlib.py for the step format)."""
import json, os, re
from genlib import R, L, WSO, read, parse_cpu

G2 = "phase2/G/g2-sixtilt-charge"
G9 = "phase2/G/g9-charge-bundles"
N3 = "phase2/N/n3-ringcore"
S8 = "phase2/S8/s8-kleddamag"
ALL2048 = ",".join(str(i) for i in range(2048))


def _last_json(logrel, key_regex):
    txt = read(os.path.join(WSO, logrel)) or ""
    m = re.findall(key_regex, txt)
    if not m:
        raise SystemExit("pattern %r not in %s" % (key_regex, logrel))
    return m[-1]


def item09():
    steps = []
    # ------------------------------------------------------------------ g2 FOUR-TILT
    steps.append(dict(comment="(a) FOUR-TILT (g2): per certificate path A (src/verify_class_a.py, S8 engine), the "
                              "independent path B (src/s8copy/pathb.py = S8 path-B code, all 2048 intervals), "
                              "A/B comparison and the path-B class check; controls, re-targets, k=4 corollary, dual "
                              "obstructions (claim 8)"))
    certs = [("5deg", "fourtilt_5deg_V", "out/verA_fourtilt_5deg_V.jsonl", "out/verB_fourtilt_5deg_V.jsonl", "logs/verA_fourtilt_5deg_V.out", 62.6, 1728.5),
             ("4deg", "fourtilt_4deg_V", "out/verA_4deg.jsonl", "out/verB_4deg.jsonl", "logs/verA_4deg.out", 96.9, 2770.7),
             ("164", "fourtilt_164_V", "out/verA_fourtilt.jsonl", "out/verB_fourtilt_all.jsonl", "logs/verA_fourtilt.out", 79.5, 2541.0)]
    for tag, name, va, vb, alog, cpa, cpb in certs:
        C = "certs/%s.json" % name
        steps.append(dict(name="g2_pathA_" + tag, exp=0, cwd=G2, argv=["$PY", "src/verify_class_a.py", C, "--out", va],
                          log=G2 + "/" + alog, expect=[R(r'"M": \d+, "Gamma_small": \d+, "Gamma_all": \d+, "lhs": \d+, "surplus": \d+, "n_intervals": 2048, "n_small": \d+'),
                                                        R(r'"status": "PASS"')],
                          cpu=cpa, cpu_note="in-process wall time (sec)"))
        steps.append(dict(name="g2_pathB_" + tag, exp=0, cwd=G2, argv=["$PY", "src/s8copy/pathb.py", "--cert", C, "--only", ALL2048, "--out", vb],
                          cpu=cpb, cpu_note="footer / per-interval wall time", mem=2,
                          note="path B writes only its output file; judged by the compare and class-check steps"
                               + ("; locally this ran in 4 pieces (verB_fourtilt*.jsonl), here in one run" if tag == "164" else "")))
        steps.append(dict(name="g2_compare_" + tag, exp=0, cwd=G2, after=["g2_pathA_" + tag, "g2_pathB_" + tag],
                          argv=["$PY", "src/pathb_compare.py", "compare", va, vb, C],
                          expect=[L('"sampled": 2048, "agree": 2048, "disagree": []')], cpu=2,
                          note="runs after path A and path B (dependency on path B; path A is much shorter)"))
        cls = {"5deg": (G2 + "/logs/pathb5.out", R(r'\{"sha": "0d5ad2da[^\n]*"status": "PASS"\}')),
               "4deg": (None, L('"surplus": 2684078819, "tan_bound": "6980000/199878199", "u_alpha": "34900585012/998529936295", "status": "PASS"')),
               "164": (None, L('"status": "PASS"'))}[tag]
        steps.append(dict(name="g2_classcheck_" + tag, exp=0, cwd=G2, after="g2_pathB_" + tag,
                          argv=["$PY", "src/pathb_class_check.py", C, vb], log=cls[0], expect=[cls[1]], cpu=2))
    steps.append(dict(name="g2_cor_k4", exp=0, cwd=G2, after="g2_pathB_5deg",
                      argv=["$PY", "src/cor_k4_check.py", "certs/fourtilt_5deg_V.json", "216", "out/verB_fourtilt_5deg_V.jsonl"],
                      log=G2 + "/logs/post5.out", expect=['{"cap": 59738931112, "Gs13": 60305960904, "Ga": 52094525520, "J": 216, "b_J": "44942219/1024000000", "ok": true}'],
                      cpu=2))
    for tag, D, ex in (("5deg", "certs/controls_5deg", "ALL REQUIRED REJECTIONS: True"), ("4deg", "certs/controls_4deg", "ALL REQUIRED REJECTIONS: True")):
        steps.append(dict(name="g2_NEG_controls_" + tag, exp=0, cwd=G2,
                          argv=["$PY", "src/controls_cert2.py", "certs/fourtilt_%s_V.json" % tag, D],
                          log=G2 + ("/logs/post5.out" if tag == "5deg" else "/logs/controls_4deg.out"), expect=[ex],
                          cpu=60, cpu_note="estimate", smoke=(tag == "5deg"),
                          note="7 must-reject tampers (path A and path B static) + 1 informational; exit 0 iff all required rejections happen"))
    for tag in ("5deg", "4deg"):
        rp = os.path.join(WSO, G2, "certs/controls_%s/controls_report.json" % tag)
        recs = json.load(open(rp))["results"]
        pairs = ["%s=%s/%s" % (r["name"], r["A"], r["B"]) for r in recs]
        steps.append(dict(name="g2_NEG_controls_%s_as_recorded" % tag, exp=0, cwd=G2, after="g2_NEG_controls_" + tag,
                          argv=["$PY", "$REPL_PKG/lib/check_controls_report.py", "certs/controls_%s/controls_report.json" % tag,
                                "results", "name", "A", "B"] + pairs,
                          expect=[L("controls as recorded %d/%d" % (len(pairs), len(pairs))), L("CONTROLS AS RECORDED")], cpu=1,
                          smoke=(tag == "5deg"),
                          note="package check: exit codes of path A and path B per control equal the recorded ones "
                               "(controls_cert2.py itself counts any non-zero exit as a rejection)"))
    D = "certs/controls_5deg"
    for TT in ("5", "4.7072"):
        steps.append(dict(name="g2_retarget_T%s_pathA" % TT, exp=0, cwd=G2,
                          argv=["$PY", "src/verify_class_a.py", "%s/retarget_T%s.json" % (D, TT), "--only", "0,1,215,1495", "--out",
                                "%s/retarget_T%s.pathA.jsonl" % (D, TT)], expect=[L('"status": "PARTIAL"')], cpu=30, cpu_note="estimate"))
        steps.append(dict(name="g2_retarget_T%s_pathB" % TT, exp=0, cwd=G2,
                          argv=["$PY", "src/s8copy/pathb.py", "--cert", "%s/retarget_T%s.json" % (D, TT), "--only", "0,1,215,1495", "--out",
                                "%s/retarget_T%s.pathb.jsonl" % (D, TT)], cpu=10, cpu_note="estimate"))
        steps.append(dict(name="g2_NEG_retarget_T%s_check" % TT, exp=0, cwd=G2,
                          after=["g2_retarget_T%s_pathA" % TT, "g2_retarget_T%s_pathB" % TT],
                          argv=["$PY", "src/retarget_check.py", "%s/retarget_T%s.json" % (D, TT), "%s/retarget_T%s.pathA.jsonl" % (D, TT),
                                "%s/retarget_T%s.pathb.jsonl" % (D, TT), "14"],
                          expect=[L('"status": "REJECTED_BY_BOTH"')], cpu=1,
                          note="re-targeted certificate (T'=%s) must be rejected by both paths; exit 0 = REJECTED_BY_BOTH" % TT))
    for dn in ("V4_a0.8952", "V5_a0.8952", "V_a0.8952", "V4_a20", "V6_a20", "V6_a10", "V6_a15", "V6_a25"):
        logrel = G2 + ("/logs/duals1.out" if dn in ("V4_a0.8952", "V5_a0.8952", "V_a0.8952", "V4_a20") else "/logs/queue_duals2.out")
        steps.append(dict(name="g2_dual_" + dn, exp=0, cwd=G2, argv=["$PY", "src/check_dual.py", "certs/dual/dual_%s.json" % dn],
                          log=logrel, expect=[R(r'"status": "OBSTRUCTION_CONFIRMED", "lam": "%s"' %
                                               re.escape(_dual_lam(logrel, dn)))], cpu=30, cpu_note="estimate",
                          smoke=(dn == "V4_a0.8952")))
    # ------------------------------------------------------------------ g9 class-count theorems A-G
    steps.append(dict(comment="(b) class-count theorems A-G (g9): src/verify_full.py and src/verify_globalmin.py (path B "
                              "via s8copy/pathb.py + pathb_box.py, compared with path A tables), kvec_gmin_combine.py; "
                              "tamper controls run after their main run (same out/ checkpoints, as locally)"))
    V = ["$PY", "src/verify_globalmin.py"]
    gsteps = [
        ("g9_A_vfull_k17c0", 0, ["$PY", "src/verify_full.py", "--bundle", "out/lp/U_n6_k17c0_bundle.json", "--tables", "tables/U_n6_k17c0.json", "--n", "6", "--classes", "0", "--min17"],
         "logs/cmd_vfull_k17c0.out", 712.6, None),
        ("g9_B_vfull_k16c0u1", 0, ["$PY", "src/verify_full.py", "--bundle", "out/lp/U_n6_k16c0u1_bundle.json", "--tables", "tables/U_n6_k16c0u1.json", "--n", "6", "--classes", "0"],
         "logs/cmd_vfull_k16c0u1.out", 254.4, None),
        ("g9_B_vgmin_k16c0u1", 0, V + ["--bundle", "out/lp/U_n6_k16c0u1_bundle.json", "--tables", "tables/U_n6_k16c0u1.json", "--n", "6", "--need", "12735445225"],
         "logs/cmd_vgmin_k16c0u1.out", 408.6, None),
        ("g9_C_vgmin_k17c3", 0, V + ["--bundle", "out/lp/U_n6_k17c3_bundle.json", "--tables", "tables/U_n6_k17c3.json", "--n", "6", "--classes", "3", "--need", "58823529293"],
         "logs/cmd_vgmin_k17c3.out", 1130.4, None),
        ("g9_D_vgmin_k17c2", 0, V + ["--bundle", "out/lp/U_n6_k17c2_bundle.json", "--tables", "tables/U_n6_k17c2.json", "--n", "6", "--classes", "2", "--need", "58823529328"],
         "logs/cmd_vgmin_k17c2.out", 871.8, None),
        ("g9_F_cond_vgmin_k17c1v2", 0, ["$PY", "src/cond_vgmin.py", "U_n6_k17c1v2", "1"], "logs/cmd_cvgmin_k17c1v2.out", 455.9, None),
    ]
    for name, exp, argv, lg, cpu, after in gsteps:
        steps.append(dict(name=name, exp=exp, cwd=G9, argv=argv, log=_g9log(lg), expect=_g9expect(lg), cpu=cpu,
                          cpu_note="user time of the original run (/usr/bin/time)", mem=2))
    # G: class-0 run, then the all-intervals run (reuses the class-0 checkpoint), then the combination
    for name, cls, lg, cpu, after in (("g9_G_vgmin_o15_c0", ["--classes", "0"], "logs/cmd_vgmin_o15_c0.out", 69.4, None),
                                      ("g9_G_vgmin_o15_all", [], "logs/cmd_vgmin_o15_all.out", 600.9, "g9_G_vgmin_o15_c0")):
        cmd = ('"$PY" src/verify_globalmin.py --bundle out/lp/U_n6_o15u2v2_bundle.json --tables tables/U_n6_o15u2v2.json --n 6 %s '
               '> %s 2>&1; rc=$?; cat %s; exit $rc' % (" ".join(cls), lg, lg))
        steps.append(dict(name=name, exp=0, cwd=G9, argv=["bash", "-c", cmd], log=_g9log(lg), expect=_g9expect(lg), cpu=cpu,
                          cpu_note="user time of the original run", after=after, mem=2,
                          note="output also written to %s (read by the combination step)" % lg))
    steps.append(dict(name="g9_G_combine", exp=0, cwd=G9, after="g9_G_vgmin_o15_all",
                      argv=["$PY", "src/kvec_gmin_combine.py", "out/lp/U_n6_o15u2v2_bundle.json", "15:logs/cmd_vgmin_o15_c0.out", "2:logs/cmd_vgmin_o15_all.out"],
                      expect=[L('"total": 1002137937374, "total_minus_M": 2137937750'), L('"excluded": true')], cpu=1))
    for name, cls, lg, cpu, after in (("g9_E_vgmin_k16c3u1_c3", ["--classes", "3"], "logs/cmd_vgmin_k16c3u1_c3.out", 1130.0, None),
                                      ("g9_E_vgmin_k16c3u1_all", [], "logs/cmd_vgmin_k16c3u1_all.out", 3990.0, "g9_E_vgmin_k16c3u1_c3")):
        cmd = ('"$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k16c3u1_bundle.json --tables tables/U_n6_k16c3u1.json --n 6 %s '
               '> %s 2>&1; rc=$?; cat %s; exit $rc' % (" ".join(cls), lg, lg))
        steps.append(dict(name=name, exp=0, cwd=G9, argv=["bash", "-c", cmd], log=_g9log(lg), expect=_g9expect(lg), cpu=cpu,
                          cpu_note="estimate for a fresh run (locally 856 s + 2983 s user on a partly reused checkpoint)",
                          after=after, mem=2, note="output also written to %s (read by the combination step)" % lg))
    steps.append(dict(name="g9_E_combine", exp=0, cwd=G9, after="g9_E_vgmin_k16c3u1_all",
                      argv=["$PY", "src/kvec_gmin_combine.py", "out/lp/U_n6_k16c3u1_bundle.json", "16:logs/cmd_vgmin_k16c3u1_c3.out", "1:logs/cmd_vgmin_k16c3u1_all.out"],
                      expect=[L('"total": 1010344265644, "total_minus_M": 10344267496'), L('"excluded": true')], cpu=1))
    # g9 negative controls
    tA = ("import json; d=json.load(open('tables/U_n6_k17c0.json')); d['n6']['per_interval']['0'][0] -= 1; "
          "json.dump(d, open('out/controls/U_n6_k17c0/t_full_tamper.json','w')); print('tampered entry I=0 q=0 ->', d['n6']['per_interval']['0'][0])")
    tB = ("import json; d=json.load(open('tables/U_n6_k16c0u1.json')); p=d['n6']['per_interval']; "
          "I=min(p, key=lambda k: min(v for v in p[k] if v is not None)); "
          "q=min(range(9), key=lambda q: p[I][q] if p[I][q] is not None else 10**30); p[I][q]-=1; "
          "json.dump(d, open('out/controls/U_n6_k16c0u1/t_gmin_tamper.json','w')); print('tampered I', I, 'q', q, '->', p[I][q])")
    negs = [
        ("g9_NEG_A_table_tamper", 3, 'mkdir -p out/controls/U_n6_k17c0 && "$PY" -c "%s" && exec "$PY" src/verify_full.py --bundle out/lp/U_n6_k17c0_bundle.json --tables out/controls/U_n6_k17c0/t_full_tamper.json --n 6 --classes 0 --min17' % tA,
         "g9_A_vfull_k17c0", L('path B mismatch at interval 0 cell (0, 0): B=62499999983 A=62499999982')),
        ("g9_NEG_B_gmin_tamper", 3, 'mkdir -p out/controls/U_n6_k16c0u1 && "$PY" -c "%s" && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k16c0u1_bundle.json --tables out/controls/U_n6_k16c0u1/t_gmin_tamper.json --n 6 --need 12735445225' % tB,
         "g9_B_vgmin_k16c0u1", L('path B quadrant minimum 26460830473 != path A min over quadrant cells 26460830472 at interval 1959')),
        ("g9_NEG_C_gmin_tamper", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_k17c3.json 6 out/controls/U_n6_k17c3_gmin_tamper.json 3 && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k17c3_bundle.json --tables out/controls/U_n6_k17c3_gmin_tamper.json --n 6 --classes 3 --need 58823529293',
         "g9_C_vgmin_k17c3", L('at interval 1876')),
        ("g9_NEG_D_gmin_tamper", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_k17c2.json 6 out/controls/U_n6_k17c2_gmin_tamper.json 2 && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k17c2_bundle.json --tables out/controls/U_n6_k17c2_gmin_tamper.json --n 6 --classes 2 --need 58823529328',
         "g9_D_vgmin_k17c2", L('at interval 1304')),
        ("g9_NEG_F_gmin_tamper", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_k17c1v2.json 6 out/controls/U_n6_k17c1v2_gmin_tamper.json 1 && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k17c1v2_bundle.json --tables out/controls/U_n6_k17c1v2_gmin_tamper.json --n 6 --classes 1 --need 58823529370',
         "g9_F_cond_vgmin_k17c1v2", L('at interval 738')),
        ("g9_NEG_G_count14", 1, 'exec "$PY" src/kvec_gmin_combine.py out/lp/U_n6_o15u2v2_bundle.json 14:logs/cmd_vgmin_o15_c0.out 2:logs/cmd_vgmin_o15_all.out',
         "g9_G_combine", L('"excluded": false')),
        ("g9_NEG_G_wrong_bundle", 3, 'exec "$PY" src/kvec_gmin_combine.py out/lp/U_n6_k17c0_bundle.json 15:logs/cmd_vgmin_o15_c0.out 2:logs/cmd_vgmin_o15_all.out',
         "g9_G_combine", L('"status": "INPUT_ERROR"')),
        ("g9_NEG_G_gmin_tamper_all", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_o15u2v2.json 6 out/controls/U_n6_o15u2v2_gmin_tamper.json && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_o15u2v2_bundle.json --tables out/controls/U_n6_o15u2v2_gmin_tamper.json --n 6',
         "g9_G_combine", L('"status": "FAIL"')),
        ("g9_NEG_G_gmin_tamper_c0", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_o15u2v2.json 6 out/controls/U_n6_o15u2v2_gmin_tamper_c0.json 0 && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_o15u2v2_bundle.json --tables out/controls/U_n6_o15u2v2_gmin_tamper_c0.json --n 6 --classes 0',
         "g9_NEG_G_gmin_tamper_all", L('"status": "FAIL"')),
        ("g9_NEG_E_wrong_bundle", 3, 'exec "$PY" src/kvec_gmin_combine.py out/lp/U_n6_k17c3_bundle.json 16:logs/cmd_vgmin_k16c3u1_c3.out 1:logs/cmd_vgmin_k16c3u1_all.out',
         "g9_E_combine", L('"status": "INPUT_ERROR"')),
        ("g9_NEG_E_gmin_tamper_all", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_k16c3u1.json 6 out/controls/U_n6_k16c3u1_gmin_tamper.json && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k16c3u1_bundle.json --tables out/controls/U_n6_k16c3u1_gmin_tamper.json --n 6',
         "g9_E_combine", L('"status": "FAIL"')),
        ("g9_NEG_E_gmin_tamper_c3", 3, 'mkdir -p out/controls && "$PY" src/make_gmin_tamper.py tables/U_n6_k16c3u1.json 6 out/controls/U_n6_k16c3u1_gmin_tamper_c3.json 3 && exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_k16c3u1_bundle.json --tables out/controls/U_n6_k16c3u1_gmin_tamper_c3.json --n 6 --classes 3',
         "g9_NEG_E_gmin_tamper_all", L('"status": "FAIL"')),
    ]
    steps.append(dict(name="g9_smoke_NEG_G_tamper_c0", exp=3, cwd=G9, smoke="only",
                      argv=["bash", "-c", 'mkdir -p out/smoke && "$PY" src/make_gmin_tamper.py tables/U_n6_o15u2v2.json 6 out/smoke/o15_gmin_tamper_c0.json 0 && '
                                          'exec "$PY" src/verify_globalmin.py --bundle out/lp/U_n6_o15u2v2_bundle.json --tables out/smoke/o15_gmin_tamper_c0.json --n 6 --classes 0'],
                      expect=[L('"status": "FAIL"')], mem=2,
                      note="smoke only: control 'tamper c0' of Theorem G on a fresh out/ (path B stops at the tampered interval 0)"))
    for name, exp, cmd, after, ex in negs:
        steps.append(dict(name=name, exp=exp, cwd=G9, argv=["bash", "-c", cmd], after=after, expect=[ex], cpu=5,
                          cpu_note="small when run after its main run (reads the checkpoint of path B)", mem=2))
    # ------------------------------------------------------------------ n3 CENTRAL-FAR / AOF-count
    steps.append(dict(comment="(c) CENTRAL-FAR(20,1/10), (10,1/10), (45,1/20) and AOF-count(10,1/2;7) (n3): path A "
                              "(src/verify_rc_a.py), independent path B (src/pathb_rc.py) in 4 parts + final decision, "
                              "A/B comparison, 8 tamper controls (rc_controls.py), re-target T'=5 (rc_retarget.py)"))
    n3 = [("cf20", "certs/cf20/cf20_rho1_10_V.json", "0,100,433,867,1567,2047", 85.5, 2435.0,
           '{"sha": "eea9622bd9e8884f8bd84b3b1d1db155e06a06be13950d90008bbeb80d6a9ced", "M": 999999999340, "Gamma_R": 155532043508, "Gamma_all": 53692842399, "lhs": 1014617521892, "surplus": 14617522552, "n_region": 877, "argmin_R": 843, "argmin_all": 1295, "status": "PASS"}'),
          ("cf10", "certs/cf10/cf10_rho1_10_V.json", "0,100,433,1567,2047", 72.9, 1942.0,
           '{"sha": "a94a78ce52f4f9a0b92d89c9529669e36b2ffdf40d6529084d223dea338ec6d0", "M": 999999999388, "Gamma_R": 164577673540, "Gamma_all": 54307676433, "lhs": 1033500496468, "surplus": 33500497080, "n_region": 434, "argmin_R": 433, "argmin_all": 1567, "status": "PASS"}'),
          ("cf45", "certs/cf45/cf45_rho1_20_V.json", "0,100,578,1295,2047", 71.0, 1492.0,
           '{"sha": "a7de71b6a4d31c11b61cace5a8b73220ef7d704bba6a9c6e7965e82619211028", "M": 999999999592, "Gamma_R": 137345300316, "Gamma_all": 54048579495, "lhs": 1002122572236, "surplus": 2122572644, "n_region": 2048, "argmin_R": 578, "argmin_all": 1952, "status": "PASS"}'),
          ("aof7", "certs/aof7/aof10_half_n7_V.json", "0,100,432,1567,2047", 37.6, 1098.0,
           '{"sha": "6bd9e5560d76c1b6626461c7a530deee893fe140dbbbcc00fb830cb128ec0297", "M": 999999999588, "Gamma_R": 67638798007, "Gamma_all": 53826324470, "lhs": 1011734830749, "surplus": 11734831161, "n_region": 434, "argmin_R": 128, "argmin_all": 1952, "status": "PASS"}')]
    n3log = {"cf20": "logs/cert_cf20.out", "cf10": "logs/post_cf10.out", "cf45": "logs/cert_cf45.out", "aof7": "logs/cert_aof7b.out"}
    for x, C, sel, cpa, cpb, final in n3:
        d = os.path.dirname(C)
        lg = N3 + "/" + n3log[x]
        steps.append(dict(name="n3_%s_pathA" % x, exp=0, cwd=N3, argv=["$PY", "src/verify_rc_a.py", C, "--out", d + "/pathA_minima.jsonl"],
                          log=lg, expect=[R(r'"M": \d+, "Gamma_R": \d+, "Gamma_all": \d+, "lhs": \d+, "surplus": \d+'), R(r'"n_region": \d+, "argmin_R": \d+, "argmin_all": \d+, "L": "11689/2500"'),
                                          L('"status": "PASS"')],
                          cpu=cpa, cpu_note="in-process wall time (CF10: 72.7 s user measured)", smoke=(x == "aof7")))
        parts = []
        for p in range(4):
            idx = ",".join(str(i) for i in range(p * 512, (p + 1) * 512))
            parts.append(d + "/pathB_part%d.jsonl" % p)
            steps.append(dict(name="n3_%s_pathB_part%d" % (x, p), exp=0, cwd=N3,
                              argv=["$PY", "src/pathb_rc.py", "--cert", C, "--only", idx, "--out", parts[-1]],
                              expect=[L('{"status": "PART_DONE", "n": 512}')],
                              cpu=round(cpb / 4, 1), cpu_note="sum of per-interval wall seconds / 4"))
        P = ",".join(parts)
        steps.append(dict(name="n3_%s_pathB_final" % x, exp=0, cwd=N3, after=["n3_%s_pathB_part%d" % (x, p) for p in range(4)],
                          argv=["$PY", "src/pathb_rc.py", "--cert", C, "--final", "--parts", P],
                          expect=[L(final)], cpu=5))
        steps.append(dict(name="n3_%s_compare" % x, exp=0, cwd=N3, after=["n3_%s_pathA" % x, "n3_%s_pathB_final" % x],
                          argv=["$PY", "src/compare_ab.py", d + "/pathA_minima.jsonl", P],
                          expect=[L('"n_diff": 0, "diff": []')], cpu=2))
        if x == "aof7":
            steps.append(dict(name="n3_aof7_smoke_pathB_128", exp=0, cwd=N3, smoke="only",
                              argv=["$PY", "src/pathb_rc.py", "--cert", C, "--only", "128", "--out", d + "/smoke_pathB_128.jsonl"],
                              note="smoke only: path B on the region-argmin interval 128 of AOF-count"))
        steps.append(dict(name="n3_%s_NEG_controls" % x, exp=0, cwd=N3, argv=["$PY", "src/rc_controls.py", C, d + "/controls"],
                          expect=[L('{"all_rejected": true}')], cpu=10, cpu_note="wall 8-10 s", smoke=(x == "aof7")))
        recs = json.load(open(os.path.join(WSO, N3, d, "controls/controls_report.json")))["results"]
        pairs = ["%s=%s/%s" % (r["tamper"], r["pathA_exit"], r["pathB_exit"]) for r in recs]
        steps.append(dict(name="n3_%s_NEG_controls_as_recorded" % x, exp=0, cwd=N3, after="n3_%s_NEG_controls" % x,
                          argv=["$PY", "$REPL_PKG/lib/check_controls_report.py", d + "/controls/controls_report.json",
                                "results", "tamper", "pathA_exit", "pathB_exit"] + pairs,
                          expect=[L("controls as recorded %d/%d" % (len(pairs), len(pairs))), L("CONTROLS AS RECORDED")], cpu=1,
                          smoke=(x == "aof7"),
                          note="package check: exit codes of both paths per tamper equal the recorded ones"))
        steps.append(dict(name="n3_%s_NEG_retarget_T5" % x, exp=0, cwd=N3, argv=["$PY", "src/rc_retarget.py", d + "/retarget_T5.json", sel],
                          log=lg, expect=[R(r'"pathA_status": "PARTIAL", "pathB_exit": 0, "lhs_A": \d+, "rejected_A": true, "lhs_B": \d+, "rejected_B": true, "paths_agree": true'),
                                          L('"status": "REJECTED_BY_BOTH"')], cpu=8, cpu_note="wall 6-9 s"))
    src = [G2 + "/src/" + f for f in ("verify_class_a.py", "pathb_class_check.py", "pathb_compare.py", "retarget_check.py",
                                      "cor_k4_check.py", "controls_cert2.py", "check_dual.py", "s8copy/pathb.py",
                                      "s8copy/engine_a.py", "s8copy/cert_a.py")]
    src += [G2 + "/" + f for f in ("run.sh", "cert5.sh", "pathb5.sh", "post5.sh", "duals1.sh", "queue_duals2.sh")]
    src += [G9 + "/src/" + f for f in ("verify_full.py", "verify_globalmin.py", "kvec_gmin_combine.py", "make_gmin_tamper.py",
                                       "cond_vgmin.py", "kvec_check.py", "common.py", "pathb_box.py", "s8copy/pathb.py",
                                       "s8copy/engine_a.py", "s8copy/cert_a.py", "s8copy/charge_engine.py")]
    src += [N3 + "/src/" + f for f in ("pathb_rc.py", "verify_rc_a.py", "verify_class_a.py", "compare_ab.py", "rc_controls.py",
                                       "rc_retarget.py", "s8copy/pathb.py", "s8copy/engine_a.py", "s8copy/cert_a.py",
                                       "s8copy/charge_engine.py")]
    src += [N3 + "/" + f for f in ("run.sh", "cert_cf20.sh", "cert_aof7b.sh", "cert_cf45.sh", "pathb_cf10.sh", "post_cf10.sh")]
    data = [G2 + "/certs/" + f for f in ("fourtilt_5deg_V.json", "fourtilt_4deg_V.json", "fourtilt_164_V.json",
                                         "controls_5deg/retarget_T5.json", "controls_5deg/retarget_T4.7072.json")]
    data += [G2 + "/certs/dual/dual_%s.json" % dn for dn in ("V4_a0.8952", "V5_a0.8952", "V_a0.8952", "V4_a20", "V6_a20",
                                                             "V6_a10", "V6_a15", "V6_a25")]
    data += [G2 + "/data/KLEDDAMAG_LICENSE"] if os.path.exists(os.path.join(WSO, G2, "data/KLEDDAMAG_LICENSE")) else []
    for lab in ("U_n6_k17c0", "U_n6_k16c0u1", "U_n6_k17c3", "U_n6_k17c2", "U_n6_k17c1v2", "U_n6_o15u2v2", "U_n6_k16c3u1"):
        data += [G9 + "/out/lp/%s_bundle.json" % lab, G9 + "/tables/%s.json" % lab]
    for x, C, *_ in n3:
        data += [N3 + "/" + C, N3 + "/" + os.path.dirname(C) + "/retarget_T5.json"]
    build = r'''
# pure Python (numpy, numba JIT, python-flint); numba caches go to the work tree
export NUMBA_CACHE_DIR="$REPL_WORK/numba_cache"
mkdir -p "$NUMBA_CACHE_DIR"
# Kleddamag v1.1.0 certificate for the dual checks (claim 8): downloaded from the pinned commit, SHA-256 verified
"$PY_SYS" "$REPL_PKG/lib/fetch_kleddamag.py" "$WS" "$REPL_WORK/kleddamag" ${KLEDDAMAG_LOCAL:+--local "$KLEDDAMAG_LOCAL"}
cd "$WS/phase2/G/g2-sixtilt-charge"; mkdir -p out logs certs/controls_4deg certs/controls_5deg
cd "$WS/phase2/G/g9-charge-bundles"; mkdir -p out/controls logs
cd "$WS/phase2/N/n3-ringcore"; mkdir -p logs certs/cf20/controls certs/cf10/controls certs/cf45/controls certs/aof7/controls
# warm the numba JIT cache once (compilation time is not checker time); failures here are reported, not fatal
cd "$WS/phase2/G/g2-sixtilt-charge/src/s8copy" && "$PY" -c "import pathb, engine_a; print('numba modules import ok')" || true
"$PY" -c "import numba, flint, numpy; print('numba', numba.__version__, 'python-flint', flint.__version__, 'numpy', numpy.__version__)"
'''
    return dict(id="09-fourtilt-classes-ringcore", title="FOUR-TILT (g2), class-count theorems A-G (g9), CENTRAL-FAR and AOF-count (n3)",
                src=src, data=data, build=build, steps=steps,
                readme="phase2/G/g2-sixtilt-charge/RESULT.md, phase2/G/g9-charge-bundles/RESULT.md, phase2/N/n3-ringcore/RESULT.md",
                cpu_extra_note="Path-B times are in-process wall seconds (single-threaded numba). The g9 E runs are "
                               "estimated for an empty checkpoint directory (the shipped out/ contains no checkpoints, "
                               "so nothing is replayed from cache).")


def _dual_lam(logrel, dn):
    txt = read(os.path.join(WSO, logrel))
    m = re.search(r'"status": "OBSTRUCTION_CONFIRMED", "lam": "([^"]+)"[^\n]*\n\s*check %s exit 0' % re.escape(dn), txt)
    if not m:
        raise SystemExit("dual %s not found in %s" % (dn, logrel))
    return m.group(1)


def _g9log(lg):
    p = G9 + "/" + lg
    return p if os.path.exists(os.path.join(WSO, p)) else None


def _g9expect(lg):
    p = os.path.join(WSO, G9, lg)
    if not os.path.exists(p):
        return [L('"status": "PASS"')]
    txt = read(p)
    m = re.search(r'\{"bundle": "[^"]+", "sha": "[0-9a-f]+".*?(?=, "cpu_s")', txt)
    out = [m.group(0)] if m else []
    m2 = re.search(r'"cpu_s": [\d.]+, (.*?)\}', txt)
    if m2 and m2.group(1).strip():
        out.append(m2.group(1))
    elif '"status": "PASS"' in txt:
        out.append('"status": "PASS"')
    return out


# ------------------------------------------------------------------------------------------------ 10 Kleddamag replay
LIST64 = ("1207,547,548,549,550,551,552,553,554,555,556,557,558,559,560,561,27,32,73,94,107,149,235,255,263,334,378,395,411,"
          "462,469,489,505,514,649,676,703,721,775,852,938,1029,1050,1088,1127,1202,1216,1247,1268,1300,1426,1442,1454,1481,"
          "1490,1549,1584,1589,1640,1743,1747,1757,1764,1804")


def item10():
    txt = read(os.path.join(WSO, S8, "logs/chain.log"))
    assert ("pathB list " + LIST64) in txt
    list96 = re.search(r"chain2 start .*? list ([0-9,]+)", txt).group(1)
    assert len(list96.split(",")) == 96
    steps = []
    steps.append(dict(comment="S8: our own exact replay of Kleddamag's certified bound s(17) > 232001/50000 = 4.64002 "
                              "(certificate downloaded from the pinned commit, see lib/fetch_kleddamag.py). Path A: all "
                              "2048 intervals (src/run_a.py), receipt cross-check; path B (src/pathb.py, independent code) "
                              "on 160 intervals; controls"))
    steps.append(dict(name="s8_pathA_full", exp=0, cwd=S8, argv=["$PY", "src/run_a.py", "--out", "out/pathA_full_T464002.jsonl"],
                      cpu=425.4, cpu_note="footer of out/pathA_full_T464002.jsonl (RUSAGE_SELF)", mem=2))
    steps.append(dict(name="s8_receipt_crosscheck", exp=0, cwd=S8, after="s8_pathA_full",
                      argv=["$PY", "$ITEM_DIR/pkg_checks/receipt_crosscheck.py", "out/pathA_full_T464002.jsonl"],
                      expect=[L("n 2048 M 16978369232 budget_units 16978369232"), L("Gamma 998727933 binding [1207] 17G-M 5629"),
                              L("match_min 2048 match_cells 2048"), L("node rows 2048 match node min 2048 match node cells 2048"),
                              L("match publication 2048"), L("CROSSCHECK OK")], cpu=2,
                      note="package script replaying the ad-hoc receipt cross-check of the S8 session (transcript 16:05 CEST)"))
    steps.append(dict(name="s8_pathB_64", exp=0, cwd=S8, argv=["$PY", "src/pathb.py", "--only", LIST64, "--out", "out/pathB_64.jsonl"],
                      log=S8 + "/logs/pathB_64.log", cpu=480.7, cpu_note="/usr/bin/time -p", mem=2))
    steps.append(dict(name="s8_pathB_extra96", exp=0, cwd=S8, argv=["$PY", "src/pathb.py", "--only", list96, "--out", "out/pathB_extra96.jsonl"],
                      log=S8 + "/logs/pathB_extra96.log", cpu=719.6, cpu_note="/usr/bin/time -p", mem=2))
    steps.append(dict(name="s8_pathB_agrees_with_pathA", exp=0, cwd=S8, after=["s8_pathA_full", "s8_pathB_64", "s8_pathB_extra96"],
                      argv=["$PY", "$ITEM_DIR/pkg_checks/pathb_vs_patha.py", "out/pathA_full_T464002.jsonl", "out/pathB_64.jsonl",
                            "out/pathB_extra96.jsonl"],
                      expect=[L("path B intervals 160, agree with path A 160"), L("AGREE OK")], cpu=1,
                      note="package script: per-interval minima of path B equal path A on all 160 intervals"))
    steps.append(dict(name="s8_NEG_controls", exp=0, cwd=S8, after="s8_pathA_full", argv=["$PY", "src/controls.py"],
                      log=S8 + "/logs/controls.log", cpu=15.2, cpu_note="/usr/bin/time -p",
                      expect=[R(r'"binding_interval": 1207, "gamma": 998727933, "charge_at_argmin": 998727933')],
                      note="controls.py always exits 0; its per-control exit codes are compared in the next step"))
    steps.append(dict(name="s8_NEG_controls_as_recorded", exp=0, cwd=S8, after="s8_NEG_controls",
                      argv=["$PY", "$ITEM_DIR/pkg_checks/controls_as_recorded.py", "out/controls/controls_report.json"],
                      expect=[L("controls 11/11 with the recorded exit codes of path A and path B"), L("CONTROLS OK")], cpu=1,
                      note="package script; expected codes from the original out/controls/controls_report.json "
                           "(weight_plus1_consistent_budget is rejected by both paths, as locally; its expect flag was mis-coded)"))
    steps.append(dict(name="s8_e1_control", exp=0, cwd=S8, argv=["$PY", "src/e1_control.py"], log=S8 + "/logs/e1_control.log",
                      expect=[R(r'"total_le_M": true, "slack": 5619874137')], cpu=8.8, cpu_note="/usr/bin/time -p"))
    steps.append(dict(name="s8_test_charge_engine", exp=0, cwd=S8, argv=["$PY", "src/test_charge_engine.py"],
                      expect=[L('"fails": []')], cpu=60, cpu_note="STATE.md (about 60 s)", smoke=True))
    steps.append(dict(name="s8_pathB_smoke_1207", exp=0, cwd=S8, smoke="only",
                      argv=["bash", "-c", 'mkdir -p out/smoke && "$PY" src/pathb.py --only 1207 --out out/smoke/pathB_1207.jsonl && '
                                          'grep -q \'"idx": 1207, "min": 998727933\' out/smoke/pathB_1207.jsonl && echo "SMOKE pathB interval 1207 min 998727933"'],
                      expect=[L("SMOKE pathB interval 1207 min 998727933")],
                      note="smoke only: path B on the binding interval 1207 (min must be 998727933, the receipt value)"))
    mk = ("import json, hashlib; c = json.load(open('data/certificate.json')); c['threshold_orbits'][1]['weight'] += 1; "
          "raw = json.dumps(c).encode(); open('out/smoke/tampered_weight_plus1.json', 'wb').write(raw); "
          "print('tampered_weight_plus1 sha256', hashlib.sha256(raw).hexdigest())")
    steps.append(dict(name="s8_smoke_NEG_weight_plus1", exp=0, cwd=S8, smoke="only",
                      argv=["bash", "-c", 'mkdir -p out/smoke && "$PY" -c "%s" && '
                                          '"$PY" src/verify_a.py --cert out/smoke/tampered_weight_plus1.json --static-only; a=$?; '
                                          '"$PY" src/pathb.py --static --cert out/smoke/tampered_weight_plus1.json; b=$?; '
                                          'echo "SMOKE weight_plus1 pathA_exit=$a pathB_static_exit=$b"; [ $a = 3 ] && [ $b = 3 ]' % mk],
                      expect=[L("tampered_weight_plus1 sha256 d914378f2921285af6620a28ee9dafe07082cb80ce2e86b1c29e1ef4d46cc779"),
                              L("budget mismatch: recomputed 16978369240 != declared 16978369232"),
                              L("budget 16978369240 != declared 16978369232"),
                              L("SMOKE weight_plus1 pathA_exit=3 pathB_static_exit=3")],
                      note="smoke only: control weight_plus1 of src/controls.py (orbit 1 weight +1, declared budget "
                           "unchanged) rebuilt byte-identically (recorded SHA-256) and run through both verifiers"))
    src = [S8 + "/src/" + f for f in ("cert_a.py", "engine_a.py", "run_a.py", "verify_a.py", "pathb.py", "controls.py",
                                      "e1_control.py", "charge_engine.py", "test_charge_engine.py", "geometry_report.py",
                                      "summarize.py")]
    src += [S8 + "/run_chain.sh", S8 + "/run_chain2.sh"]
    data = ["phase1/shared/e1_exact.json", S8 + "/data/KLEDDAMAG_PROVENANCE.md"]
    build = r'''
# Kleddamag v1.1.0 files (certificate, receipts, LICENSE): downloaded from the pinned commit and SHA-256 verified;
# they are NOT part of the data tarball. Offline: KLEDDAMAG_LOCAL=/path/to/17-squares-certified-bound (same tree).
"$PY_SYS" "$REPL_PKG/lib/fetch_kleddamag.py" "$WS" "$REPL_WORK/kleddamag" ${KLEDDAMAG_LOCAL:+--local "$KLEDDAMAG_LOCAL"}
cd "$WS/phase2/S8/s8-kleddamag"
mkdir -p out out/controls logs
export NUMBA_CACHE_DIR="$REPL_WORK/numba_cache"; mkdir -p "$NUMBA_CACHE_DIR"
"$PY" -c "import numba, flint, numpy; print('numba', numba.__version__, 'python-flint', flint.__version__, 'numpy', numpy.__version__)"
'''
    return dict(id="10-kleddamag-replay", title="Kleddamag 4.640020 replay (S8): path A on all 2048 intervals + receipts, path B on 160 intervals, controls",
                src=src, data=data, build=build, steps=steps, readme="phase2/S8/s8-kleddamag/RESULT.md, STATE.md, logs/, out/",
                cpu_extra_note="The T-scans (run_a.py --T ...) and the probe are informational and not replayed.")
