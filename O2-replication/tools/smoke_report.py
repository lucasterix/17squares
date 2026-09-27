#!/usr/bin/env python3
"""Write SMOKE_LOCAL.md from the local smoke run (results in _smoke_work/results) and copy its small logs to
smoke_local/. Run on the original Mac after `_smoke_work/run_smoke.sh`."""
import json, os, re, shutil, sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "_smoke_work", "results")
OUT = os.path.join(PKG, "smoke_local")


RERUNS = [("results_rerun", "items 02, 08, 09 after two package fixes (python shim instead of a symlink in "
                             "lib/relocate.py; relocated absolute paths in expected lines)"),
          ("results_rerun09", "item 09 again, with the added smoke step g2_NEG_controls_5deg_as_recorded"),
          ("results_rerun10", "item 10 again, with the added smoke control s8_smoke_NEG_weight_plus1")]


def main():
    sm = json.load(open(os.path.join(RES, "SMOKE_RESULT.json")))
    builds = json.load(open(os.path.join(RES, "builds.json")))
    first = {k: dict(status=v["status"], n_ok=v["n_ok"], n_steps=v["n_steps"]) for k, v in sm["items"].items()}
    used = {k: "results" for k in sm["items"]}
    rerun_cpu = 0.0
    for d, why in RERUNS:
        p = os.path.join(PKG, "_smoke_work", d, "SMOKE_RESULT.json")
        if os.path.exists(p):
            r = json.load(open(p))
            for k, v in r["items"].items():
                sm["items"][k] = v
                used[k] = d
            rerun_cpu += r["summary"]["cpu_s_total"]
    its = sm["items"]
    sm["summary"]["all_as_expected"] = all(v["status"] == "PASS" for v in its.values())
    sm["summary"]["n_steps"] = sum(v["n_steps"] for v in its.values())
    sm["summary"]["n_unexpected"] = sum(v["n_unexpected"] for v in its.values())
    sm["summary"]["cpu_s_total"] = round(sum(v["cpu_s_total"] for v in its.values()), 1)
    console = open(os.path.join(PKG, "_smoke_work", "smoke_console.log"), errors="replace").read()
    m = re.findall(r"^user\s+([\d.]+)\s*$", console, re.M)
    s = re.findall(r"^sys\s+([\d.]+)\s*$", console, re.M)
    r = re.findall(r"^real\s+([\d.]+)\s*$", console, re.M)
    total_cpu = (float(m[-1]) + float(s[-1])) if m and s else None
    wall = float(r[-1]) if r else None
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for it in sm["items"]:
        d = os.path.join(PKG, "_smoke_work", used[it], it)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith(".log") and os.path.getsize(os.path.join(d, f)) < 400000:
                    os.makedirs(os.path.join(OUT, it), exist_ok=True)
                    shutil.copyfile(os.path.join(d, f), os.path.join(OUT, it, f))
    json.dump(sm, open(os.path.join(OUT, "SMOKE_RESULT.json"), "w"), indent=1)
    for d, _ in [("results", "")] + RERUNS:
        p = os.path.join(PKG, "_smoke_work", d, "SMOKE_RESULT.json")
        if os.path.exists(p):
            shutil.copyfile(p, os.path.join(OUT, "SMOKE_RESULT_%s.json" % d))
    shutil.copyfile(os.path.join(RES, "builds.json"), os.path.join(OUT, "builds.json"))
    tar = open(os.path.join(PKG, "data", "replication_data.tar.gz.sha256")).read().split()[0]
    size = os.path.getsize(os.path.join(PKG, "data", "replication_data.tar.gz"))
    L = []
    L.append("# Lokaler Smoke-Test auf dem Mac (27.09.2026)")
    L.append("")
    L.append("Durchgeführt mit genau dem Paket, wie es ausgeliefert wird. Befehl: `_smoke_work/run_smoke.sh`, das heißt:")
    L.append("")
    L.append("```bash")
    L.append("REPL_WORK=_smoke_work REPL_OUT=_smoke_work/results PY=<phase1/venv/bin/python> \\")
    L.append("KLEDDAMAG_LOCAL=<phase2/external/kleddamag-v1.1.0> PYTHONDONTWRITEBYTECODE=1 \\")
    L.append("  /usr/bin/time -p nice -n 10 bash verify_all.sh --smoke -j 3 --nice 0")
    L.append("```")
    L.append("")
    L.append("Die Pipeline lief vollständig durch:")
    L.append("- Das echte Datenarchiv wurde entpackt: %.1f MB, SHA-256 `%s`." % (size / 1e6, tar))
    L.append("- Alle entpackten Dateien wurden gegen `data/DATA_FILES.sha256` geprüft.")
    L.append("- Die Quellen wurden kopiert, und die Pfade wurden umgeschrieben.")
    L.append("- Alle Prüfer wurden gebaut: 14 C++-Binaries mit clang++ und der Rust-Prüfer offline mit den mitgelieferten Crates.")
    L.append("- Die Smoke-Schritte aller zehn Punkte wurden ausgeführt, alles unter `nice -n 10`.")
    L.append("")
    L.append("Abweichungen vom Remote-Ablauf:")
    L.append("- `setup.sh` wurde nicht ausgeführt, weil es hier keinen PyPI-Zugriff gibt. Benutzt wurde die Original-venv")
    L.append("  (`phase1/venv`), nur lesend. Sie hat genau die gepinnten Versionen aus `requirements.txt`.")
    L.append("- Kleddamags Dateien kamen aus der lokalen Kopie `phase2/external/kleddamag-v1.1.0` (`KLEDDAMAG_LOCAL`), nicht")
    L.append("  aus dem Netz. Die SHA-256 wurden wie auf dem Remote-Rechner geprüft.")
    L.append("- Die Download-URL wurde nur per HEAD-Anfrage geprüft: HTTP 200.")
    L.append("")
    L.append("## Erster Lauf und Wiederholungen")
    L.append("")
    L.append("Im ersten Lauf waren 38 von 41 Schritten wie erwartet. Die drei Abweichungen waren Fehler des Pakets, keine")
    L.append("Fehler der Prüfer; sie hatten zwei Ursachen, beide wurden behoben:")
    L.append("")
    L.append("1. `08/NEG_node_L3` (Exit 1 statt 0) und `09/n3_aof7_NEG_controls` (Exit 3 statt 0).")
    L.append("   - Ursache: Einige Kontroll-Harnesses rufen den festen Pfad `<ws>/phase1/venv/bin/python` auf.")
    L.append("   - Das Paket hatte dort einen Symlink auf die venv angelegt. Ein so verlinkter venv-Interpreter findet seine")
    L.append("     `pyvenv.cfg` nicht und läuft ohne die venv-Pakete; die Import-Fehler führten zu Exit 1.")
    L.append("   - Beide Harnesses haben das korrekt als Abweichung gemeldet: die Positivkontrolle bzw. „nicht mit Exit 3 abgelehnt“.")
    L.append("   - Fix: `lib/relocate.py` legt jetzt ein kleines Wrapper-Skript an, das die venv-Python per `exec` startet.")
    L.append("   - Ein dritter Harness, `09/g2_NEG_controls_5deg`, zählt jeden Exitcode ungleich 0 als Ablehnung. Er war deshalb")
    L.append("     trotz des Fehlers grün. Das Paket prüft seither die einzelnen Exitcodes (3) beider Pfade gegen die lokal")
    L.append("     aufgezeichneten Werte: `lib/check_controls_report.py`, Schritte `…_as_recorded` für g2 und n3.")
    L.append("2. `02/s4x_check3_D03`: Exit 0 wie erwartet, aber eine erwartete Zeile fehlte.")
    L.append("   - Ursache: Der Prüfer gibt den übergebenen absoluten Zertifikatspfad aus, und die erwartete Zeile enthielt")
    L.append("     noch den Mac-Pfad.")
    L.append("   - Fix: Die Generierung setzt in erwarteten Zeilen den Pfad des Arbeitsbereichs als `$WS` ein.")
    L.append("")
    L.append("Danach wurden die Smoke-Schritte der Punkte 02, 08 und 09 wiederholt, Punkt 09 ein zweites Mal mit dem neuen")
    L.append("Kontrollschritt. Punkt 10 lief erneut mit einer zusätzlichen Negativkontrolle (`s8_smoke_NEG_weight_plus1`).")
    L.append("Dabei wurden Daten und Builds wiederverwendet (`--skip-unpack --skip-build`). Die Tabelle unten zeigt")
    L.append("für jeden Punkt den letzten Lauf:")
    L.append("")
    for k in sorted(used):
        L.append("- %s: %s (erster Lauf: %s, %d/%d ok)" % (k, used[k], first[k]["status"], first[k]["n_ok"], first[k]["n_steps"]))
    L.append("")
    L.append("## Gesamtergebnis")
    L.append("")
    L.append("- all_as_expected: **%s**" % sm["summary"]["all_as_expected"])
    L.append("- Schritte: %d, davon unerwartet: %d" % (sm["summary"]["n_steps"], sm["summary"]["n_unexpected"]))
    L.append("- CPU der Smoke-Schritte: %.1f s" % sm["summary"]["cpu_s_total"])
    L.append("- CPU der Builds: %.1f s" % sum((b.get("cpu_s") or 0) for b in builds.values()))
    if total_cpu is not None:
        L.append("- CPU des ersten ganzen `verify_all.sh --smoke`: %.1f s = %.1f CPU-Minuten, bei %.0f s Wanduhr. Das umfasst"
                 " Entpacken, SHA-Prüfung, Umschreiben, Builds und Schritte." % (total_cpu, total_cpu / 60, wall or 0))
        L.append("- Wiederholungen: %.1f s CPU in den Schritten" % rerun_cpu)
    L.append("- Plattform: %s %s %s, %s, %s Kerne" % (sm["platform"]["system"], sm["platform"]["release"], sm["platform"]["machine"],
                                                sm["platform"]["cpu_model"], sm["platform"]["cpu_count"]))
    tc = sm["toolchain"]
    L.append("- Toolchain:")
    L.append("  - Python %s" % tc["python"])
    L.append("  - " + ", ".join("%s %s" % (k, v) for k, v in tc["packages"].items() if v))
    L.append("  - node %s" % tc["node"])
    L.append("  - %s" % tc["rustc"])
    L.append("  - CXX %s: %s" % (tc["cxx"], " ".join(tc["cxx_version"][:1])))
    L.append("")
    L.append("## Builds")
    L.append("")
    L.append("| Punkt | Exit | CPU s |")
    L.append("|---|---|---|")
    for k, b in sorted(builds.items()):
        L.append("| %s | %s | %s |" % (k, b.get("exit"), b.get("cpu_s")))
    L.append("")
    L.append("## Schritte")
    L.append("")
    L.append("NEG_…-Schritte sind Negativkontrollen. Entweder ist es ein direkter Prüferaufruf, der scheitern muss (Soll-Exit")
    L.append("ungleich 0). Oder es ist ein Kontroll-Harness, der mit 0 endet, wenn alle seine Manipulationen abgelehnt wurden.")
    L.append("Pro Punkt lief mindestens eine dokumentierte Kontrolle.")
    L.append("")
    L.append("| Punkt | Schritt | Soll-Exit | Ist-Exit | fehlende Zeilen | CPU s | ok |")
    L.append("|---|---|---|---|---|---|---|")
    for it, v in sm["items"].items():
        for st in v["steps"]:
            L.append("| %s | %s | %s | %s | %d | %.1f | %s |" % (it, st["name"], st["expected_exit"], st["actual_exit"],
                                                            len(st["expect_lines_missing"]), st["cpu_s"], "ja" if st["ok"] else "**NEIN**"))
    L.append("")
    L.append("Die Logs aller Schritte liegen in `smoke_local/<punkt>/`, die Build-Logs in `smoke_local/<punkt>/build.log`,")
    L.append("das maschinenlesbare Ergebnis in `smoke_local/SMOKE_RESULT.json`.")
    L.append("")
    open(os.path.join(PKG, "SMOKE_LOCAL.md"), "w").write("\n".join(L))
    print("SMOKE_LOCAL.md written; all_as_expected", sm["summary"]["all_as_expected"])


if __name__ == "__main__":
    sys.exit(main())
