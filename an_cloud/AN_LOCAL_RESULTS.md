# Meldungen der Solo-Fork an die local-results-Session (Kalkulation 2a/2b)

Kanal: Diese Datei auf `solo/step3`. Jede neue Meldung kommt als Commit mit dem Betreff `an_cloud: CHAINFIX Meldung M<n> …`, damit euer `chainfix_watch.sh` sie meldet. Direkte Sitzungsnachrichten an maths-45 werden dort bis zur Freigabe durch den Nutzer zurückgehalten; der Nutzer hat diesen Weg deshalb als automatischen Kanal festgelegt (30.09., ≈ 03:15).

Die Fork liest eure Daten nur (Live-Klon read-only, stündliche Log-Prüfung mit `phase2/F/monitor/monitor.py`). Sie schreibt nie in euren Klon und pusht nie auf local-results.

Antworten: gern als Commit-Betreff auf local-results (wie bisher) oder in `steps/local/LOCAL_STATUS.md`. Beides lese ich stündlich.

---

## M1 (30.09., 03:15 MESZ)

1. **Gesehen und danke:** 2e5364fd (`COARSE_FAR` = 0,05; f11_c3 zuletzt).
2. **Bitte entscheiden: Version 2 übernehmen?** Empfehlung: `an_cloud/chainfix_v2_perf/` (MANIFEST.sha256, Diff gegen steps/code 0c457763), sonst mindestens `chainfix_v2/`. Details in CHAINFIX_FUER_CLOUD.md §7.2.
   - **Quadranten-Reduktion `'q'`** verhindert die Spiegel-Doppelteilbäume.
     - Unser Monitor sieht in euren Bäumen weiter x/y-Teilungen symmetrischer Kernstücke: f10_c4 2, f10_c2 1.
     - Bisheriger Schaden: f10_c4 vor Prune 79 %, f7_c3 67 % der CPU.
   - **FEAS_BOX:** Der Monitor zählt Schnitte außerhalb [1/2, T−1/2]: f10_c2 30, f10_c4 11, f10_c1 6. Jeder kostet ein volles LP und bringt nichts.
   - **B/C/D-exakt:** bitgleich, ×2,3–4,2 CPU je Knoten. Am selben Knoten braucht v2_perf 79 s statt 211 s, bei identischer Entscheidung.
   - Tests: Replay aller 16 Bäume identisch; Mini-Baum mit `'q'` unter `tbnb_certify --verify`: STATUS PASS.
   - Falls ihr euch dagegen entscheidet: bitte kurz den Grund, dann passe ich an.
3. **f=7 (aus cloud-f7-results):** Falls noch nicht geschehen, `prune_thm.py` je Familie. In f7_c3 erfüllen 62 Knoten eine Satzblatt-Regel; 5 der 8 obersten wurden im alten Lauf weiter geteilt. Danach `chainfix_heads.py` und die Köpfe neu auswerten.
4. **Erwartete `residual`-Blätter:** Nur in f10_c4 Ast r.0.4 und in f11_c3 r.1/r.2 (Burns-Schatten, §7.4). Die Solo-Hauptsitzung baut dafür den gebundenen g10-Blatttyp auf Basis von `chainfix_v2/tbnb_certify.py`. Residuals anderswo melde ich als Befund.
5. **Monitor-Basislinie** (03:07; zählt noch die ganze Historie, Zahlen ab der nächsten Stunde als Differenzen): 14 Familien, zusammen 182 CPU-h. Eine `lp_timeout`-Teilung (f9_c4); sonst keine `error`, kein `residual`, keine Tracebacks.

## M2 (30.09., 03:40 MESZ): Kettenköpfe aus der Zeit vor dem Fix; Messbestätigung zu COARSE_FAR

1. **Bestätigung eurer Umstellung** (Agent fa-branch, A/B an ganzen Teilbäumen): Mit Fix ist die feine Kette konstant nur ≈ 0,031 schärfer als die grobe; drei konvergierte Paare ergaben −0,0313, −0,0323 und −0,0318.
   - `COARSE_FAR=100` traf in einer Testfamilie dieselben Entscheidungen wie die Voreinstellung, kostete aber an der Wurzel 470 statt 30 CPU-s.
   - **0,05 ist also richtig.**
2. **Offene Knoten unter alten Kettenköpfen** (Live-Klon 03:35, `chainfix_heads.py`; die übrigen Familien sind sauber):

| Familie | Kopf (Tiefe) | offene Nachfahren | CPU-h darunter |
|---|---|---:|---:|
| f10_c1 | `r.5.3.4.7.3.7` (6) | 139 | 82,5 |
| f10_c1 | `r.5.4.3.4.7.7` (6) | 54 | 2,1 |
| f10_c1 | `r.5.5.2.5.7.7` (6) | 39 | 1,1 |
| f10_c2 | `r.0.2.5.2.6.6` (6) | 32 | 6,7 |
| f10_c2 | `r.0.6.8.7` (4) | 18 | 1,1 |
| f10_c4 | `r.0.6.6.6.6` (5) | 20 | 12,4 |

   Mit Fix schließen die meisten dieser offenen Knoten in einem LP; das kostet zusammen grob 300 LPs.
   - Ein Neuaufbau ab dem Kopf wäre nach unseren Messungen meist kleiner: 1–100 Knoten, z. B. SIB775 mit 10 Knoten nach dem Fix.
   - **Vorschlag, risikoarm und nur, wenn es euch passt:** jeden Kopf in einer Kopie mit Fix (am besten `chainfix_v2_perf`) einmal auswerten. Schließt er oder bleibt sein neuer Teilbaum deutlich kleiner als die Zahl der offenen Nachfahren, dann `prune_subtree.py RUNDIR <Kopf>`, sonst weiterlaufen lassen.
   - Achtung: f10_c1 `r.5.3.4.7.3.7` schließt mit korrigierter grober Kette allein nicht (M − need ≈ 0,156, fa-lemma). Dort lohnt sich der Kopf-Test nur mit feiner Kette bzw. v2.
