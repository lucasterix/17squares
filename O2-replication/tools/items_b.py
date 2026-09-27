"""Item specifications 06-08 (see genlib.py for the step format)."""
import json, os, re
from genlib import R, L, WSO, read, parse_cpu

# ------------------------------------------------------------------------------------------------ 06 h-word / M2 / LOCAL-h
ME = "phase2/G/g4a-atlas-m2"
SC = ME + "/s42copy"
S42 = "phase2/S4/s42-burns"


def item06():
    steps = []
    steps.append(dict(comment="(1) M2 word bound: F(b) > V = 11689/2500 > U exact (sympy Sturm + python-flint arb), built-in "
                              "negative control K = 4.6756569"))
    steps.append(dict(name="m2_exact", exp=0, cwd=ME, argv=["$PY", "code/m2_exact.py"], log=ME + "/runs/m2_exact.log",
                      expect=["ALL_OK", R(r"K=11689/2500 \(4\.6756000\): path1 roots in \[0,1\]=0 sign\(1/2\)=1 -> True ; path2 True \(\d+ boxes\)"),
                              R(r"K=46756569/10000000 \(4\.6756569\): path1 roots in \[0,1\]=2 sign\(1/2\)=1 -> False ; path2 False \(\d+ boxes\)")],
                      cpu=1.0, cpu_note="zsh time in the transcript (0.88 s user)", smoke=True,
                      note="exit code 0 iff ALL_OK (the original run piped the output, the exit code was not captured)"))
    steps.append(dict(comment="(2) h-word open type, region C (M2 hub [10,33] deg = Burns [57,80]): copied S4.2 checker "
                              "with added domains, s42copy/checker/check (code/run_regC.sh); validation on S4.2's own certificates"))
    CK = SC + "/checker"
    for d in ("regC1", "regC2"):
        steps.append(dict(name="regC_check_" + d, exp=0, cwd=CK, argv=["./check", "--domain", d, "../cert/%s.jsonl" % d],
                          log=SC + "/runs/check_%s.log" % d, expect=[R(r"DOMAIN %s: .* -> VERIFIED" % d)],
                          cpu={"regC1": 112, "regC2": 139}[d], cpu_note="wall time from runs/regC.log (not timed)"))
    steps.append(dict(name="NEG_regC1_target", exp=1, cwd=CK, argv=["./check", "--target", "4.69", "--domain", "regC1", "../cert/regC1.jsonl"],
                      log=SC + "/runs/nc_regC1_target.log", expect=[R(r"DOMAIN regC1: .* -> REJECTED")], cpu=3))
    steps.append(dict(name="NEG_regC2_missing_root", exp=1, cwd=CK,
                      argv=["bash", "-c", "sed '$d' ../cert/regC2.jsonl > ../cert/nc_regC2_missing.jsonl && exec ./check --domain regC2 ../cert/nc_regC2_missing.jsonl"],
                      log=SC + "/runs/nc_regC2_missing.log", expect=["regC2: missing root slab 39 orth 127", R(r"DOMAIN regC2: .* -> REJECTED")],
                      cpu=131, cpu_note="wall"))
    steps.append(dict(name="valid_s42_pocketfar", exp=0, cwd=CK, argv=["./check", "--domain", "pocketfar", "$WS/%s/cert/pocketfar.jsonl" % S42],
                      log=SC + "/runs/valid_pocketfar_s42.log", expect=[R(r"DOMAIN pocketfar: .* -> VERIFIED")], smoke=True))
    steps.append(dict(name="valid_s42_pocket", exp=0, cwd=CK, argv=["./check", "--domain", "pocket", "$WS/%s/cert/pocket.jsonl" % S42],
                      log=SC + "/runs/valid_pocket_s42.log", expect=[R(r"DOMAIN pocket: .* -> VERIFIED")]))
    steps.append(dict(comment="(3) window 0.15 deg (M2 hub [39.5,80]): copied check_w.cpp (version check_w.cpp.bak_before_regBm) "
                              "built as check_w15pw / check_w15pw505 (code/run_w15.sh, run_w15far.sh, run_w15gap.sh)"))
    steps.append(dict(name="w15_pocketw_45_50p25", exp=0, cwd=CK, argv=["./check_w15pw", "--domain", "pocketw", "../cert/w15_pocket_45_50p25.jsonl"],
                      log=SC + "/runs/check_w15pw.log", expect=[R(r"DOMAIN pocketw: b in \[45, 50\.25\] deg, .* -> VERIFIED")], mem=2))
    steps.append(dict(name="w15_pocketfar", exp=0, cwd=CK, argv=["./check_w15pw", "--domain", "pocketfar", "../cert/w15_pocketfar.jsonl"],
                      log=SC + "/runs/check_w15_pocketfar.log", expect=[R(r"DOMAIN pocketfar: .* -> VERIFIED")], cpu=3, cpu_note="wall"))
    steps.append(dict(name="w15_pocketw_full_45_50p5", exp=0, cwd=CK, argv=["./check_w15pw505", "--domain", "pocketw", "../cert/w15_pocket_full.jsonl"],
                      log=SC + "/runs/check_w15pw505.log", expect=[R(r"DOMAIN pocketw: b in \[45, 50\.5\] deg, .* -> VERIFIED")], mem=2))
    steps.append(dict(name="NEG_w15_target", exp=1, cwd=CK, argv=["./check_w15pw", "--target", "4.69", "--domain", "pocketw", "../cert/w15_pocket_45_50p25.jsonl"],
                      log=SC + "/runs/nc_w15_target.log", expect=[R(r"DOMAIN pocketw: .* -> REJECTED")], cpu=9, cpu_note="wall"))
    steps.append(dict(name="NEG_w15_missing_root", exp=1, cwd=CK,
                      argv=["bash", "-c", "sed '$d' ../cert/w15_pocket_45_50p25.jsonl > ../cert/nc_w15_missing.jsonl && exec ./check_w15pw --domain pocketw ../cert/nc_w15_missing.jsonl"],
                      log=SC + "/runs/nc_w15_missing.log", expect=["pocketw: missing root slab 20 orth 127", R(r"DOMAIN pocketw: .* -> REJECTED")],
                      cpu=603, cpu_note="wall", mem=2))
    steps.append(dict(name="NEG_w15_pocketfar_target", exp=1, cwd=CK, argv=["./check_w15pw", "--target", "4.69", "--domain", "pocketfar", "../cert/w15_pocketfar.jsonl"],
                      log=SC + "/runs/nc_w15_pocketfar_target.log", expect=[R(r"DOMAIN pocketfar: .* -> REJECTED")], cpu=1, smoke=True))
    steps.append(dict(name="NEG_w15pw505_target", exp=1, cwd=CK, argv=["./check_w15pw505", "--target", "4.69", "--domain", "pocketw", "../cert/w15_pocket_full.jsonl"],
                      log=SC + "/runs/nc_w15pw505_target.log", expect=[R(r"DOMAIN pocketw: .* -> REJECTED")], cpu=11, cpu_note="wall"))
    steps.append(dict(comment="(4) LOCAL-h: certified neighbourhoods of the 15 h-basins, path 1 (arb, M2 frame) and path 2 "
                              "(mpmath.iv, Burns frame), both with the built-in control 1.5 r_p + 0.005"))
    steps.append(dict(name="localh_radii_arb", exp=0, cwd=ME, argv=["$PY", "code/local_radii.py", "3/20", "79/2", "80", "7/100"],
                      log=ME + "/runs/local_radii_w15.log", time=ME + "/runs/local_radii_w15.time",
                      expect=["ALL VERIFIED 15 basins"], smoke=True))
    steps.append(dict(name="localh_radii_check_mpmath", exp=0, cwd=ME, after="localh_radii_arb",
                      argv=["$PY", "code/local_radii_check.py", "runs/local_radii_w3_20_ra7_100.json"],
                      log=ME + "/runs/local_radii_check_w15.log", time=ME + "/runs/local_radii_check_w15.time",
                      expect=["path2: 15/15 verified, 15/15 negative controls rejected"], smoke=True))
    steps.append(dict(comment="(5) exact-pattern word certificates (target U+1e-3): checker wordcert_check.py (mpmath.iv) "
                              "and the arb checker wordcertC_check_arb.py (code/run_wordcert*.sh, run_m2regB_checks4.sh)"))
    WC = ME + "/runs/wordcert"
    for tag in ("wc2_4.682461_hw10_off1_1000", "wc2_4.683018_hw1_off1_1000", "wc2_4.683014_hw1_off1_1000",
                "wc2_4.685293_hw1_off1_1000"):
        steps.append(dict(name="wordcert_mpmath_" + tag[4:], exp=0, cwd=ME, argv=["$PY", "code/wordcert_check.py", "runs/wordcert/%s.json" % tag],
                          log=WC + "/%s.check.log" % tag, time=WC + "/%s.check.time" % tag,
                          expect=[R(r"%s\.json: target \S+ leaves \d+ \(mv \d+, nv \d+\) failed 0 complete True min margin \S+ -> VERIFIED" % re.escape(tag))]))
    steps.append(dict(name="wordcert_mpmath_4.682461_hw1", exp=0, cwd=ME, argv=["$PY", "code/wordcert_check.py", "runs/wordcert/wc2_4.682461_hw1_off1_1000.json"],
                      expect=[L("wc2_4.682461_hw1_off1_1000.json: target 2338265046802275475817/500000000000000000000 leaves 89 (mv 78, nv 11) failed 0 complete True")],
                      cpu=38.3, cpu_note="transcript (interactive run, 38.09 s user)", smoke=True))
    for tag in ("wc2_4.682461_hw10_off1_1000", "wc2_4.682975_hw1_off1_1000", "wc2_4.683014_hw1_off1_1000",
                "wc2_4.683018_hw1_off1_1000", "wc2_4.685293_hw1_off1_1000"):
        steps.append(dict(name="wordcert_arb_" + tag[4:], exp=0, cwd=ME, argv=["$PY", "code/wordcertC_check_arb.py", "runs/wordcert/%s.json" % tag],
                          log=WC + "/%s.arbcheck.log" % tag, time=WC + "/%s.arbcheck.time" % tag,
                          expect=[R(r"%s\.json: target \S+ leaves \d+ \(mv \d+, nv \d+\) failed 0 complete True min margin \S+ -> VERIFIED" % re.escape(tag))]))
    X1 = "runs/wordcert/wc2_4.682461_hw1_off1_1000.json"
    trunc = ("import json; d=json.load(open('runs/wordcert/wc2_4.682461_hw1_off1_1000.json')); d['tree']=d['tree'][:-1]; "
             "json.dump(d,open('runs/wordcert/nc_trunc.json','w'))")
    for ck, pre in (("wordcert_check.py", "mpmath"), ("wordcertC_check_arb.py", "arb")):
        lg = {"mpmath": ("nc_target.log", "nc_tamper0.log", "nc_trunc.log"), "arb": ("nc_arb_target.log", "nc_arb_tamper.log", "nc_arb_trunc.log")}[pre]
        steps.append(dict(name="NEG_wordcert_%s_target" % pre, exp=1, cwd=ME, argv=["$PY", "code/" + ck, X1, "--target", "4.682561"],
                          log=WC + "/" + lg[0], expect=[R(r"target 4682561/1000000 leaves 89 \(mv 78, nv 11\) failed 53 complete True .* -> REJECTED")],
                          cpu=40 if pre == "mpmath" else 3, cpu_note="estimate", smoke=(pre == "arb")))
        steps.append(dict(name="NEG_wordcert_%s_tamper0" % pre, exp=1, cwd=ME, argv=["$PY", "code/" + ck, X1, "--tamper", "0"],
                          log=WC + "/" + lg[1], expect=[R(r"leaves 89 \(mv 78, nv 11\) failed 1 complete True .* -> REJECTED")],
                          cpu=40 if pre == "mpmath" else 3, cpu_note="estimate"))
        steps.append(dict(name="NEG_wordcert_%s_trunc" % pre, exp=1, cwd=ME,
                          argv=["bash", "-c", '"$PY" -c "%s" && exec "$PY" code/%s runs/wordcert/nc_trunc.json' % (trunc, ck)],
                          log=WC + "/" + lg[2], expect=["ValueError: tree truncated"], cpu=2,
                          after="NEG_wordcert_mpmath_trunc" if pre == "arb" else None))
    steps.append(dict(comment="(6) M2 region B (hub [33,39.5] deg) in exact-pattern robust form: 16 branch certificates, "
                              "arb checker 16/16 and the slower mpmath checker on the 5 branches it finished locally"))
    for b in ("0000", "0001", "0010", "0011", "0100", "0101", "0110", "0111", "1000", "1001", "1010", "1011", "1100",
              "1101", "1110", "1111"):
        tag = "wcC_M2full_br%s_b33-79_2_a12_a712" % b
        steps.append(dict(name="regB_arb_br" + b, exp=0, cwd=ME, argv=["$PY", "code/wordcertC_check_arb.py", "runs/wordcert/%s.json" % tag],
                          log=WC + "/%s.arbcheck.log" % tag, time=WC + "/%s.arbcheck.time" % tag,
                          expect=[R(r"%s\.json: target \S+ leaves \d+ \(mv \d+, nv \d+\) failed 0 complete True min margin \S+ -> VERIFIED" % re.escape(tag))],
                          smoke=(b == "1101")))
    for b in ("1101", "1111", "1110", "1001", "1010"):
        tag = "wcC_M2full_br%s_b33-79_2_a12_a712" % b
        steps.append(dict(name="regB_mpmath_br" + b, exp=0, cwd=ME, argv=["$PY", "code/wordcertC_check.py", "runs/wordcert/%s.json" % tag],
                          log=WC + "/%s.check.log" % tag, time=WC + "/%s.check.time" % tag,
                          expect=[R(r"%s\.json: target \S+ leaves \d+ \(mv \d+, nv \d+\) failed 0 complete True min margin \S+ -> VERIFIED" % re.escape(tag))]))
    CC = "runs/wordcert/wcC_M2full_br0001_b38-153_4_a3_a73.json"
    steps.append(dict(name="NEG_regB_arb_cell_target", exp=1, cwd=ME, argv=["$PY", "code/wordcertC_check_arb.py", CC, "--target", "4.69"],
                      log=WC + "/nc_arbC_target.log", expect=[R(r"leaves 8 \(mv 8, nv 0\) failed 7 complete True .* -> REJECTED")], cpu=2))
    steps.append(dict(name="NEG_regB_arb_cell_tamper0", exp=1, cwd=ME, argv=["$PY", "code/wordcertC_check_arb.py", CC, "--tamper", "0"],
                      log=WC + "/nc_arbC_tamper.log", expect=[R(r"leaves 8 \(mv 8, nv 0\) failed 1 complete True .* -> REJECTED")], cpu=2))
    steps.append(dict(name="NEG_regB_arb_cell_trunc", exp=1, cwd=ME, argv=["$PY", "code/wordcertC_check_arb.py", "runs/wordcert/nc_truncC.json"],
                      log=WC + "/nc_arbC_trunc.log", expect=["ValueError: tree truncated"], cpu=2))
    steps.append(dict(name="NEG_regB_arb_cell_cells_removed", exp=1, cwd=ME, argv=["$PY", "code/wordcertC_check_arb.py", "runs/wordcert/nc_cellsC.json"],
                      log=WC + "/nc_arbC_cells.log", expect=["IndexError: list index out of range"], cpu=2,
                      note="6 cell rows removed from the spec: the checker crashes (IndexError); recorded locally as informative"))
    src = [ME + "/code/" + f for f in ("m2_exact.py", "local_radii.py", "local_radii_check.py", "hword_ident.py", "cclib.py",
                                       "wordcert_check.py", "wordcertC_check_arb.py", "wordcertC_check.py", "run_regC.sh",
                                       "run_w15.sh", "run_w15far.sh", "run_w15gap.sh", "run_wordcert.sh", "run_wordcert2.sh",
                                       "run_m2regB_checks4.sh")]
    src += [CK + "/check.cpp", CK + "/check_w.cpp.bak_before_regBm"]
    data = [ME + "/data/basins_all.json", ME + "/runs/hword_ident.json", ME + "/data/atlas_configs.jsonl",
            SC + "/cert/regC1.jsonl", SC + "/cert/regC2.jsonl", SC + "/cert/w15_pocket_full.jsonl", SC + "/cert/w15_pocketfar.jsonl",
            S42 + "/cert/pocketfar.jsonl", S42 + "/cert/pocket.jsonl"]
    data += [WC + "/%s.json" % t for t in ("wc2_4.682461_hw10_off1_1000", "wc2_4.682461_hw1_off1_1000", "wc2_4.682975_hw1_off1_1000",
                                           "wc2_4.683014_hw1_off1_1000", "wc2_4.683018_hw1_off1_1000", "wc2_4.685293_hw1_off1_1000",
                                           "wcC_M2full_br0001_b38-153_4_a3_a73", "nc_truncC", "nc_cellsC")]
    data += [WC + "/wcC_M2full_br%s_b33-79_2_a12_a712.json" % b for b in
             ("0000", "0001", "0010", "0011", "0100", "0101", "0110", "0111", "1000", "1001", "1010", "1011", "1100", "1101", "1110", "1111")]
    build = r'''
cd "$WS/phase2/G/g4a-atlas-m2/s42copy/checker"
# region C checker (copied S4.2 checker + domains); on the Mac: clang++ -O2 -ffp-contract=off -std=c++17 -o check check.cpp
"$CXX" -O2 -ffp-contract=off -std=c++17 -o check check.cpp
# window 0.15 checkers: the binaries used were built from the version saved as check_w.cpp.bak_before_regBm
# (the later check_w.cpp only adds an #ifdef REGBM_LO_V block); rebuilds with these flags reproduce them byte for byte
cp check_w.cpp.bak_before_regBm check_w.cpp
"$CXX" -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.15000000000000002 -DW_STR='"3/20"' -DKAPPA_BB_V=0.0026180 -DKAPPA_FF_V=0.0052360 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DPOCKETW_HI=50.25 -DREGC_ON -o check_w15pw check_w.cpp
"$CXX" -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.15000000000000002 -DW_STR='"3/20"' -DKAPPA_BB_V=0.0026180 -DKAPPA_FF_V=0.0052360 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DPOCKETW_HI=50.5 -DREGC_ON -o check_w15pw505 check_w.cpp
"$CXX" --version | head -1
# the [45,50.25] certificate is byte-identical to the first 2688 lines of the full [45,50.5] file (not shipped twice)
cd ../cert
head -n 2688 w15_pocket_full.jsonl > w15_pocket_45_50p25.jsonl
"$PY_SYS" - <<'EOF'
import hashlib, sys
h = hashlib.sha256(open("w15_pocket_45_50p25.jsonl", "rb").read()).hexdigest()
want = "49a215ba931548f4f8bd0f6fec59d45c969ee9715340f3b9bfc8e5d6cb0db77d"
print("w15_pocket_45_50p25.jsonl sha256", h, "OK" if h == want else "MISMATCH (expected %s)" % want)
sys.exit(0 if h == want else 1)
EOF
mkdir -p "$WS/phase2/G/g4a-atlas-m2/s42copy/runs" "$WS/phase2/G/g4a-atlas-m2/runs/wordcert"
"$PY" -c "import flint, mpmath, numpy, scipy, numba; print('imports ok')"
'''
    return dict(id="06-hword-m2-localh", title="h-word / M2 / LOCAL-h (g4a): F > V exact, region C and window-0.15 certificates, LOCAL-h, word and region-B certificates",
                src=src, data=data, build=build, steps=steps, readme="phase2/G/g4a-atlas-m2/RESULT.md, STATE.md, runs/, s42copy/runs/",
                cpu_extra_note="Region C checks were not timed locally (wall times used). The mpmath checker "
                               "wordcertC_check.py ran locally only on 5 of the 16 region-B branches and the mpmath "
                               "word checker never ran on B012 (4.682975): the package replays exactly what was run.")


