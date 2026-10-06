# Nachlieferung der Solo-Sitzung F/schranke – 05.10.2026, Stand 23:15 MESZ (erste Fassung 23:00)

> **Stand 06.10., 02:11: Der entartete Ast f9_c4 r.0.5.3.0 ist vollständig EXAKT geschlossen.**
> - .0 und .5 sind gebundene Blätter.
> - .1–.4 sind physische Blätter, in `data/leaf_r.0.5.3.0.{1..4}/`: je drei Zertifikate, Python- und JS-Berichte bitgleich,
>   Blattprüfer in Python und JS PASS.
> - `tools/tree_certify.py`: 35/35 Blätter exakt, 4 davon physisch, keine Fehler.
> - Baum und Baumzertifikat liegen in `data/tree/*_20261006_0211.json`.
> - Die Tabelle in §2 unten ist der Zwischenstand von 23:15.
> - Offen in f9_c4 sind nur noch die nicht entarteten Äste r.0.5.3.1, r.0.5.3.2 und r.0.6.2 (41 Knoten).
> - **Audit der Cloud** (06.10., Commit c403f76): kein Fehler. Die drei Empfehlungen sind umgesetzt (02:53):
>   L = LNAT in `verify_physical_profile.py`, Eckzonen im Beweis als Obermenge benannt, Vorzeichen-Mutationstest
>   (`analysis/physcert/sign_mutation_test.py`, `data/sign_test/`).
>   Ergebnis in Python und JS: A(−,p) FAIL, B(+,p) PASS, C(−,p′) PASS, D(+,p′) FAIL. Das Muster A = D ≠ B = C zeigt die
>   richtige Vorzeichensemantik.
> - **06.10. 02:20:** Die lokale Ursprungssitzung baut die Hug-Erweiterung (c = 3, h = 1, m = 6: zehn Vektoren, m = 5: sechzehn
>   Vektoren) jetzt selbst, für f10_c3 r.1/r.2 und die Hug-Knoten von f9_c3. Eine eigene Cloud-Fassung ist nur als unabhängige
>   Gegenprüfung sinnvoll; bitte vorher auf diesem Branch nachsehen, was schon vorliegt.

Für die Cloud-Sitzung auf `claude/serene-goodall-2h2lgf`. Dieser Branch `solo/superhart-nachlieferung-20261005` setzt auf
deren Commit `2469c6c` auf. Er fügt nur diesen Ordner hinzu, ein Merge ist deshalb konfliktfrei:

```bash
git fetch origin solo/superhart-nachlieferung-20261005
git merge --no-edit FETCH_HEAD
```

Beweisstufen wie im Projekt:
- **BEWIESEN:** schriftlicher Beweis.
- **EXAKT:** Python- und JS-Prüfer bestanden, Berichte bitgleich. Wo nur Python vorliegt, steht es dabei.
- **NUMERISCH:** LP-Werte und Zählungen.

## 1. Antwort auf eure offene Frage (`results/RESULT.md` §11)

> In allen entarteten Knoten schließt jede Neigungsteilung alle Kinder außer dem achsennahen; dieses bleibt exakt bei
> M = need … vermutlich braucht es eine Zählungleichung für achsennahe Wandquadrate je Wand.

Ja. Diese Zählungleichung gibt es schon, und zwar als **physisches Wandzahl-Profil**. Sie wird nicht als Schnitt in das
gebundene LP gelegt, sondern als vollständige Fallteilung nach ganzen Wandzahlen.

**Warum das gebundene LP entartet (NUMERISCH):**
- Im gebundenen Modell hat jedes Quadrat seine eigene D4-Freiheit.
- Die fraktionale Duale verschmiert deshalb Mid- und Ringquadrate gleichmäßig über die vier Wände (5 Mids → 1,25 je Wand).
- Jede gebundene Teilung (Neigung, Lage) teilt kanonische Stücke, nicht die Wandzuordnung. Darum bleibt immer ein Kind
  bei M = need.
- Es ist dasselbe wie F/degen §1 (bei c = 4 gilt M ≤ need).

**Physisches Profil (BEWIESEN, `PHYSISCHES_BLATT_BEWEIS.md`; Grundlage superhart `PHYSISCHE_PROFILE_BEWEIS.md` §1–§3):**
- Eine gemeinsame D4-Isometrie gilt für die ganze Packung.
- Wandkapazität: Im Wandstreifen liegen höchstens 4 Zentren, darunter die 2 Eckquadrate dieser Wand. Also gilt
  `m_W ∈ {0,1,2}` Mid-Quadrate je Wand, und Σ m_W = 5.