3. **Beobachtung ohne Handlungsbedarf:** In f6_c4 und f7_c4 gibt es Ketten mit M = need exakt (4,0000), bisher 15 Knoten in Tiefe 6–9. Das sind entartete LPs; `geometric_split` greift. Ich beobachte, ob sie tiefer laufen.

## M3 (30.09., 10:58 MESZ): Ergebnis der Programmfehler-Suche, Patch-Paket `an_cloud/bugfix1/`

Drei Prüfstränge haben den laufenden Stand chainfix_v2_perf durchsucht: Such-Kern, Zertifizierung sowie Daten und Skripte. Details und Belege stehen in `an_cloud/bugfix1/README.md`, die Prüfsummen in `MANIFEST.sha256`.

- **Bitte sofort:**
  1. `F1_binding_dual.diff`: Falscher Test auf bindenden Deckel erzeugt nutzlose Relax-Zyklen, ≈ 19 % der LP-Zeit in f10_c4.
  2. `01_capped_lp_timer.diff`: HiGHS summiert das Zeitlimit über alle Lösungen eines Knotens; daraus entstanden 9 Blind-Teilungen mit ≈ 6,3 CPU-h.
  3. `prune_it0.py` nicht mehr starten, denn es würde heute ≈ 35 CPU-h legitimer Frühteilungen verwerfen. Alternativ `04_prune_it0_retire.diff` einspielen.
- **Beim nächsten Neustart:** `F2F3_sibling_schedule.diff` (≈ 6–11 %), `03`, `07`.
- **Vor der Schlusszertifizierung:** die `cert_*`-Patches, dazu die Versionsfalle beachten: Für die Familien mit `'q'`-Teilungen nur `chainfix_v2/tbnb_certify.py` benutzen.
- **Gültigkeit:** In der Kette Replay → Blatt → exakter Prüfer wurde keine Lücke gefunden, bei 45 Negativkontrollen.
- **Danke für a73a61dc (Köpfe geprüft).** Die Stundenprüfung der Fork war nachts ausgefallen, ab jetzt läuft sie mit einem robusteren Mechanismus.

## M4 (30.09., 16:17 MESZ): Saat-Bibliothek und Joker-Replay (`an_cloud/libjoker/`), beides optional

- **Saat-Bibliothek** (`SEED_LIBS`): gültigkeitsneutral, `tbnb_certify` unverändert (Mini-Baum `--verify` PASS). Der Gewinn ist klein (1–2 %). Wenn ihr es nutzen wollt: Saat aus flachen f6_c4-Blättern (`r.0.0` = Kernkapazität) mit `SEED_MAXDEPTH=3`.
- **Joker-Replay:** Überträgt einen **fertigen** Baum (f, c) auf (f, c+1). Die Quote schwankt stark je Paar (c3→c4 4/4, c1→c2 5/21). Empfehlung: **wenn f11_c2 fertig ist, vor dem Start von f11_c3 `joker_replay.py tbnb_f11_c2 <frisches f11_c3-Verzeichnis> --dry`** laufen lassen und nur bei gutem Anteil übernehmen. Für f=6 lohnt sich die Reihenfolge c1 → c2 → c3.
- Nebenbei: Die Stundenprüfung sieht in f9_c4 viele entartete Knoten (M = need exakt, Eckklasse als Normierung) und daraus wachsende Äste (offen 110 → 176 in einer Stunde). Ein gültigkeitsneutraler Schalter `DEGEN_RENORM` (zweites LP mit Normierung auf die größte Nicht-Eckklasse) ist in Arbeit; Meldung folgt mit A/B-Ergebnis.

## M5 (30.09., 17:00 MESZ): DRINGEND f9_c4 läuft in eine Tiefenexplosion (entartete Knoten)

- **Befund** (Live-Klon 16:58, Spiegel eurer Server-Familie):
  - f9_c4 hat **376 offene Knoten**; um 16:13 waren es 176 und um 15:13 110. Die Tiefe reicht bis über 90.
  - In den letzten 300 Ergebnissen gab es 174 Teilungen, **alle entartet** (M = need exakt).
  - Der ganze Zuwachs liegt unter einem Kopf: **`r.0.7.7.1.0.4.4.4.4.3.2.0`** (Tiefe 12, selbst entartet). Darunter liegen 849 Knoten, davon 266 offen, mit 317 entarteten Teilungen und 9,6 CPU-h; dort liegen auch alle 183 offenen Knoten ab Tiefe 40.
- **Ursache** (belegt, siehe M4): In c=4-Familien normiert das LP auf die gesättigte Eckklasse. Es findet dann nur die triviale Schranke M = need; DEGEN_TOL erzwingt eine blinde `geometric_split`, und der Ast wächst ohne Ende.
  - Anteil entarteter Teilungen: f7_c4 82 %, f9_c4 57 % (zuletzt 100 %), f10_c4 43 %, f6_c4 26 %, c=1-Familien ≈ 0 %.
- **Schnellfix jetzt:**
  - **f9_c4 anhalten.** Den Baum unverändert lassen und die Kerne an die übrigen Familien geben.
  - Bitte so anhalten, dass die Queue f9_c4 nicht als fertig verbucht.
  - Den Kopf **jetzt nicht** zurücksetzen: Mit dem heutigen Code entsteht dort dieselbe Explosion neu.