# ------------------------------------------------------------------------------------------------ 07 L3 / Cantrell
G4B = "phase2/G/g4b-l3-cantrell"


def item07():
    steps = []
    CK = G4B + "/checker"
    steps.append(dict(comment="closed theorems A (arch [35,39]^2), A-ext (ext22), B (L3), B-bis (L3 bisector), and the far "
                              "families A-far, B-far, B-far-bis (--partial on the hash-pinned *_ok files) and A-far-bis "
                              "(223 certified pairs of the arch bisector run). NOT included: the open valley (80 arch pairs, "
                              "203 L3 cells; package O1)"))
    full = [("arch", "check_arch", "arch_35_39.jsonl", "check_arch", R(r"arch: tau_R <= tau_L in \[35, 39\] deg .* -> ALL VERIFIED")),
            ("arch_ext22", "check_arch_ext22", "arch_ext22.jsonl", "check_arch_ext22", R(r"arch: tau_R <= tau_L, tau_R in \[35, 39\], tau_L in \[40\.5, 41\.25\] deg .* -> ALL VERIFIED")),
            ("l3", "check_l3", "l3_t4950_g3600.jsonl", "check_l3", R(r"l3h: t in \[49\.5, 49\.75\], g in \[36, 36\.25\] deg, .* -> ALL VERIFIED")),
            ("l3bf", "check_l3_bf", "l3bf_49_50_355_365.jsonl", "check_l3bf", R(r"l3h BISECTOR: t in \[49, 50\], g in \[35\.5, 36\.5\] deg .* -> ALL VERIFIED"))]
    for name, binr, cert, lg, rx in full:
        steps.append(dict(name="check_" + name, exp=0, cwd=CK, argv=["./" + binr, "../cert/" + cert],
                          log=G4B + "/runs/%s.log" % lg, time=G4B + "/runs/%s.err" % lg, expect=[rx], mem=2,
                          smoke=(name == "arch_ext22")))
    far = [("arch_far", "check_arch_far", "arch_far_family_ok.jsonl", "arch", 146.33,
            R(r"arch: tau_R <= tau_L, tau_R in \[10, 80\], tau_L in \[10, 80\] deg \(FAR: .* -> present roots verified \(PARTIAL, not a proof\)")),
           ("l3_far", "check_l3_far_1080", "l3_far_family_ok.jsonl", "l3", 92.37,
            R(r"l3h FAR: t in \[10, 80\], g in \[10, 80\] deg .* -> present roots verified \(PARTIAL, not a proof\)")),
           ("l3bf_far", "check_l3_bf_far", "l3bf_far_family_ok.jsonl", "l3bf", 119.62,
            R(r"l3h BISECTOR FAR: t in \[10, 80\], g in \[10, 80\] deg .* -> present roots verified \(PARTIAL, not a proof\)")),
           ("archbf_far", "check_arch_bf_far", "archbf_far_family_ok.jsonl", "archbf", 56.54,
            R(r"arch BISECTOR: tau_R <= tau_L, tau_R in \[10, 80\], tau_L in \[10, 80\] deg \(FAR: .* -> present roots verified \(PARTIAL, not a proof\)"))]
    for name, binr, cert, tag, cpu, rx in far:
        steps.append(dict(name="check_" + name, exp=0, cwd=CK, argv=["./" + binr, "--partial", "../cert/" + cert],
                          log=G4B + "/runs/far_post_%s.log" % tag, expect=[rx], cpu=cpu, cpu_note="user time kept by far_post.py",
                          smoke=(name == "archbf_far" and False),
                          note="Theorem A-far-bis: the 223 CERTIFIED pairs of the arch bisector (valley) run; the 80 open pairs are not part of it" if name == "archbf_far" else ""))
    steps.append(dict(comment="negative controls: NC1 (raised target) of nc_arch.py / nc_l3.py run directly; nc6b.py "
                              "(branch certificate removed, tree truncated, informational bound field); nc_bf.py (B-bis, 9 "
                              "controls); nc_far2.py for the far families (NC1-NC7). All harness scripts exit 0 iff every "
                              "control behaves"))
    def _far2_lines(tag):
        out = []
        for line in read(os.path.join(WSO, G4B, "runs/nc_far2_%s.log" % tag)).splitlines():
            if line.startswith(("NC4_", "NC5_", "NC7_")):
                out.append(line.strip())
            elif line.startswith(("NC2_", "NC3m_")) and "REJECTED" in line:
                out.append(line[:line.index("REJECTED") + len("REJECTED")])
        return out

    nca = read(os.path.join(WSO, G4B, "runs/nc_arch.log"))
    ncl = read(os.path.join(WSO, G4B, "runs/nc_l3.log"))
    steps.append(dict(name="NEG_arch_NC1_target", exp=1, cwd=CK, argv=["./check_arch", "--fail-fast", "--target", "4.6802", "../cert/arch_35_39.jsonl"],
                      log=G4B + "/runs/nc_arch.log", expect=["root 0 0 0 REJECTED: node test failed: bound below target bound 4.677863"],
                      cpu=5, cpu_note="small (fail-fast)", smoke=True))
    steps.append(dict(name="NEG_l3_NC1_target", exp=1, cwd=CK, argv=["./check_l3", "--fail-fast", "--target", "4.6786", "../cert/l3_t4950_g3600.jsonl"],
                      log=G4B + "/runs/nc_l3.log", expect=["root 0 REJECTED: node test failed: bound below target bound 4.678038"],
                      cpu=5, cpu_note="small (fail-fast)"))
    steps.append(dict(name="NEG_nc6b_arch_l3", exp=0, cwd=G4B + "/code", argv=["$PY", "nc6b.py"], log=G4B + "/runs/nc6b.log",
                      time=G4B + "/runs/nc6b.time",
                      expect=["EXIT 0", "arch a_branch_cert_removed (root (0, 0, 0)): rc 1 -> BEHAVES (rejected) | root 0 0 0 REJECTED: leaf with uncertified branches",
                              "arch b_tree_truncated (root (0, 0, 0)): rc 1 -> BEHAVES (rejected) | root 0 0 0 REJECTED: tree truncated",
                              "l3 a_branch_cert_removed (root (0,)): rc 1 -> BEHAVES (rejected) | root 0 REJECTED: leaf with uncertified branches",
                              "l3 b_tree_truncated (root (0,)): rc 1 -> BEHAVES (rejected) | root 0 REJECTED: tree truncated"],
                      mem=2, note="control (c) for L3 was killed by hand locally (informational); here it runs to the end (~6 CPU-min more)"))
    steps.append(dict(name="NEG_nc_bf_l3bisector", exp=0, cwd=CK,
                      argv=["$PY", "$WS/%s/code/nc_bf.py" % G4B, "$WS/%s/checker/check_l3_bf" % G4B,
                            "$WS/%s/cert/l3bf_49_50_355_365.jsonl" % G4B, "$WS/%s/cert/l3_t4950_g3600.jsonl" % G4B],
                      log=G4B + "/runs/nc_bf.log",
                      expect=["EXIT 0", "NC1_target_4.6790 BEHAVES (rejected) 1 root 0 0 0 REJECTED: node test failed: bound below target bound 4.677526",
                              "NC3_root_deleted BEHAVES (rejected) 1 missing root 2 0 0", "NC4_root_duplicated BEHAVES (rejected) 3 duplicate root 0 0 3",
                              "NC5_window_field BEHAVES (rejected) 3 window differs", "NC7_status_field BEHAVES (rejected) 3 root status maxnodes",
                              "NC8_root_outside_domain BEHAVES (rejected) 3 root outside the domain"],
                      cpu=300, cpu_note="estimate (not timed)"))
    for tag, binr, cert, hi, hj in (("arch", "check_arch_far", "arch_far_family_ok.jsonl", "22", "22"),
                                    ("l3", "check_l3_far_1080", "l3_far_family_ok.jsonl", "39", "26"),
                                    ("l3bf", "check_l3_bf_far", "l3bf_far_family_ok.jsonl", "39", "26"),
                                    ("archbf", "check_arch_bf_far", "archbf_far_family_ok.jsonl", "22", "22")):
        steps.append(dict(name="NEG_nc_far2_" + tag, exp=0, cwd=G4B,
                          argv=["$PY", "$WS/%s/code/nc_far2.py" % G4B, "$WS/%s/checker/%s" % (G4B, binr), "$WS/%s/cert/%s" % (G4B, cert), tag, hi, hj],
                          log=G4B + "/runs/nc_far2_%s.log" % tag, expect=["EXIT 0"] + _far2_lines(tag), cpu=120, cpu_note="estimate (not timed)"))
    src = [CK + "/" + f for f in ("check_arch.cpp", "check_arch_ext.cpp", "check_l3.cpp", "check_l3_bf.cpp", "check_arch_far.cpp",
                                  "check_l3_far.cpp", "check_l3_bf_far.cpp", "check_arch_bf_far.cpp")]
    src += [G4B + "/code/" + f for f in ("nc6b.py", "nc_bf.py", "nc_far2.py", "closed.py", "words.py", "wlib.py",
                                        "run_bb.sh", "run_ext22.sh", "bf_check.sh", "far_post.py")]
    data = [G4B + "/cert/" + f for f in ("arch_35_39.jsonl", "arch_ext22.jsonl", "l3_t4950_g3600.jsonl", "l3bf_49_50_355_365.jsonl",
                                         "arch_far_family_ok.jsonl", "l3_far_family_ok.jsonl", "l3bf_far_family_ok.jsonl",
                                         "archbf_far_family_ok.jsonl")]
    data += [G4B + "/data/basins_all_copy.json"]
    build = r'''
# C++17 checkers, exact commands from the original session (rebuilds on the Mac reproduce all 8 binaries byte for byte)
cd "$WS/phase2/G/g4b-l3-cantrell/checker"
"$CXX" -O2 -ffp-contract=off -std=c++17 -o check_arch check_arch.cpp
"$CXX" -O2 -ffp-contract=off -std=c++17 -o check_l3 check_l3.cpp
"$CXX" -O2 -ffp-contract=off -std=c++17 -DNI_V=16 -DNJ_V=25 -DJ0_V=22 -o check_arch_ext22 check_arch_ext.cpp
"$CXX" -std=c++17 -O2 -ffp-contract=off -DTAU_LO_V=10.0 -DTAU_HI_V=80.0 -DNI_V=70 -DNJ_V=70 -DJ0_V=0 -o check_arch_far check_arch_far.cpp
"$CXX" -std=c++17 -O2 -ffp-contract=off -DT_LO_V=10 -DG_LO_V=10 -DNT_V=70 -DNG_V=70 -o check_l3_far_1080 check_l3_far.cpp
"$CXX" -std=c++17 -O2 -ffp-contract=off -o check_l3_bf check_l3_bf.cpp
"$CXX" -std=c++17 -O2 -ffp-contract=off -o check_l3_bf_far check_l3_bf_far.cpp
"$CXX" -std=c++17 -O2 -ffp-contract=off -DTAU_LO_V=10.0 -DTAU_HI_V=80.0 -DNI_V=70 -DNJ_V=70 -o check_arch_bf_far check_arch_bf_far.cpp
"$CXX" --version | head -1
mkdir -p ../runs ../runs/nc_far ../runs/nc6b
"$PY" -c "import numpy, scipy; print('numpy', numpy.__version__, 'scipy', scipy.__version__)"
'''
    return dict(id="07-l3-cantrell", title="L3 and Cantrell open word theorems (g4b): 8 C++17 checkers, valley excluded",
                src=src, data=data, build=build, steps=steps, readme="phase2/G/g4b-l3-cantrell/RESULT.md, STATE.md, runs/",
                cpu_extra_note="Far-family times are user CPU kept by far_post.py; nc_bf.py and nc_far2.py were not timed "
                               "(estimates). ext22 has no documented negative control.")


