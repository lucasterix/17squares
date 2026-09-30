# M10-Paket: LP_TUNE (HiGHS-Einstellungen) und Runde-2-Regel für CG

Beide Patches sind gültigkeitsneutral. Sie ändern nur, wie schnell bzw. wie oft LPs gelöst werden. Über Ausschlüsse entscheiden weiter `true_check` und das exakte Zertifikat (`tbnb_certify --verify`), Prüfer und Zertifikatsformat bleiben unverändert. Basis ist euer CG-Stand ea119059: `capped_lp.py`, `interval_class_lp.py` und `tbnb_cg.py` sind bitgleich zu `F/cg/code`.

## 1. LP_TUNE (`lp_tune_cg.diff`, nur `capped_lp.py` und `interval_class_lp.py`)

Herkunft: Gurobi-Diagnose (grb-bench). Gurobi hat keinen einzelnen Parameter-Trick; sein Vorsprung kommt aus einer schnellen Kaltlösung, stabilen warmen Neulösungen in entarteten LPs und null Kosten für unveränderte LPs. Das bildet der Patch mit HiGHS nach. Gurobi wird nicht benutzt.

- Schalter `LP_TUNE`: Standard `1`. Mit `LP_TUNE=0` ist das Verhalten bitgleich zum alten, belegt an Knoten E und an 8 Produktions-CG-Knoten.
- Kaltlösung ohne Presolve (`presolve=off`).
  - **Keine Dualisierung:** `simplex_dualize_strategy=1` zusammen mit `presolve=off` liefert in HiGHS 1.15.1 an einem Knoten reproduzierbar „Not Set“ und Müllgewichte. Das wurde entfernt.
- Warme Neulösungen, ab der 2. Lösung eines LP-Objekts, ohne Kostenstörung (`dual_simplex_cost_perturbation_multiplier=0`).
- Unverändertes LP wird nicht neu gelöst. Voraussetzung: seit der letzten Lösung keine Zeile, Schranke, Marge oder Kappe geändert, und diese Lösung war Optimal.
- **Sicherheitsnetz warm:** eigenes, kumulatives Zeitlimit `LP_TUNE_WARM_TLIM` (Standard 120 s). Endet die Lösung nicht Optimal:
  - Logzeile `LP_TUNE fallback <Status>`,
  - Störung für dieses LP-Objekt dauerhaft zurück auf 1.0,
  - eine Neulösung ab der aktuellen Basis mit `LP_TLIM`, danach der bestehende IPM-Rückfall.
- **Sicherheitsnetz kalt:** Endet die Kaltlösung weder Optimal noch im Zeitlimit, gleiche Logzeile, Presolve zurück auf Standard und eine Neulösung. Das Ergebnis entspricht dann `LP_TUNE=0`.

**Messungen dieser Fassung (v2)** (NUMERISCH, Prozess-CPU unter Last, CG an wie in der Produktion; `LP_TUNE_RESULT_grb-bench.md` §8):
- **12 Knoten, darunter 8 Produktions-CG-Knoten: Knoten-CPU 1,22× (je Knoten 1,00–1,90×), CG-CPU 1,22×, Entscheidungen 12/12 gleich.**
- Ein Knoten ohne CG (E): 1,06×.
- Fallback-Zeilen: 0 in allen Läufen, auch kein IPM-Rückfall.
- Warum nicht mehr: In CG-Knoten ist das LP nur 32–53 % der CG-CPU. Der Rest sind Separation und true_check mit dem erweiterten Orbitsystem.

Die erste Fassung (§4) mit Dualisierung lag bei Knoten ohne CG höher (entartete c=4-Knoten 1,46–1,64×). Diese Zahlen gelten für v2 **nicht**.

Der größte Einzeleffekt bleibt in v2 erhalten, nämlich die warmen Lösungen ohne Störung. Allein damit fiel die LP-Zeit am tiefen entarteten f9_c4-Knoten D von 114 auf 24 CPU-s (4,7×).

**Überwachung nach der Übernahme:** `grep -c 'LP_TUNE fallback' log_tbnb_*.txt`. Einzelne Fälle sind harmlos, denn das Netz fängt sie ab. Häufen sie sich (etwa > 1 je 100 Knoten), bitte melden. Im Zweifel `LP_TUNE=0` setzen.

## 2. Runde-2-Regel für CG (`cg_r2_min.diff`, nur `tbnb_cg.py`, +12 Zeilen im Rundenkopf)

Herkunft: degen-norm. Eine zweite CG-Runde schließt knappe Fälle: f9_c3 `r.0.4.4.3.6.2.3.6.2.1.2.4.1.1.1` geht nach Runde 1 von +0,0045 auf 3,930, also excluded (186 CPU-s). An exakt entarteten Knoten ist sie wirkungslos (f7_c4 `r.0.6.4.2`: Runde 2 und 3 enden wieder bei 4,0000), ebenso bei größerer Restlücke (f10_c2: +0,045 → +0,032).

- `CG_R2_RULE=a`: Runde ≥ 2 entfällt, wenn die vorige Runde exakt entartet endet (|M − need| < `CG_R2_DEGTOL`, Standard 1e-6; `DEGEN_TOL` bleibt unberührt). Knappe echte Lücken wie −0,0005 oder +0,001 behalten ihre zweite Runde. Eintrag in `cg_hist`: `{step:'stop', reason:'degenerate'}`.
- `CG_R2_MAXGAP` (Standard leer = keine Grenze): Runde ≥ 2 nur, wenn M − need ≤ `CG_R2_MAXGAP`. Sonst `{step:'stop', reason:'gap'}`.
- Beide Schalter aus: bitgleich (gezeigt an f7_c4 `r.0.6.4.2` mit `CG_ROUNDS=2`: Ergebnisfelder, `cg_hist`, `lib/r.npy`, `lib/r.cg.json`, `rows/r.pkl`, LP-Log identisch).
- Selbsttests (NUMERISCH): Regel a an `r.0.6.4.2` stoppt nach Runde 1 (Lücke 3e-15), Teilung identisch, CG 68 statt 219–254 CPU-s. `MAXGAP=0.03` an f10_c2 `r.2.6.5.6.5.2.0.5.2.1.2` (+0,0448) stoppt, CG 154 statt 317 CPU-s.
- Einschränkung: je ein Fall pro Typ. Ob Lücken zwischen 0,011 und 0,03 in Runde 2 schließen, ist OFFEN.
- Hinweis: Mit `CG_ROUNDS=2` gilt in Runde 1 als Frühabbruch-Schwelle `CG_GAP` statt `EARLY_SPLIT` (so im bestehenden Code).

## 3. Empfohlene Einstellungen und Übernahme

1. Beim nächsten Neustart (Mac, s17, s17b) `lp_tune_cg.diff` und `cg_r2_min.diff` mit `patch -p1` in `steps/local` einspielen, oder die drei Dateien aus diesem Verzeichnis übernehmen. Prüfsummen stehen in `MANIFEST.sha256`; die Basis ist bitgleich zu eurem Stand ea119059.
2. Umgebung: `LP_TUNE=1` (Standard) und `CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03`, sonst wie bisher (`CG_GAP=0.12 CG_GAP_MIN=-0.01`; f10_c2 und f6_c4 per `env.sh` `CG_GAP=0.06`).
3. Die Workstation (f8) bei Gelegenheit ebenso.
4. f7_c4 bleibt angehalten, bis die Regel für die entarteten Ebenen steht.
5. Rückfall: `LP_TUNE=0` bzw. `CG_ROUNDS=1`, beide bitgleich zum jetzigen Verhalten.