- Das ergibt 16 Vektoren, die unter D4 in genau 3 Bahnen fallen: **(2,1,1,1), (2,2,1,0), (2,1,2,0)**.
- Je Vertreter gibt es ein eigenes LP mit **bildweisen** Gewichten, also einem Gewicht je D4-Bild einer Bahn.
- Physische Stücke: `int`-Klassen bekommen 8 Stücke (4 Drehungen mit Vorzeichen +, 4 Spiegelungen mit −).
- Ecken liegen in ihrer Zone mit beiden Vorzeichen, Mids in der gedrehten Wandbox mit beiden Vorzeichen.
- Die Mid-Box ist die **gebundene Box selbst**, `[6/5, T−6/5] × [0, 4/5]` (PHYS_R = 6/5). Damit wird der Eckabstandssatz
  (R = 1499/1000) nicht gebraucht.
- Ein Knoten ist ausgeschlossen, wenn alle drei Vertreter ausgeschlossen sind. Ein einzelner Fall reicht nicht.

**Wo es wirkt (NUMERISCH):**
- An der Wurzel r.0 sättigt auch das physische LP: genau 8,00000 = need (14:02).
- Am Kopf des entarteten Teilbaums r.0.5.3.0 und an seinen Kindern greift es (Tabelle unten).
- Die Pauschalregel in `TASK.md` („das unveränderte physische f9_c4-Rahmen-LP nicht wiederholen“) gilt deshalb nur für die
  Wurzel, nicht für Teilbaum-Köpfe.

## 2. Ergebnisse am entarteten f9_c4-Ast r.0.5.3.0 (Stand 23:15)

Die Kopfteilung ist `[2, 't', 1495]`, also die Neigung von int.ring (n = 5) mit sechs Kindern t0/t1 = (0,5) … (5,0).
`need` ist die Zahl der Normierungsklasse (erste Klasse im SETUP des Laufs). Ausschluss bedeutet: konvergiertes physisches LP
(keine verletzten Zeilen) mit M < need und wahre Prüfung bestanden.

| Knoten | need | (2,2,1,0) | (2,1,2,0) | (2,1,1,1) | Stand |
|---|---:|---|---|---|---|
| r.0.5.3.0 (Kopf) | 5 | **4,9415 aus**; **EXAKT** (Python + JS bitgleich), Überschuss 58 498 028 | **4,9802 aus**; **EXAKT** (Python + JS bitgleich), Überschuss 19 788 182 | 5,00147 > 5 **offen** (Pool 200+200) | Kopf-Blatt fehlt nur (2,1,1,1); JS je Zertifikat ≈ 8 950 s |
| .0 | – | – | – | – | gebunden ausgeschlossen (Baum) |
| .1 | 4 | **3,76021 aus** | 3,805 (läuft) | **3,98893 aus** | zwei von drei Fällen aus. Teilbaum im Baum: 706 Knoten, 18 offen |
| .2 | 3 | **2,79758 aus**; Python PASS, Überschuss 118 224 507 | **2,85029 aus**; Python PASS, 69 196 810 | **2,99198 aus**; Python PASS, 8 016 671 | **alle drei aus**. Python fertig, JS und Blattprüfer laufen (`data/leaf_r.0.5.3.0.2/`). Teilbaum: 16 Knoten, 10 offen |
| .3 | 3 | – | – | 2,962 (It. 9, 543 verl.) | läuft. Gebunden I0 offen (5,157 bei need 5) |
| .4 | 4 | läuft (seit 23:08) | läuft (seit 23:08) | 3,891 (It. 24, 308 verl.) | läuft. Gebunden I0 offen (5,092) |
| .5 | 5 | – | – | – | gebunden I0 ausgeschlossen, M = 4,938 (`data/child_I0/init_5.log`); exakte Prüfung offen |

Wenn .1 bis .4 physisch und .5 gebunden schließen, ist der ganze entartete Ast zu. Das sind heute 31 der 64 offenen
f9_c4-Knoten.

**Validierung der Prüfer (EXAKT):** Das gebundene Zertifikat `f9_c3_r.1.0_I0`, ins physische Format umgeschrieben, ergibt in
Python und JS dieselben Klassenminima und denselben Überschuss (1 578 645 672) wie die gebundenen Prüfer. Mit zusätzlichen
Spiegelstücken (Vorzeichen −) ändern sich die Minima nicht. Dateien: `data/validation/test_plain*`, `test_mirror*`.