# ------------------------------------------------------------------------------------------------ 08 local tables
G10 = "phase2/G/g10-local-tables"


def item08():
    steps = []
    recs = [json.loads(l) for l in open(os.path.join(WSO, G10, "logs/checks.jsonl")) if l.strip()]
    last = {}
    for r in recs:
        last[r["path"]] = r
    steps.append(dict(comment="448 node / chain / tree / localisation certificates, each checked by check2/check_node.py or "
                              "check2/check_chain.py (mpmath.iv + Fractions), routed by the certificate's kind exactly like "
                              "check2/verify_all.py (which is not used: it skips pairs already in logs/checks.jsonl)"))
    smoke_pick = {"certs/node_Burns_r1_100_w1_100.json"}
    for path in sorted(last):
        r = last[path]
        assert r["exit"] == 0, path
        chk = "check2/check_chain.py" if r["kind"] == "chain" else "check2/check_node.py"
        nm = re.sub(r"[^A-Za-z0-9_.-]", "_", path[len("certs/"):].replace("/", "__"))
        if nm.endswith(".json"):
            nm = nm[:-5]
        steps.append(dict(name=nm, exp=0, cwd=G10, argv=["$PY", chk, "$WS/%s/%s" % (G10, path)],
                          expect=[L('"ok": true'), L('"nfail": 0')], cpu=r["time"], cpu_note="wall time in logs/checks.jsonl",
                          mem=2 if r["time"] > 100 else 1, smoke=(path in smoke_pick),
                          note="sha256 %s (logs/checks.jsonl)" % r["sha256"][:16]))
    steps.append(dict(comment="CORNER2 at R = 8729/10000 and R = 87292/100000 (check2/check_corner2.py)"))
    for R_, tree, lg, cpu in (("8729/10000", "certs/corner2_R08729.tree", "chk_corner2_R08729.log", 353),
                              ("87292/100000", "certs/corner2_R087292.tree", "chk_corner2_R087292.log", 645)):
        steps.append(dict(name="corner2_" + tree.split("_")[-1].split(".")[0], exp=0, cwd=G10,
                          argv=["$PY", "check2/check_corner2.py", R_, tree], log=G10 + "/logs/" + lg,
                          expect=[R(r'\{"R": "%s", "ok": true, "nrecs": \d+, "closed": \d+, "sym": \d+, "bad": \[\]\}' % re.escape(R_))],
                          cpu=cpu, cpu_note="wall bracket from log mtimes (not timed)"))
    steps.append(dict(comment="negative controls (each harness exits 0 iff every tampered certificate is rejected and the "
                              "untampered one accepted); tampered files are written to certs/negctl/"))
    ncs = [("NEG_node_L3", "negctl_node.py", "certs/node_L3_r3_100_w1_100.json", "negctl_node_L3.log", True),
           ("NEG_node_Burns", "negctl_node.py", "certs/node_Burns_r1_20_w3_1000.json", "negctl_node_Burns.log", False),
           ("NEG_chain_B87s", "negctl_chain.py", "certs/reach/chain_B87s_r1_20_w1_20.json", "negctl3_chain_B87s.log", False),
           ("NEG_tree_B87s", "negctl_tree.py", "certs/chain2/window_B87s_r1_20_W1_10.json", "negctl3_tree_B87s.log", False),
           ("NEG_localise_E1", "negctl_localise.py", "certs/chain2/localise_E1_r1_20_w1_100_w91_100_r91_20.json", None, False),
           ("NEG_empty_B60s", "negctl_empty.py", "certs/reach/chain_B60s_r1_20_w1_20.json", "negctl_empty_chain_B60s_r1_20_w1_20.log", False),
           ("NEG_empty_B153s", "negctl_empty.py", "certs/reach/chain_B153s_r1_20_w1_12.json", "negctl_empty_chain_B153s_r1_20_w1_12.log", False)]
    for name, scr, cert, lg, smoke in ncs:
        ex = []
        if lg:
            t = read(os.path.join(WSO, G10, "logs", lg))
            ex = [t.strip().splitlines()[-1].strip()]
        steps.append(dict(name=name, exp=0, cwd=G10, argv=["$PY", "check2/" + scr, cert], log=(G10 + "/logs/" + lg) if lg else None,
                          expect=ex, cpu=60 if "localise" not in name else 600, cpu_note="estimate (not timed)", smoke=smoke,
                          note="localisation controls 6/6 were run interactively (no log); exit 0 = all as expected" if not lg else ""))
    src = [G10 + "/check2/" + f for f in ("check_node.py", "check_chain.py", "check_corner2.py", "verify_all.py", "negctl_node.py",
                                         "negctl_chain.py", "negctl_tree.py", "negctl_localise.py", "negctl_empty.py",
                                         "negctl_corner2.sh")]
    data = [G10 + "/" + p for p in sorted(last)] + [G10 + "/certs/corner2_R08729.tree", G10 + "/certs/corner2_R087292.tree",
                                                    "phase1/shared/e1_exact.json"]
    build = r'''
cd "$WS/phase2/G/g10-local-tables"
mkdir -p logs certs/negctl
"$PY" -c "import mpmath; print('mpmath', mpmath.__version__, 'backend', mpmath.libmp.BACKEND)"
'''
    return dict(id="08-local-tables", title="Local tables (g10): check2 on all 448 certificates, CORNER2 (2 radii), negative controls",
                src=src, data=data, build=build, steps=steps, readme="phase2/G/g10-local-tables/RESULT.md, logs/checks.jsonl",
                cpu_extra_note="Per-certificate times are wall seconds from logs/checks.jsonl (single-threaded). The "
                               "final checker code never ran on all 448 certificates locally (earlier records predate "
                               "the root-choice guard and the EMPTY-leaf fix): this replication is the first complete run.")
