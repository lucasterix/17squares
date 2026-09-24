"""sa_kernel_rows_xcheck.py -- si20-closure-audit.  FOR INFORMATION ONLY (disclosed): runs a sha256-pinned
COPY of the producer's inherited kernel o20_verify.py (72f6a598..., master-checked at f2ed548) placed in
the session scratchpad, with bytecode writing disabled, to test that its IMPLEMENTED rows are satisfied by
actual configurations:
  (a) typing box: for each of the 9 cells, both signs and several tilt boxes, the kernel's B1-B3 box of
      the T centre equals my own derivation (REPORT section 3) exactly (boxes not straddling sqrt2-1);
  (b) the nine master-verified actual 16-square configurations (pack16; two T squares in cells 0101 and
      0202, fourteen near-axis squares in the si 20 structure): at the degenerate tilt box of each
      configuration, the actual centres lie in the kernel's variable box (typing + W14/W+ core boxes),
      every ch row the kernel accepts holds, and every disjunction pk (all four ends of both squares),
      tt, tc (28), aa (all 91 core pairs) and ta (28) has an option whose rows all hold.
This checks the direction of the implemented rows on real configurations; it is not a proof and is not
used as evidence for any exclusion.  Prints SA KERNEL ROWS XCHECK PASS."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys
from fractions import Fraction as Q
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sa_geom import cm, am, wm, V, s, d, gam
PROD = os.path.abspath(os.path.join(HERE, "..", "..", "20260923-04", "c14-orbit20-2"))
SCR = "/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/si20-closure-audit"
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
PIN = "72f6a5986e5edd24e6f2cc4ebb140b30c21d511d6042c92e15831608a607b7bd"


def load_kernel():
    os.makedirs(SCR, exist_ok=True)
    src = os.path.join(PROD, "o20_verify.py")
    raw = open(src, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == PIN
    dst = os.path.join(SCR, "o20_verify_copy.py")
    open(dst, "wb").write(raw)
    code = compile(raw, dst, "exec", optimize=0)
    mod = type(sys)("o20_verify_copy")
    exec(code, mod.__dict__)
    return mod


def my_typing_box(cell, m0, m1):
    iota = (1 - s) / 2
    eL, eR = s + iota, 3 * s + d - iota
    wl = min(wm(Q(m0)), wm(Q(m1)))
    # w_hi (boxes below sqrt2-1 only in this test)
    assert m1 * m1 + 2 * m1 - 1 <= 0
    wh = wm(Q(m1))
    f = lambda w: w - gam * (w * w - 1)
    flo, fhi = f(wh), f(wl)
    out = []
    for lab in (cell[1], cell[3]):
        L, H = max(wl / 2, eL + flo / 2), min(V - wl / 2, eR - flo / 2)
        if lab == "1":
            H = min(H, 2 * s + d - flo / 2)
        elif lab == "2":
            L = max(L, 2 * s + flo / 2)
        else:
            H = min(H, 2 * s + fhi / 2); L = max(L, 2 * s + d - fhi / 2)
        out.append((L, H))
    return out


def main():
    K = load_kernel()
    st = K.structure_for([[1, 1], [2, 2]], True)
    assert len(st["cores"]) == 14 and len(K.structure_for([[1, 1], [2, 2]], False)["cores"]) == 14   # R2 analogue
    assert len(st["cx"]) == 1 and len(st["cy"]) == 1 and st["cx"][0][2] == [1, 2] and st["cy"][0][2] == [1, 2]
    # (a) typing boxes
    n = 0
    for cell in [f"0{a}0{b}" for a in "12B" for b in "12B"]:
        for sg in (1, -1):
            for (m0, m1) in ((Q(1, 128), Q(1, 64)), (Q(1, 10), Q(11, 100)), (Q(1, 5), Q(1, 4)), (Q(2, 5), Q(41, 100)), (Q(3, 10), Q(3, 10))):
                inst = K.Inst(st, [cell], [(m0, m1)], [sg], ["wl", "aa", "ta"])
                mine = my_typing_box(cell, m0, m1)
                assert (inst.lo[0], inst.hi[0]) == mine[0] and (inst.lo[1], inst.hi[1]) == mine[1], (cell, m0, m1)
                n += 1
    print("(a) kernel typing box == own derivation on", n, "cell/sign/box cases")
    # (b) pack16 rows
    names = ["mm_8_8_transpose", "mp_rplus_m64_rot180", "mp_wide_a_rot180", "own_mm_8_8", "own_mp_8_8",
             "own_pm_8_8", "own_pp_8_8", "pm_wide_a", "pm_wide_b"]
    tot = {"disj": 0, "ch": 0}
    for nm in names:
        P = json.loads(subprocess.run([GIT, "-C", WT, "show", f"8aa475b:research/master/update-review-20260924/inputs/pack16/{nm}.json"],
                                      capture_output=True, check=True).stdout)
        ms = [Q(x) for x in P["m"]]
        inst = K.Inst(st, P["cells"], [(m, m) for m in ms], P["signs"], ["wl", "aa", "ta"])
        assert not inst.empty
        val = {}
        for i in range(2):
            val[2 * i], val[2 * i + 1] = Q(P["T"][i][0]), Q(P["T"][i][1])
        for key in inst.keys:
            val[inst.cv[key]], val[inst.cv[key] + 1] = Q(P["A"][key][0]), Q(P["A"][key][1])
        for j in range(len(inst.lo)):
            assert inst.lo[j] <= val[j] <= inst.hi[j], (nm, "outside variable box", j)
        delta = {j: val[j] - inst.zeta[j] for j in val}

        def holds(rowname):
            coef, rhs = inst.row(rowname)
            for c in coef.values():
                assert c[0] == c[1]
            assert rhs[0] == rhs[1]
            return sum(c[0] * delta[j] for j, c in coef.items()) <= rhs[1]

        dnames = ["tt:0:1"]
        for i in range(2):
            for side in "LRBT":
                if inst.end(i, side) is not None:
                    dnames.append(f"pk:{i}:{side}")
            for key in inst.keys:
                dnames += [f"tc:{i}:{key}", f"ta:{i}:{key}"]
        for a in range(len(inst.keys)):
            for b in range(a + 1, len(inst.keys)):
                dnames.append(f"aa:{inst.keys[a]}:{inst.keys[b]}")
        for dn in dnames:
            opts = inst.options(dn)
            assert any(all(holds(r) for r in rows) for rows in opts.values()), (nm, "no option holds", dn)
            tot["disj"] += 1
        for ax in "xy":
            for a in inst.keys:
                for b in inst.keys:
                    if a == b:
                        continue
                    try:
                        name = f"ch:{ax}:{a}:{b}"
                        inst.row(name)
                    except AssertionError:
                        continue
                    assert holds(name), (nm, name)
                    tot["ch"] += 1
        print(f"(b) {nm:22s} actual configuration satisfies the kernel's rows ({len(dnames)} disjunctions)")
    print("(b) totals:", tot)
    print("SA KERNEL ROWS XCHECK PASS")


if __name__ == "__main__":
    main()