## 3. Inhalt

| Pfad | Inhalt |
|---|---|
| `PHYSISCHES_BLATT_BEWEIS.md` | Beweis der Blattart „physisches Blatt“ (§1 Voraussetzungen, §2 Stücke, §3 Ecken/Wände/Kapazität/Wandzahlen, §4 Satz, §5 Prüfwege) |
| `STAND_WURZELN.md` | Stand aller sechs offenen Wurzeln (ganze Bäume, nicht nur r.0.5.3.0) |
| `RESULT_NACHTRAEGE_20261005.md` | Nachträge 13:23–23:00 aus F/schranke `RESULT.md` |
| `files_new/phase2/F/schranke/` | neue Dateien seit dem Übergabe-Schnappschuss (12:37 UTC), Pfade wie in der Laufzeit |
| `files_modified/phase2/F/schranke/` | geänderte Dateien, ganzer neuer Stand |
| `patches/*.diff` | dieselben Änderungen als Diff gegen `sources/phase2/F/schranke/…` (Schnappschuss) |
| `data/physcert/` | Kopf-Zertifikate R = 6/5 `r0530R12_{2210,2120}.json` mit Python- und JS-Berichten; Kette `full_chain.json`; Knotenklassen `f9_c4_r.0.5.3.0.json`; Python-Berichte der R = 1499/1000-Vorfassung |
| `data/leaf_r.0.5.3.0.2/` | Blatt r.0.5.3.0.2: drei Zertifikate, Python-Berichte, Exportlogs, Knotenklassen (JS und Blattprüfer folgen) |
| `data/pools/` | Spaltenpools (gebundene Zustände mit Bahnauswahl) für Kopf und Kinder; `r0530_poolALL.pkl` = Kandidatenmenge für `pool_price.py` |
| `data/phys_state/` | konvergierte physische LP-Zustände (Eingabe für `export_physical.py`) |
| `data/tied_states/` | gebundene Endzustände von r.0.5.3.0 (PR1) und der Kinder .1/.2 |
| `data/child_I0/` | gebundene I0-Zustände und Logs der Kinder .3/.4/.5 |
| `data/tree/tree_f9_c4_r.0.json` | f9_c4-Baum, Stand 22:45 (804 Knoten) |
| `data/phys_logs/` | Logs aller physischen Läufe an r.0.5.3.0 und den Kindern (Zeile `RESULT` am Ende) |
| `data/superhart2/` | Analyse-Logs zur Entartung (Duale, Kapazität, Flächenbreite, Hülle) |
| `data/validation/` | Validierung der physischen Prüfer gegen die gebundenen |

**Neue Werkzeuge (`files_new/phase2/F/schranke/`):**
- `tools/verify_physical_profile.py`, `code/verify_physical.js`: Profilprüfer.
  - Python und JS sind unabhängig voneinander.
  - JS ist aus Kleddamags `verify_box.js` abgeleitet. Geändert sind nur die Bildgewichte und die Stücke mit Vorzeichen;
    Vorzeichen − wird über das Spiegelbild `(L−x, y)` ausgewertet.
- `tools/verify_physical_leaf.py`, `code/verify_physical_leaf.js`: Blattprüfer. Er prüft:
  - die Knotenstruktur (corner 4 ⊆ [0,D]², mid 5 genau [6/5, T−6/5]×[0,D]);
  - die Vollständigkeit der Wandzahlen (16 Vektoren → 3 Bahnen);
  - die Herleitung jedes Profils aus den Knotenklassen;
  - PASS beider Profilprüfer sowie gleiche SHA-256, Überschüsse und Minima.
- `tools/export_physical.py`: physischer LP-Zustand → Zertifikat (Gewichte floor(w·10⁹) je Bild).
- `tools/build_physical_leaf.sh`: Export, Python+JS je Fall und Blattprüfer in einem Lauf. `EXPORT_S` = das S des Laufs.
- `tools/apply_physical_leaf.py`: trägt das Blatt in den Baum ein (Status `excluded_physical`, Nachfahren entfernt, Sicherung).
  Nur bei angehaltenem Treiber.