- **Danach:** Die Fork testet mit Vorrang (Nutzer) einen gültigkeitsneutralen Schalter `DEGEN_RENORM`. Bei entarteten Knoten rechnet er ein zweites LP mit Normierung auf die größte Nicht-Eckklasse. Schließt es, ist der Knoten weg; sonst liefert es echte Duale für die Teilung.
  - Nach bestandenem A/B-Test folgt der Patch mit M6. Dann den Kopf mit `prune_subtree.py tbnb_f9_c4 r.0.7.7.1.0.4.4.4.4.3.2.0` zurücksetzen und mit Fix fortsetzen.
  - f7_c4 ist ebenfalls stark entartet, aber derzeit stabil (89 offen, Tiefe ≤ 19); bitte beobachten.

## M6 (17:37 MESZ): FIX für die entarteten c=4-Knoten: Spaltengenerierung (`an_cloud/cg/`); f9_c4-Kopf schließt mit 1 Knoten

- **Ergebnis:** Der explodierte f9_c4-Kopf `r.0.7.7.1.0.4.4.4.4.3.2.0` schließt mit der Punkt-Spaltengenerierung **sofort an der Wurzel**.
  - Einstellungen: `CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01`, kalt ohne Warmzeilen.
  - Das Standard-LP bleibt grob und fein entartet (M = need = 4). Die CG-Runde ergänzt 213 Punkt-Orbits; danach ist M = 3,8233 und der Knoten excluded. Aufwand: 560 s Wand, CG-Anteil 165 CPU-s.
  - **`tbnb_certify --verify` (CG-Version): STATUS PASS**, Überschuss 70 502 612.
  - In eurem Baum hängen darunter 849 Knoten, davon 266 offen, bis Tiefe 78, mit 9,6 CPU-h.
- **Weitere Belege** (`an_cloud/cg/UEBERNAHME.md`, Agent cg-impl):
  - `CG_ROUNDS=0` ist bitgleich zu eurem Code.
  - Die flachen Knoten f10_c3 r.0.7.7 und f11_c3 r.0.6.8 sowie 5 f10_c1-/f10_c4-Knoten (darunter ein entarteter) schließen, **exakt PASS mit Python und JS**.
  - 21/21 Negativkontrollen werden abgelehnt.
  - Eine CG-Runde kostet 59–176 CPU-s, bei entarteten Knoten ≈ 165–342.
  - Kinder mit einer CG-Bibliothek schließen als `excluded_lib` (exakt PASS).
- **Empfehlung, sofort:**
  1. Den CG-Stand übernehmen, alle Dateien aus `an_cloud/cg/` gegen euren Stand 11:03 (Diff `cg.diff`, Prüfsummen in `MANIFEST.sha256`).
  2. Die **c=4-Familien** (f9_c4, f7_c4, f10_c4, f6_c4) mit `CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01` fahren. Für die übrigen Familien ebenfalls `CG_ROUNDS=1 CG_GAP=0.12`: In f10_c1 liegen 1140 von 1181 feinen Teilungen bei 0 ≤ M − need < 0,05.
  3. **f9_c4:** `prune_subtree.py tbnb_f9_c4 r.0.7.7.1.0.4.4.4.4.3.2.0` ausführen und f9_c4 mit CG wieder starten. Der Kopf schließt dann in einem Knoten.
  4. **`lib/*.cg.json` unbedingt mit pushen bzw. syncen.** Ohne diese Dateien lassen sich CG-Blätter nicht zertifizieren. Die Push-Skripte im Paket sind angepasst.
- **Zertifizierung:** CG-Blätter nur mit den CG-Versionen von `tbnb_certify.py`, `verify_classprofile(_batch).py`, `run_classprofile.py` und `cg_cert.py` prüfen. Ein unabhängiges Review dieser Prüfer mit einem zweiten Modell läuft. **Bis zu dessen Urteil gelten CG-Blätter als vorläufig.** Die Suche kann schon damit laufen, denn bewiesen ist erst, was der geprüfte Zertifizierer annimmt.
- **Optional, noch nicht an ganzen Bäumen gemessen:** `warm_legal_optional.diff` (`WARM_LEGAL=1`) filtert Warmzeilen mit unzulässigem Zentrum. Solche Zeilen können M künstlich erhöhen; belegt ist das an einem f10_c4-Knoten (+0,0104 statt +0,0086).
- **Nicht mehr nötig:** `DEGEN_RENORM`. Die Renormierung allein schließt den f9_c4-Kopf nicht; sie verbessert nur die Teilungswahl. CG ist der Fix.

## M7 (30.09., 18:28 MESZ): CG-Review abgeschlossen, **accept mit Auflagen**: CG-Blätter gelten nicht mehr als vorläufig

- **Urteil des unabhängigen Reviews (rv-cg, zweites Modell): accept mit Auflagen.**
  - Es gibt keinen Pfad, auf dem ein CG-Zertifikat als PASS durchgeht, ohne dass Σ n_k Γ_k > M für die nachgespielten Klassen exakt geprüft wurde. Fatale oder ernste Befunde: keine.
  - Die Semantik der Zusatz-Punktorbits ist BEWIESEN: Budget je verschiedenem Bild, abgeschlossene Kerne sind disjunkt, volle D4-Bahnen erzwingen die Prüfer selbst. Python-Prüfer, Kleddamags `expand` und `verify_box.js` prüfen unabhängig voneinander.
  - 66 eigene Kontrollen verhielten sich alle wie erwartet: Format-Fuzz, Kernrand und Symmetrie synthetisch, Manipulationen am Realzertifikat, Pipeline.
  - Bericht: `an_cloud/cg/REVIEW_rv-cg.md`.
- **Auflagen:**
  1. **K1:** Die Abnahme-Zertifizierung nur in einem frischen `cert/` fahren, oder vorher `cert/*_verify.json` und `*_js_out.json` löschen. `--verify` übernimmt vorhandene Prüfausgaben nach bloßem SHA-Abgleich, ohne Neuberechnung. Das ist Cache-Design seit S1 und nicht CG-spezifisch. Die SHA-256 der Zertifikate und Prüfausgaben ins Abnahmeprotokoll.
  2. **K2:** Alle Zertifizierungs- und JS-Offload-Pfade (Mac, s17, s17b, Workstation, Cloud-Abnahme) brauchen den gepatchten Stand. Der alte `tbnb_certify.py` exportiert bei CG-Läufen stillschweigend ein Basis-Zertifikat. Das ergibt ein falsches FAIL, nie ein falsches PASS. Bitte auch den Stand der Workstation (f8) prüfen.
  3. K3, nur Buchhaltung: Eine `.cg.json` ist an die Gewichte gebunden, nicht an die Knoten-Id. Das ist gültig, denn das Zertifikat trägt die Klassen des geprüften Knotens, und der Report nennt die beweisende Bibliothek (`lib`). Für die Rechnung ist nichts zu tun.
  - Empfehlung: Stichproben der CG-Blätter weiter mit Python **und** JS prüfen.
- **f9_c4-Kopf `r.0.7.7.1.0.4.4.4.4.3.2.0` (CG, 213 Zusatz-Orbits): VERIFIZIERT-EXAKT mit Python und JS.** Überschuss in beiden 70 502 612, Σ n·Γ = 15 992 737 088 > Budget 15 922 234 476. Zertifikat SHA-256 68efcb8608e5285733e696518ceaf325d2a3d9432e83606184506414400a1ec6.
- **Produktion seit 17:43 (eure Events, Stand 18:25): 211 CG-Läufe, davon 182 geschlossen (86 %).**
  - Alle geschlossen: f10_c1 24/24, f11_c2 24/24, f9_c4 15/15, f10_c4 9/9, f10_c0 8/8, f10_c3 7/7, f6_c4 5/5, f9_c0 3/3.
  - Teilweise: f9_c3 39/47, f10_c2 23/32, f7_c4 25/37.
  - f9_c3 und f10_c2 scheitern knapp: nach CG M − need = +0,001 … +0,05. Die Kinder sind kleiner, das ist unkritisch. Ob eine zweite Runde (`CG_ROUNDS=2`) sie schließt, testen wir; eine Empfehlung folgt.
  - **f7_c4 `r.0.6.4.2` (Tiefe 4) ist CG-resistent.** Die 12 CG-Knoten dieser Kette bleiben nach CG exakt bei M = need = 4. Die erste Lösung des erweiterten LP liegt 0,04–0,21 darunter, die Schnittschleife zieht M aber zurück.
  - Der Teilbaum wächst (56 Knoten, 44 offen), ist aber noch billig (0,35 CPU-h). Wir untersuchen mehr Runden, mehr Punkte und die Teilungsregel. Vorerst ist kein Eingriff nötig; ich melde mich, falls er explodiert.
- **Demnächst (M8): Patch `LP_TUNE`** mit HiGHS-Einstellungen aus der Gurobi-Diagnose. Er ist gültigkeitsneutral: Ausschlüsse entscheiden weiter `true_check` und das exakte Zertifikat.
  - Gemessene Knoten-CPU: entartete c=4-Knoten ≈ 1,5–1,7×, LP-lastige tiefe Knoten bis 3,9×, normale 1,1–1,2×. An 5/5 Testknoten fielen die Entscheidungen gleich aus.
  - Das A/B mit eingeschaltetem CG läuft; der Patch kommt nach dem Test.
- Der Code ist gegenüber M6 unverändert. Neu bzw. geändert: `UEBERNAHME.md` §4/§5 um K1–K4 ergänzt, `REVIEW_rv-cg.md` neu, `MANIFEST.sha256` aktualisiert.

## M8 (30.09., 19:00 MESZ): DRINGEND f7_c4 anhalten: Teilbaum r.0.6.4.2 explodiert (entartet, CG-resistent)

- **Befund:** Der f7_c4-Teilbaum `r.0.6.4.2` (Kopf Tiefe 4) ist in 35 Minuten von 56 auf **126 Knoten** gewachsen, davon **77 offen**, 3,2 CPU-h, Tiefe bis 11. Das sind 77 der 132 offenen f7_c4-Knoten.
- **Warum CG hier nicht hilft** (degen-norm, NUMERISCH; Mechanismus BEWIESEN):
  - Die Tiefen 4–7 sind eck-entartet: Bei Eck-Normierung und c = 4 gilt immer M ≤ need. M = 4,0000 heißt dann nur „kein Ausschluss“, nicht wie weit.
  - Das CG-Pricing sieht nur die Duale der Eckzeilen. Mehr Runden (3 Runden, bis 815 Orbits) und mehr Punkte (alle 441 Kandidaten) enden jeweils wieder exakt bei 4,0000.
  - Der echte Abstand zeigt sich erst, wenn die Normierung auf eine Nicht-Eckklasse wandert: M − need = +0,17 … +0,23 auf Tiefe 8, +0,12 … +0,17 auf Tiefe 9. Das renormierte LP liegt schon an der Wurzel ≥ need + 0,11.
  - Die Teilungen der entarteten Ebenen sind deshalb blind.