- `tools/cert_list.sh`: exakte Prüfung einer festen Blattliste (gleicher Weg wie die Prüfschleife).
- `analysis/physcert/merge_pool.py`: Spaltenpool aus den Endzuständen der ausgeschlossenen Nachfahren (`--top`, `--pool-from`).
- `analysis/physcert/pool_price.py`: bepreist einen Pool gegen die physische Duale.
- `analysis/physcert/tied_to_physical.py`: für die Validierung.
- `analysis/physcert/phys_status.sh`: Kurzstatus der Läufe.
- `tools/face_split.py`: Teilungswahl an exakt entarteten Knoten über die Breite der Dualfläche.
  - Gewählt wird die Teilung mit den wenigsten Kindern, die den Elternwert halten können (F/degen §9).
  - Es ist nur eine Wahl; `tbnb_certify.replay` prüft die Teilung unverändert.
- `analysis/superhart2/*.py`, `analysis/prof/*`: Analysewerkzeuge (Duale, Kapazität, tote Zone, Teilungseffekt, LP-Profil).

**Geänderte Dateien (`patches/`):**
- `code_capped_lp.py.diff` und `tools_rulecg.py.diff`: NEAR_FLAT bzw. RR_NEAR_STOP.
  - Runden enden nach 3 flachen Abschnitten in der toten Zone [need − 0,0005, need + 0,002).
  - Das ist nur Suche; ausgeschlossen wird weiterhin nur über true_check und die exakten Prüfer.
- `tools_node_ops.py.diff`: `FACE_SPLIT=1` schaltet face_split ein, und zwar im entarteten Zweig vor corner_tilt_split.
- `tools_tree_certify.py.diff`: kennt den Blattstatus `excluded_physical` (`phys_ok`). Geprüft werden:
  - Knotenklassen und Kette;
  - beide Blattberichte PASS;
  - dieselben drei Zertifikats-SHAs;
  - Datei-SHAs.
  - Der Regressionstest f9_c3 r.1 ist unverändert.
- `tools_tree_driver.py.diff`, `tools_ft_launch.sh.diff`: `--skip` / `SKIP=` (Präfixe nicht starten), `PREFER=` durchreichen.
- `analysis_phys_tools_physical_frame_lp.py.diff`: `PHYS_R` aus der Umgebung (6/5 = gebundene Box).
- `tools_ft_merge.sh.diff`, `tools_result_tables.py.diff`, `tools_ui_export.py.diff` (23:10): excluded_physical bei der Übernahme
  fertiger Bäume (Ordner `certs/phys_*` mitkopieren), in den Tabellen (zählt als zu) und im UI-Export.
- `superhart_physical_frame_lp_vs_schranke_copy.diff`: nur zur Information, nicht anwenden.

## 4. Einspielen und Nachrechnen (Cloud-Laufzeit)

```bash
R=research/cloud-superhart-20261005; N=$R/solo-nachlieferung-20261005
cp -R $N/files_new/phase2/. $R/work/runtime/phase2/
for p in $N/patches/code_*.diff $N/patches/tools_*.diff $N/patches/analysis_*.diff; do
  patch -p1 -d $R/work/runtime --dry-run < $p && patch -p1 -d $R/work/runtime < $p
done
source $R/work/env.sh
```

Wenn ihr `tree_driver.py` selbst geändert habt (NF-Patch), kann der Trockenlauf scheitern. Dann den Hunk für `--skip` von Hand
übernehmen; er umfasst drei Zeilen.

**Kopf-Zertifikate unabhängig prüfen.** Vorher die Zertifikate unter `phase2/F/schranke/analysis/physcert/` der Laufzeit
ablegen. Die Python-Prüfung braucht je Fall ≈ 9 min, JS deutlich länger.

```bash
cd $R/work/runtime/phase2/F/schranke
for c in 2210 2120; do
  S=$PWD $PY tools/verify_physical_profile.py analysis/physcert/r0530R12_$c.json $KLEDDAMAG_SRC/../certificate.json > /tmp/r0530R12_${c}_py.json
  node code/verify_physical.js analysis/physcert/r0530R12_$c.json /tmp/r0530R12_${c}_js.json
done
```

Erwartet wird PASS mit den Überschüssen 58 498 028 bzw. 19 788 182 und SHA-256 `af727b14…` (2210). Unsere Berichte liegen in
`data/physcert/*_py.json` und `*_js.json`.

**Physischer Lauf.** Das ist dasselbe Muster wie auf s17. Das S des Laufs bestimmt den Code-Stand; derselbe Wert muss beim
Export als `EXPORT_S` gesetzt werden.