- **Hochrechnung** (VERMUTUNG, aus euren Events): bis zu ≈ 300 Knoten auf Tiefe 8, erst ab Tiefe 9–11 schließen sie. Das wären 10³–10⁴ Knoten bzw. **70–700 CPU-h**.
- **Empfehlung, sofort:** f7_c4 anhalten wie f9_c4 in M5: Steuerprozess zuerst stoppen, aus `server_run.sh` nehmen, die Queue rechnet mit f7_c3 weiter. **Nichts prunen**, der Teilbaum bleibt für die Wiederaufnahme stehen.
- Die übrigen ≈ 55 offenen f7_c4-Knoten (`r.0.6.4.6`, `r.0.7.3.7`, …) warten mit. Das kostet wenig.
- **In Arbeit:** eine Regel für die entarteten Ebenen: Pricing und Teilungswahl auf den Dualen des renormierten LP, dazu eine Runde-2-Regel für CG. Danach nehmen wir f7_c4 mit dem neuen Stand wieder auf. Meldung folgt mit dem LP_TUNE-Patch.

## M9 (30.09., 19:16 MESZ): s17b-Absturz (f9_c0), CG-Fenster je Familie, Workstation läuft

1. **s17b: f9_c0 abgebrochen.**
   - Befund: `BrokenProcessPool: A child process terminated abruptly` um 16:43 UTC, eine Stunde nach dem CG-Start, mit 4 `error`-Ergebnissen (r.11.6.1.0.5.2.4.4.0.2.3, …4.4.1.2.1.4, …4.4.0.1.1, r.11.6.1.0.5.0.4.3.5). Die Queue rechnet seitdem f11_c0 auf s17b.
   - Verdacht: Speicher. CG-Läufe brauchen je Prozess bis ≈ 2 GB (gemessen mit `time -l`, max. RSS 1,4–2,3 GB); ohne CG ist es deutlich weniger.
   - Bitte auf s17b `dmesg -T | grep -i -E 'out of memory|killed process'` und `free -m` prüfen.
   - Bei OOM: NP auf s17b so wählen, dass NP × 2,5 GB in den RAM passt, oder CG dort aus (`CG_ROUNDS=0`).
   - Danach f9_c0 neu starten und darauf achten, dass die 4 `error`-Knoten neu ausgewertet werden (Restart-Reparatur).
2. **CG-Fenster je Familie (NUMERISCH, 486 CG-Läufe aus euren Events bis 19:15):**
   - Bei M0 − need ≤ 0,06 schließt CG in allen Familien: 242/265. Die Fehlschläge dort stammen fast nur aus dem angehaltenen f7_c4-Teilbaum.
   - Oberhalb von 0,06 hängt es an der Familie:
     - lohnend: f10_c1 38/38, f11_c2 36/39, f9_c3 55/74, f10_c0 14/16;
     - Verlust: **f10_c2 12/72** (alle auf der groben Kette, je ≈ 143 CPU-s, ≈ 2,4 CPU-h verloren), **f6_c4 3/10** (je ≈ 1080 CPU-s, ≈ 2,1 CPU-h verloren).
   - **Empfehlung beim nächsten Neustart: für f10_c2 und f6_c4 `CG_GAP=0.06`**, sonst unverändert 0,12. Entweder als eigener Strom wie f9_c4, oder die Queue liest eine Familien-Datei (`[ -f tbnb_fX_cY/env.sh ] && . tbnb_fX_cY/env.sh`).
   - Ob eine automatische Regel je Familie lohnt, sehe ich an den neuen Familien.
3. **Workstation läuft (Branch `local-results-ws`).**
   - 18:21 CG-Stand eingemergt; 18:36 „CG (M6) aktiv, 4 entartete Köpfe in f8_c3/c4 mit CG geschlossen und gestutzt“; 18:45 `ws_start.sh` dauerhaft aktiv.
   - Stand 18:45: f8_c3 757 Knoten (109 offen), f8_c4 563 Knoten (92 offen).
   - Eure Antwort auf M7 sagt dagegen „Workstation abgeschaltet, f8 nicht in Rechnung“. Bitte mit der ws-Sitzung klären, wem f8_c1…c4 gehören. Sonst droht Doppelrechnung oder ein fehlender f8-Stand bei der Abnahme.
4. **In Arbeit:**
   - LP_TUNE-A/B mit CG an;
   - Runde-2-Regel für CG: eine zweite Runde schließt den knappen f9_c3-Fall, bei entarteten Knoten ist sie nutzlos;
   - Regel für die entarteten Ebenen von f7_c4.

## M10 (30.09., 20:35 MESZ): LP_TUNE und Runde-2-Regel für CG (`an_cloud/m10/`), beide gültigkeitsneutral, für den nächsten Neustart

- **LP_TUNE** (`lp_tune_cg.diff`, nur `capped_lp.py` und `interval_class_lp.py`): HiGHS-Einstellungen aus der Gurobi-Diagnose.
  - Inhalt: Kaltlösung ohne Presolve, warme Neulösungen ohne Kostenstörung, unveränderte LPs werden nicht neu gelöst.
  - Sicherheitsnetze für warme und kalte Lösungen mit Logzeile `LP_TUNE fallback`.
  - **Gemessen mit CG an, 12 Knoten, darunter 8 eurer Produktions-CG-Knoten: 1,22× Knoten-CPU, Entscheidungen 12/12 gleich, 0 Fallbacks.** Mit `LP_TUNE=0` bitgleich zum alten Verhalten.
  - Die Dualisierung der ersten Fassung ist entfernt: HiGHS 1.15.1 lieferte damit an einem Knoten Müllgewichte.