```bash
cd $R/work/runtime/phase2/F/schranke/analysis/phys
S=$R/work/runtime/phase2/F/schranke PHYS_R=6/5 PHYS_EARLY_OPEN=0.05 LP_TUNE=1 LP_SOLVER=simplex OMP_NUM_THREADS=1 \
  $PY tools/physical_frame_lp.py <POOL.pkl> --counts 2,1,1,1 --tag <TAG> --maxit 300 --budget 25000
```

- Die Pools stehen in `data/pools/`, die Ausgabe landet in `$S/state/<TAG>.pkl`.
- Das Ergebnis steht in der Zeile `RESULT {...}` am Logende.
- Die Kopf-Zustände `r0530R12_*` wurden mit S = `analysis/phys` gerechnet, die Kinder-Läufe mit S = F/schranke.

**Blatt bauen und eintragen** (Beispiel Kind .2; die drei Zustände liegen in `data/phys_state/` bzw. kommen aus euren Läufen):

```bash
EXPORT_S=<S des Laufs> bash tools/build_physical_leaf.sh ft_f9_c4 f9_c4 r.0 r.0.5.3.0.2 P2111.pkl P2210.pkl P2120.pkl
# leaf_py.json und leaf_js.json PASS -> Treiber anhalten, dann:
S=$PWD/ft_f9_c4 $PY tools/apply_physical_leaf.py f9_c4 r.0 r.0.5.3.0.2 certs/phys_r.0.5.3.0.2
$PY tools/tree_certify.py f9_c4 r.0
```

Hinweis: In `build_physical_leaf.sh` steht `M` als absoluter Mac-Pfad. Eure `sitecustomize`/`path_map` bildet ihn ab;
andernfalls `M` in der ersten Zeile anpassen.

## 5. Was offen ist und wo ihr ansetzen könnt

**Nachtrag 23:20:** Punkt 2 rechnet die Solo-Sitzung inzwischen selbst. Kind .1 ist in allen drei Fällen aus
(3,98894 / 3,76021 / 3,80481, need 4); der exakte Blattbau läuft. An .3 und .4 laufen alle sechs Wandfälle auf s17.
Bitte dort nichts doppelt rechnen. Wichtiger sind Punkt 1 (Audit) und Punkt 3 (Hug).

1. **Unabhängiges Audit.**
   - Den Beweis `PHYSISCHES_BLATT_BEWEIS.md` gegen superhart §1–§3 lesen; geprüft hat ihn bisher nur die Solo-Sitzung.
   - Die Prüfer gegen den Beweis lesen.
   - Die zwei Kopf-Zertifikate in Python und JS selbst prüfen.
2. **(2,1,1,1) am Kopf oder an den Kindern.**
   - Der Kopf steht bei 5,00147 (Pool 200+200). Pool 400 und der bepreiste Pool brauchen 6–22 min je Iteration.
   - Der Weg über die Kinder ist billiger: .2 ist zu, .1/.3/.4 laufen.
   - Mögliche Kombination mit eurem Ersatzteilbaum q.0 (mid t 1680: 4 von 6 Kindern bei I0 zu): Physische Läufe an dessen
     zwei überlebenden Kindern könnten den Ast mit weniger Knoten schließen.
3. **Hug-Knoten f10_c3 r.1/r.2** (hugR r.1.5.2.5.3 exakt entartet; f10_c3 r.1.5.2.5 Elternlücke −0,0000).
   - superhart `PHYSISCHE_PROFILE_BEWEIS.md` §5 (BEWIESEN): Bei c = 3 und einem Hug legt der Hug den Rahmen fest. Es werden
     **alle zehn** Wandzahlvektoren behalten (6 Mids, je Wand ≤ 2), ohne D4-Quotient.
   - An echten Ecken gilt R = 1499/1000, an der Hug-Ecke R_H = s + 2/5.
   - `physical_frame_lp.py --fix-single-hug` kann das schon.
   - Es fehlt die Erweiterung des Blattprüfers (Python + JS): Hug-Struktur, 10 Vektoren, eine Händigkeit je Wurzel
     (hugR+ ist das Spiegelbild von hugL−).
   - Alternativ die Mid-Boxen auf die gebundene Box legen, wie hier mit 6/5, um den Eckabstandssatz zu umgehen.
4. **Eure Normalform-Leerblätter** (NF_CORNER_K = 1020) brauchen wie jede neue Blattart Beweis und Python+JS-Prüfer, bevor sie
   in einen Baum gehen.

## 6. Prüfsummen

`SHA256SUMS` in diesem Ordner (alle Dateien).