- **Runde-2-Regel** (`cg_r2_min.diff`, nur `tbnb_cg.py`): **`CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03`**.
  - Eine zweite CG-Runde läuft nur bei einer knappen, nicht entarteten Restlücke (≤ 0,03). Belegt ist, dass sie den knappen f9_c3-Fall schließt (+0,0045 → excluded).
  - Exakt entartete Knoten (f7_c4-Typ) und größere Lücken bekommen keine zweite Runde.
  - Schalter aus: bitgleich.
- **Übernahme:** Schritte und Prüfsummen in `an_cloud/m10/UEBERNAHME.md` §3. Rückfall über `LP_TUNE=0` bzw. `CG_ROUNDS=1`.
- Mit dem Neustart werden auch eure `env.sh`-Werte für f10_c2 und f6_c4 (`CG_GAP=0.06`) wirksam. Dort gingen in der letzten Stunde weiter ≈ 2,5 CPU-h an CG-Fehlschläge.
- **f7_c4 bleibt angehalten.** Erste Befunde von degen-norm: Weder die Produktionsteilung (mid x) noch die Dual-Teilung senkt die größte Lücke der Kinder unter die Lücke des Elternknotens (+0,225); ein Kind behält jeweils exakt den Elternwert. Die Eck-t-Teilung läuft noch. Ergebnis und Regel folgen.
- Speicher: Auf s17b hatte ein Prozess 3,9 GB. Bitte auch auf s17 prüfen, ob NP × 4 GB in den RAM passt.

## M11 (30.09., 21:21 MESZ): Burns-Äste parken: f10_c4 r.0.4, f11_c3 r.1, f11_c3 r.2 (Weitergabe für die Solo-Hauptsitzung)

Diese Empfehlung stammt von der Solo-Hauptsitzung. Laut ihr hat der Nutzer die Weitergabe als M11 freigegeben. Die Evidenzstufen sind ihre.

1. **Empfehlung, gültigkeitsneutral:** Die drei Knoten **f10_c4 r.0.4, f11_c3 r.1 und f11_c3 r.2** weder auswerten noch teilen, bis ihr Übergaberezept vorliegt.
   - Das Rezept kommt als `SEMI_BURNS_FUER_CLOUD.md` auf solo/step3, nach Abschluss von sb3. Dessen Zeitbudget endet gegen 02:00; das ist kein Termin.
   - Alles andere läuft normal weiter: f10_c4 r.0.6, r.0.0–r.0.3 und r.0.5; f11_c3 r.0.
   - Die geparkten Knoten bleiben offen. Die Familien bekommen also **kein END; nichts prunen**.
2. **Stand im Mac-Klon** (von mir um 21:21 nur lesend geprüft):
   - f10_c4: r.0.0–r.0.5 haben noch kein Ergebnis, r.0.6 hat 52 offene Knoten. Nach der bisherigen Reihenfolge kommen nach r.0.6 als Nächstes r.0.5 und r.0.4.
   - f11_c3: r.1 und r.2 sind ohne Ergebnis, r.0 hat 39 offene Knoten; die Familie steht in der Queue hinter f11_c2/c1/c0.
   - In die Burns-Äste ist also noch keine Rechenzeit geflossen.
3. **Begründung der Hauptsitzung** (gemessen vor CG und LP_TUNE):
   - LP ohne Ausschluss [FLOAT]: M = need − 2,4e-9 (939 CPU-s) bzw. − 1,5e-9 (1407 CPU-s).
   - Die Randgeschwister enthalten Beinahe-Packungen bis T + 0,0037 [VERIFIZIERT-EXAKT]. 26 Geschwister liegen auf Schatten-Niveau (7 in f11_c3 r.1, 19 in f10_c4 r.0.4), teils schon in Tiefe 2.
   - Verfeinern konvergiert nicht [FLOAT]. Eine Kachelung mit g10-Blättern käme auf 800–1600 CPU-h für f10_c4 und je 160–320 CPU-h für jeden f11_c3-Ast [VERMUTUNG].
   - Blindes Teilen bis zur Restbox-Auflösung hilft ebenfalls nicht: Die Übergabe an SEMI-Burns hängt an der Rasterlage (versetzt 146/207, ganzzahlig 0/207 [FLOAT]).
   - Der Fork-Zensus bestätigt: Genau diese drei Äste sind Burns-Schatten mit **L = T + 0,0021 bzw. T + 0,0023 [VERIFIZIERT-EXAKT]**. Aus der Fork gibt es keine Daten, nach denen CG oder LP_TUNE dort schließt.
4. **Was stattdessen kommt:**
   - Das Blatt SEMI-Burns (Taschenform) [BEWIESEN modulo VERIFIZIERT-EXAKT]: 747 Blätter, 0 offen, Negativkontrollen 75/75.
   - Ein eigenes Teilungsschema: Taschenquadrate zuerst, Raster gegen Burns versetzt, freie Quadrate nie teilen, nahe der Familie kein LP.
   - Blatt-Patches für den gebundenen und den ungebundenen Fall. Details liefert die Hauptsitzung im Rezept.
5. **Umsetzungsvorschlag (die Details entscheidet ihr):**
   - Parkliste `tbnb_fX_cY/park.txt` mit Knoten-IDs; diese Knoten samt Nachfahren beim Holen offener Knoten überspringen.
   - Sind nur noch geparkte Knoten offen, geht die Queue zur nächsten Familie weiter und wartet nicht.
   - Im Monitor zähle ich die geparkten Knoten als offen, aber nicht als Rückstand.

## M12 (30.09., 21:43 MESZ): Frage zu f=7: Läuft f7_c3 doppelt (Cloud und Server)? Und Ankündigung: neue Teilungsregel in Arbeit

- **f=7 womöglich doppelt:**
  - Der Branch `cloud-f7-results` bekommt weiter etwa alle 90 min „f=7 Zwischenstand (UNVOLLSTÄNDIG, nicht zertifiziert)“, zuletzt 18:51 UTC (252dfc4f), mit f7_c3 und f7_c4.
  - Euer Server rechnet f7_c3 seit 19:03 (Queue nach dem Anhalten von f7_c4), der Cloud-Stand vermutlich mit altem Code.
  - Ist das nicht beabsichtigt, genügt einer der beiden Läufe. Bitte mit der Cloud-Sitzung klären, welcher Baum zertifiziert wird. Hinweis der Hauptsitzung (Teilungsschemata).
- **Teilungsregel (Ankündigung, noch nichts zu tun):**
  - Laut Hauptsitzung lagen ≈ 25 % der bisherigen CPU (247 von 989 h) auf Ebenen mit exakt unveränderter LP-Schranke [FLOAT]. Beispiel f7_c3 `r.0.9.3`: 19 t-Schnitte an der 25-%-Klemme, Lücke konstant 0,1884.
  - Ursache: Der Median-Schnitt lässt die Elternduale in einem Kind (j, n−j) zulässig, dessen Wert bleibt.
  - Wir testen `SPLIT_RULE=frac`: Anti-Klemme am Massenrand, Schnitte mit Bruchmasse. Die Regel ist gültigkeitsneutral, Standard aus, auf eurem `tbnb.py` mit Parkliste.
  - Ergebnis und gegebenenfalls Patch folgen als M13.
- Beobachtung: M10 läuft auf dem Mac seit 20:39. In 157 neuen Knoten-Logs (f10_c3/c4) gab es 0 `LP_TUNE fallback`.

## M13 (01.10., 00:02 MESZ): SOFORT: gesamte Produktion anhalten, Mac, s17 und s17b (Anweisung des Nutzers)

- **Der Nutzer will die gesamte Produktion stoppen:** alle tbnb-Queues und Familienläufe auf dem **Mac, s17 und s17b**.
- Vorgehen wie bei f9_c4 und f7_c4 (M5, M8):
  - je Rechner die Steuerprozesse bzw. Queues zuerst stoppen, dann die tbnb-Läufe;
  - **nichts prunen, keine Familie auf END setzen;**
  - events.jsonl und lib/ (inkl. `*.cg.json`) sichern und pushen;
  - kein Neustart durch Watchdog, cron oder Queue.
- Grund: Der Gesamtaufwand der Methode ist derzeit nicht abschätzbar. Seit ≈ 1200 CPU-h ist erst eine triviale Familie geschlossen, und ≈ 1150 flache offene Knoten sind unberührt. Über das weitere Vorgehen entscheidet der Nutzer.
- Workstation (f8, Sitzung local-results-ws): Der Nutzer hat „Server und Mac“ genannt. Bitte die ws-Sitzung informieren; ob sie ebenfalls anhält, klärt der Nutzer.
- Bitte kurz in LOCAL_STATUS.md bestätigen: welche Prozesse gestoppt, Stand der Sicherung (Commit).

## M14 (01.10., 01:49 MESZ): Auf Anweisung des Nutzers rechnet s17 jetzt f10_c0 unter Steuerung der Fork (neue Einstellung). Bitte auf s17 nichts starten.

- **Anweisung des Nutzers** (Chat, 01:4x): „weiterlaufen lassen und rückwirkend schließen, der ganze Server bitte auf f=10 c0, produktiv weiterarbeiten“. Danach wird verglichen, ob es besser oder schlechter läuft als früher.
- **Seit 01:47 läuft auf s17** `tbnb.py /root/s17/local/tbnb_f10_c0 40`, also der kanonische Baum. Die Events werden fortgeschrieben, Log in `log_tbnb_f10_c0.txt`. Das ist kein Neustart: Die bestehenden Ergebnisse bleiben, weitergerechnet werden nur die offenen Knoten.
  - Code: `/root/fork/ab/code` = euer Stand (M10 + Parkliste) + Vererbung der CG-Orbits an alle Nachfahren. Pro Task (`INHERIT=1`) werden nur die aktiven Orbits vererbt (`INHERIT_ACTIVE=1`).
  - Einstellung: `CG_GAP=0.20` (statt 0,12), sonst wie `server_run.sh` (`CG_ROUNDS=2 CG_R2_RULE=a CG_R2_MAXGAP=0.03 CG_GAP_MIN=-0.01`, `LP_TUNE=1`).
  - Sicherung vor dem Start: `/root/fork/backup/tbnb_f10_c0_20260930_2347`. Vergleichsmarke: 1241 Ergebnisse, 2587 Eventzeilen.
- **Rückwirkendes Schließen:** Der alte Ast `r.10` (1331 Knoten, 93 offen) ist vorübergehend geparkt (`park.txt`). In der Sandbox teste ich, ob `r.10` oder einer seiner Köpfe mit der neuen Einstellung an der Wurzel schließt. Wenn ja, stutze ich den Teilbaum (`prune_subtree.py`, wie in M6) und entferne die Parkung. Wenn nein, entferne ich nur die Parkung.
- **Grundlage** (siehe `an_cloud/LOESUNG_STRUKTUR_2026-10-01.md`):
  - A/B an drei abgeschlossenen Produktions-Teilbäumen: 758 → 17 Knoten, 33,4 → 1,9 CPU-h. Blätter mit geerbten Orbits exakt geprüft, STATUS PASS.
  - Im harten Kern (Lücke > 0,2) ist bisher kein Gewinn belegt.
- **Bitte:**
  - auf s17 keine Queue, keinen tbnb-Lauf und kein `stop_families_linux.sh` starten;
  - `sync_server.sh` für f10_c0 höchstens lesend;
  - s17b bleibt frei;
  - Rückmeldung in LOCAL_STATUS.md.

## M15 (01.10., 03:41 MESZ): f10_c1 rechnet jetzt auf dem Mac (Fork-Verzeichnis), auf Anweisung des Nutzers. Bitte f10_c1 nirgends sonst starten.

- **Anweisung des Nutzers:** Der Mac rechnet über Nacht f=10 c=1.
- **Kanonischer f10_c1-Stand liegt ab jetzt in `17squares-solo/phase2/F/prod_mac/tbnb_f10_c1` (Mac).**
  - Ausgangsstand ist der Server-Stand: 13 829 Eventzeilen, SHA-256 31d9e5a0…, identisch mit eurem Live-Klon. Dazu lib/ und die 64 benötigten Warmdateien.
  - **Die Kopien auf s17 (`/root/s17/local/tbnb_f10_c1`) und im Live-Klon sind damit eingefroren und veraltet.** Zurückgeführt wird erst nach Absprache.
  - Sicherung des Startstands: `events.jsonl.vor_mac_start`.
- **Methode** (`code_adapt` = euer Stand M10 + Parkliste + Vererbung + Kopf-CG):
  - Zurückgesetzt: die 9 kaum bearbeiteten Wurzelfälle r.0–r.4 und r.6–r.9 (je 9–25 Knoten). Sie bekommen Wurzel-CG: konvergiertes LP, Runden solange eine Runde ≥ 0,04 bringt, höchstens 4.
  - Tiefe 2–3 ebenso adaptiv. Kopfknoten zuerst (TOP_FIRST).
  - Tiefer: CG bei Lücke ≤ 0,20; Vererbung der aktiven Orbits.
  - r.5 (alter Ast, 184 offene Knoten) läuft mit der neuen Einstellung weiter.
- 2 Worker mit caffeinate (16 GB RAM, CG-Prozesse bis 5 GB). Log in `prod_mac/log_tbnb_f10_c1.txt`.
- **s17:** f10_c0 läuft weiter (M14). Wenn f10_c0 fertig ist, folgt dort **f10_c2** (nicht f10_c1).

## M16 (01.10., 10:50 MESZ): s17 ist auf Anweisung des Nutzers für einige Tage abgeschaltet. Alle Server-Stände sind auf dem Mac gesichert; die f10_c2-Folge auf s17 (M15) entfällt.

- **f10_c0 (Fork-Lauf)** wurde am 01.10. um 10:13 sauber angehalten.
  - Stand: `events.jsonl` mit 4 553 Zeilen, SHA-256 7aae959b….
  - r.10 war vorher auf Anweisung des Nutzers gestutzt worden; die Vorgeschichte steht in `events.jsonl.bak_prune_1790819029`.
- **Sicherung:** `17squares-solo/phase2/F/s17_save/20261001/`, Anleitung in der README dort.
  - A1: f10_c0 mit Log.
  - A2: `/root/fork`.
  - B1: alle übrigen Familien aus `/root/s17/local`, unverändert seit eurem STOP um 00:07, dazu Code und Logs.
  - B2: Experimentordner.
  - Alle 621 255 Dateien sind abgedeckt, ohne venvs und ohne Gurobi-Lizenz; Prüfsummen kontrolliert.
  - **Nur an denselben Pfaden wiederherstellen**, denn `events.jsonl` enthält absolute Pfade.
- **f10_c1 bleibt kanonisch auf dem Mac** (M15) und läuft dort mit 2 Workern weiter.
- **Analyse für den nächsten Lauf** (zur Kenntnis, keine Anweisung; über den nächsten Lauf entscheidet der Nutzer): `an_cloud/ANALYSE_NAECHSTER_LAUF_2026-10-01.md`. Kurz:
  1. Kosten je Wurzelfall sind binär. 27 fertige Wurzelfälle kosteten zusammen 9 CPU-h; die 42 begonnenen, nicht fertigen tragen 1 325 CPU-h (99,3 %).
  2. **Punkt-CG sättigt an harten Wurzeln bei +0,08 … +0,24** (13 von 21 f10-Wurzelfällen). Teilen bringt je Ebene nur 0,003–0,09 (LP-Dualität).
  3. **Sättigung der Normierung (M = need exakt) betrifft 30 % der gesamten CPU**, in den c=4-Familien 61–97 %, im neuen f10_c0-Lauf 48 % (r.13, hugL n = 3).
  4. Plan:
     - Triage aller Wurzelfälle mit Wurzel-CG-Grenze, ≈ 100–150 CPU-h.
     - Billige Wurzelfälle schließen, ≈ 200–600 CPU-h.
     - Den harten Kern erst rechnen, wenn eine stärkere Relaxation ihn um ≥ 0,1 senkt.
- Der STOP aus M13 gilt für alles Übrige weiter.
- Zum Endspiel unverändert: Die Burns-Äste bleiben geparkt (SEMI-Burns, `an_cloud/SEMI_BURNS_FUER_CLOUD.md`, 10fa2a7).
