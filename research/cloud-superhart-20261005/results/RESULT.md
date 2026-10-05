# Cloud-Lauf f9_c4 r.0 / f10_c3 r.1 / f10_c3 r.2 – Bericht

Laufender Bericht der Cloud-Session vom 05.10.2026 (Beginn 13:49 UTC). Evidenzstufen: BEWIESEN / VERIFIZIERT-EXAKT /
NUMERISCH / VERMUTUNG / OFFEN. Diese Datei wird während des Laufs fortgeschrieben; der jeweils letzte Abschnitt
„Stand“ ist maßgeblich. Abschlussstand 16:35 UTC. **Keine der drei Wurzeln und keiner der drei Piloten ist
geschlossen.**

Arbeitsbranch: `claude/serene-goodall-2h2lgf`. Er ist ein Fast-Forward des Auftragsbranchs
`cloud/superhart-f9c4-f10c3-r1-r2-20261005` (Commit `8225994c`). Gepusht wird nur auf den Arbeitsbranch der Session;
der Auftragsbranch bleibt unverändert und kann diesen Stand per Fast-Forward übernehmen.

## Kurzfassung

1. **Einrichtung auf Linux** (erstmals ausgeführt): venv mit den deklarierten Paketen, `prepare.py`, `audit.py`: PASS.
   Die Befunde stimmen mit `VALIDATION.json` überein.
2. **Restpartition neu ermittelt:** f9_c4 r.0 hat 87 offene Knoten, f10_c3 r.1 66, f10_c3 r.2 70. Die Fronten aus
   Replay und Erreichbarkeit sind identisch.
3. **Pilotbindung:** r.2.4.3 und r.1.5 sind profilgleich mit den historischen Piloten. Die ID **f9_c4 r.0.5.3.1 wurde
   für ein anderes Profil wiederverwendet**. Das historische Profil liegt im aktuellen Knoten r.0.5.3 (76 offene Knoten);
   das ist exakte Enthaltenheit, elementar geprüft.
4. **Pilot f10_c3 r.2.4.3 (hugL) bearbeitet, nicht geschlossen.**
   - Start-LPs für alle 18 offenen Enkel. Bei I0 ausgeschlossen: 2. Konvergiert unter 0,02: 2. Bei ≥ +0,020 … +0,087
     (untere Schranken): 14.
   - Der **Burns-Schatten-Knoten r.2.4.3.5.0** ist nach einer Bibliotheksrunde ausgeschlossen. Er enthält die bekannte
     Beinahe-Packung mit L−T = 0,028. Die frische Python- und JS-Prüfung bestand: **VERIFIZIERT-EXAKT**, Überschuss
     2 670 620.
   - Frisch exakt geprüft (Python + JS, Klassenbindung, ohne historische Quittungen) sind damit 6 Blätter: die 3
     vorhandenen und die neuen r.2.4.3.5.4, r.2.4.3.4.3 und r.2.4.3.5.0.
   - 15 Enkel bleiben offen. Der Pilot ist **nicht** geschlossen.
   - Prüfrückstand Pilot r.1.5: Alle 7 vorhandenen Blätter sind frisch exakt geprüft, auch r.1.5.2.1.3.2.0.0 ohne
     exportierte Zertifikateingaben. Die 45 offenen Knoten wurden nicht gerechnet.
5. **Kontrolle andere Händigkeit:** Der hugR-Burns-Knoten r.1.5.2.5.3 ist im Start-LP exakt entartet (M = need). Der
   hugL-Knoten ist dagegen informativ. Die Händigkeiten verhalten sich also verschieden.
6. **G1/G2 nicht erreicht.** Die G3-Hochrechnung (NUMERISCH, grob) ergibt mehrere hundert CPU-h auf s17-Niveau für die
   drei Wurzeln. Das liegt über dem Rahmen.
7. **Fehlender Schritt:** eine gültige Kopplung der Neigungsbänder verschiedener Klassen bzw. ein Brecher der Sättigung
   (§9). Ohne ihn ist kein Abschluss im Budget zu erwarten.

## 0. Ressourcen dieser Session (gemessen, 13:49 UTC)

- 4 vCPU (Intel Xeon 2,8 GHz), 15 GiB RAM, kein Swap.
- Etwa 29 GiB freier Platz vor dem Entpacken; nach dem Entpacken des Runtime-Ordners 21 GiB.
- Python 3.12.3 (venv mit den deklarierten Paketen: numpy 2.5.3, scipy 1.18.1, numba 0.67.0, llvmlite 0.49.0,
  highspy 1.15.1), Node v22.22.0.
- Arbeitsfenster 3 h Wanduhr (bis ≈ 16:49 UTC). Damit sind **höchstens ≈ 12 CPU-h** verfügbar, nicht 300.
- Den Auftragsrahmen (< 40 CPU-h je Wurzel, ≤ 300 CPU-h gesamt) kann diese Session also nur zu etwa 4 % nutzen.
  Alle Kostenaussagen unten beziehen sich auf diese tatsächliche Kapazität.

## 1. Einrichtung und Handoff-Audit (erledigt)

| Schritt | Ergebnis |
|---|---|
| venv + `pip install -r requirements.txt` (deklarierte Einrichtung) | PASS, Versionen wie oben |
| `tools/prepare.py` | `PASS_SNAPSHOT_EXTRACTION_AND_PATH_RELOCATION`, 21 641 Dateien hashgeprüft, 91 s Wanduhr |
| `tools/audit.py` | `PASS_CLOUD_HANDOFF_INTEGRITY_AND_STRUCTURE`; Python und JS lesen historische Pfade bytegleich; HiGHS-Probe mit einem Thread PASS |
| Abgleich mit `VALIDATION.json` | Zielbaum-Befunde identisch (Status, Strukturfront, LP-Zustände, fehlende Zertifikateingaben) |

Damit ist die portable Einrichtung erstmals **auf Linux ausgeführt** (VALIDATION.json: `linux_execution_performed: false`).
Der Audit ist Infrastruktur: Er rechnet keine Klassenminima nach und schließt keinen Knoten.

Abweichung von der Linux-Umgebung, die für den Baumtreiber relevant ist: `/usr/bin/time` fehlt im Container. Statt einer
Nachinstallation (nicht freigegeben) wurde die Laufkopie von `tools/tree_driver.py` minimal angepasst (§6.1).

## 2. Stand genau dieser drei Wurzeln (aus dem gebundenen Snapshot neu ermittelt)

Werkzeug: `results/tools/inventory.py` (nur lesend; Struktur-Replay mit dem unveränderten `tbnb_certify.replay`,
unabhängige Erreichbarkeit, Pilotbindung über exakten Klassenvergleich). Ausgabe:
`results/inventory/RESTPARTITION_SNAPSHOT.json`. Gelesen werden die eingefrorenen Baumbytes aus `P/sources/`
(SHA-256 wie im Manifest), nicht die sich im Lauf ändernden Arbeitskopien.

| Wurzel | Knoten (alle erreichbar) | Teilungen | ausgeschlossen (mit Zertifikateingaben) | offen (pending + gespeichert running) |
|---|---:|---:|---:|---:|
| f9_c4 r.0 | 561 | 192 | 282 (268) | 87 (83 + 4) |
| f10_c3 r.1 | 120 | 32 | 22 (21) | 66 (65 + 1) |
| f10_c3 r.2 | 126 | 32 | 24 (23) | 70 (70 + 0) |

- Die zweite Tabelle in `TASK.md` §2 (546/187/271/88 für f9_c4) passt nicht zu den gepushten Bytes. Maßgeblich ist der
  neu ermittelte Stand oben; er stimmt mit `VALIDATION.json` und der Inventartabelle in `TASK.md` §0 überein.
- Die offenen Fronten aus Replay und Erreichbarkeit sind identisch; es gibt keine unerreichbaren Knoten. Die Blätter
  bilden die disjunkte Restpartition: ausgeschlossene Blätter, offene Blätter, keine leeren Blätter.
- „excluded“ heißt hier nur: Der Baum hat einen numerischen Ausschluss gespeichert. Frisch exakt geprüft ist zunächst
  **keines** dieser Blätter. 14/1/1 ausgeschlossene Knoten haben im Export keine Zertifikateingaben.
- Offene Front je Ast:
  - f9_c4: r.0.5.3.0 (68, exakt entarteter Ast), r.0.5.3.2 (6), r.0.6.2.x (11), r.0.5.3.1 (2).
  - f10_c3 r.1: r.1.5.2.x (45), r.1.4.3.x (20), r.1.3.4 (1).
  - f10_c3 r.2: r.2.3.4.x (24), r.2.5.2.x (28), r.2.4.3.x (18).
- Nur 4 offene Knoten tragen überhaupt einen gespeicherten Endwert; alle übrigen offenen Knoten sind ungerechnete
  Teilungskinder.

### 2.1 Bindung der drei Pilotverpflichtungen (exakter Klassenvergleich mit `superhart/data/C_source_tree_*.json`)

| Pilot | historisches Profil | aktueller Knoten gleicher ID | kleinster aktueller Knoten, der das historische Profil enthält | dessen Teilbaum |
|---|---|---|---|---|
| f10_c3 r.2.4.3 (hugL) | corner 3, hugL 1, mid 6, int.ring 4, int.core.ring 3 | **profilgleich** | r.2.4.3 | 26 Knoten: 18 offen, 3 ausgeschlossen, 5 Teilungen |
| f10_c3 r.1.5 (hugR) | corner 3, hugR 1, mid 6, int.ring 5, int.core 2 | **profilgleich** | r.1.5 | 68 Knoten: 45 offen, 7 ausgeschlossen |
| f9_c4 r.0.5.3.1 (Familie 1) | corner 4, mid 5, int.ring.x0 = [4/5, 1191/512]×[4/5, 3/2] 1, int.ring.x1 = [1191/512, T−4/5]×[4/5, 3/2] 4, int.core.ring 3 | **anderes Profil** (Kernring-y-Schnitt bei 109/64: y0 1, y1 2; Ring ungeteilt) | r.0.5.3 | 520 Knoten: 76 offen, 265 ausgeschlossen |

Befund (exakt, elementar): Die ID `r.0.5.3.1` wurde nach der Rücknahme der Ring-x-Teilung für ein anderes Profil
wiederverwendet. Der aktuelle Knoten r.0.5.3.1 ist **nicht** der Pilot. Das historische Profil H liegt im aktuellen
Knoten r.0.5.3 (Bijektion: x0 und x1 → int.ring; Boxen enthalten, Ketten und Vorzeichen gleich). Es schneidet
jedoch alle vier aktuellen Kinder r.0.5.3.j, denn H legt keine y-Lage der drei Kernringquadrate fest. Über den
aktuellen Baum ist H daher erst mit dem **ganzen** Teilbaum r.0.5.3 geschlossen. Darin liegen 68 der 87 offenen
f9_c4-Knoten im exakt entarteten Ast r.0.5.3.0. Die beiden aktuellen Kinder r.0.5.3.1.0 und r.0.5.3.1.1
(+0,0179 bzw. +0,0427 nach PR4/PR5, NUMERISCH) zu schließen, erfüllt den Piloten nicht.

## 3. Diagnose je Wurzel

Nach den Quellen und der Frontkarte `analysis/superhart2/frontier_census.jsonl`. Die Zensuswerte L−T sind FLOAT-Suche;
die jeweils beste Konfiguration wurde exakt geprüft. Sie sind obere Schranken lokaler Minima, kein Leerbeweis.

**f10_c3 r.2 (hugL+).**
- Pilot r.2.4.3 ist am 05.10. 01:30 mit der Wandbandgrenze 11,8° (k = 620) in 7 Zählkinder geteilt worden
  (j = Zahl der achsennahen Wandquadrate).
- j = 0, 1, 6 sind numerisch ausgeschlossen (Zertifikateingaben vorhanden).
- j = 2, 3, 4, 5 sind je einmal weiter geteilt, nach Neigung bei 36°/20°. Daraus entstehen 18 ungerechnete Enkel.
- Burns-Schatten (L−T = 0,028) liegt laut Zensus nur in r.2.4.3.5.0: j = 5 und alle 4 Ringquadrate über 36°. Die
  übrigen Enkel liegen bei ≥ 0,074 bzw. ohne Fund bis zur Suchgrenze.
- Dort ist die Schwäche der Relaxation das Hindernis, keine Beinahe-Packung.
- Probe vom 04.10. 23:50 (NUMERISCH): Das schmale Profil um die Burns-Lage schloss bei I0 mit −0,0118.

**f10_c3 r.1 (hugR+, Spiegelbild von hugL−).**
- Die Händigkeit unterscheidet sich von r.2 (BEWIESEN laut schranke 05.10. 13:23). Es gibt keine Übertragung
  per Spiegelung.
- Pilot r.1.5 wurde zuerst als Ring/Kern geteilt (R = 2). Danach folgte eine Wand-Neigungsteilung bei k = 6 (≈ 0,1°).
  Das ist der als wirkungslos befundene Randschnitt; er wurde nicht zurückgenommen, weil Kinder schon gerechnet waren.
- Darunter liegen 45 offene, fast durchweg ungerechnete Knoten.
- Burns-Schatten (0,028–0,029) laut Zensus in mehreren Enkeln: r.1.5.2.0.5, .2.3, .3.0, .4.0, .5.3.
- Zwei Knoten stehen numerisch knapp vor dem Ausschluss: r.1.5.2.1.1 bei +0,0026 nach PR2 und r.1.5.2.1.3.2.0.1 bei
  +0,0023 nach PR2.

**f9_c4 r.0 (4 Ecken, 5 Wandquadrate).**
- Der Sättigungsast r.0.5.3.0 (alle 3 Kernringquadrate in y1) endet über bis zu 27 Ebenen exakt bei M = need.
- Ursache (NUMERISCH, schranke 05.10. 02:10): Die Eckklasse ist gesättigt (Γ ≈ 26,2, 6 Gewichte an der Grenze 2).
  Die Relaxation lässt eine fraktionale Packung mit exakt erfüllten Klassenzahlen zu.
- F/degen (BEWIESEN): Bei c = 4 und Normierung auf ein Eckstück gilt M ≤ need an jedem Knoten.
- Wirksam war nur das Verengen der Ecken-Neigung: 31 von 34 Kindern sofort zu.
- Das physische Rahmen-LP erreichte an der Wurzel ebenfalls genau M = need (14:02).
- Zensus im Ast: L−T = 0,21–0,44. Dort gibt es also keine Beinahe-Packung; die Entartung ist eine Schwäche des LP.
- Der historische Familie-1-Pilot (0,074–0,086) liegt im Teilbaum r.0.5.3 und hängt über §2.1 an diesem Ast.

## 4. Bausteine, Voraussetzungen und der fehlende Schritt

1. **Gewöhnliche gebundene Teilungen + Ladungsblätter** (`tbnb_certify.replay`, `export_rules.py`,
   `verify_classprofile_rules.py`, `verify_box.js`).
   - Voll verfügbar und auf Linux lauffähig.
   - Voraussetzung je Blatt: frische Python- und JS-Prüfung mit exakter Klassenbindung an den Knoten.
   - Dafür gibt es eigene Werkzeuge in `work/fresh/tools/`: `fresh_cert.sh` und `fresh_match.py`. Sie lesen keine
     historischen Quittungen.
2. **Profilenthaltenheit** (KLASSENPROFIL_ENTHALTENHEIT_BEWEIS.md).
   - Voraussetzung: Bijektion der 17 Plätze mit Box-, Ketten- und Vorzeichen-Inklusion.
   - Der größere Beleg muss im selben Batch frisch geprüft werden.
   - Anwendung hier nur in der Bindung oben (H ⊆ r.0.5.3). Innerhalb der Pilotteilbäume gibt es keine bereits
     ausgeschlossenen größeren Profile, weil alle Geschwister disjunkte Zählprofile tragen.
3. **Virtuelle Ecken, Wandpotential, Wand-Neigungs-Kapazität 2n_N + 3n_H ≤ 9** (BEWIESEN laut Quellen).
   - Alle setzen eine tatsächliche Wand voraus.
   - Die gebundenen Klassen falten alle vier Wände (D4). Ohne Wandzuordnung (physisches Modell) sind die Sätze
     keine Kindesausschlüsse im gebundenen Baum.
   - Das physische Modell ist an f9_c4 entartet und an f10_c3 sehr teuer (schranke 14:02). In diesem Fenster wird es
     nicht unverändert wiederholt.
4. **Lokale Geometrie** (Polynomkarten, D4-Kopienüberdeckung, Normalformen).
   - Exakt prüfbar, aber nur für lokalisierte Kästen. Das Lokalisierungs-Gate verlangt Breite ≤ 0,12 und
     Winkel ≤ 8°; kein Pilotknoten erfüllt es (superhart R341–351).
   - **Fehlender Schritt (OFFEN):** ein bewiesener vollständiger Überdeckungssatz. Er müsste jede hypothetische
     Packung eines Restprofils in einen exakt geprüften Fall legen: Normalform-/Kartenkasten oder Ladungsblatt.
     Ähnlichkeit zu Beinahe-Packungen oder Sammlungen von Fenstern genügen nicht.

## 5. Plan und Wahl des ersten Piloten

**Wahl: Pilot f10_c3 r.2.4.3 (Burns-Schatten, hugL).** Begründung:
1. Er ist korrekt gebunden: Der aktuelle Knoten ist profilgleich mit der historischen Verpflichtung.
2. Er ist die kleinste vollständige offene Pilotverpflichtung: 18 offene Knoten, gegen 45 (r.1.5) bzw. 76 (f9_c4,
   Teilbaum r.0.5.3).
3. Die Struktur ist günstig:
   - Die Bandgrenze 11,8° ist schon gesetzt; sie war der wirksamste bekannte Schnitt (Probe 04.10. 23:50).
   - 3 von 7 Zählkindern sind schon numerisch zu.
   - Nur ein Enkel trägt die Burns-Beinahe-Packung.
4. Die Kosten sind messbar klein genug, um im Fenster einen belastbaren Ausgangszustand aller 18 Enkel zu erhalten.
   Laut Quellen kostet ein Start-LP auf s17 76–174 s, eine Runde 1 300–1 900 s.

Für f9_c4 gibt es keinen kleinen, korrekt gebundenen Piloten (§2.1). Ein Pilot dort müsste den Sättigungsast angehen.
Das ist in diesem Fenster nur als Messung, nicht als Abschluss realistisch.

**Methode (Pilot P3).** Gewöhnliches Klassen-B&B mit den jüngsten Suchbefunden (§5 E des Auftrags), aber
breitenorientiert und mit vollständiger Kostenbilanz:
- **Phase A – Breitensuche der Start-LPs.** I0 für alle 18 offenen Enkel, ohne Runden und Teilungen. Dazu dient der
  Treiber mit `--only r.2.4.3 --i0_only` (§6.1).
  - Messgrößen: Anteil sofort ausgeschlossener Kinder; Lückenverteilung; CPU je I0.
- **Phase B – gezielte Runden/Teilungen.** Nur für Knoten mit Lücke < 0,03 nach I0, kleinste Lücke zuerst.
  - Driver-Regeln wie in der Produktion vom 05.10.: adaptive Rundenwahl, `tilt_first` mit den Bandgrenzen
    11,8/20/28/36/41°, keine Achsen-/Kopie-Schnitte, `RR_ZERO_STOP`.
  - Knoten mit großer Lücke werden vor teuren Runden nach Bandgrenzen geteilt.
- **Phase C – exakte Prüfung.** Jedes neu ausgeschlossene Blatt und die drei vorhandenen Blätter r.2.4.3.0/.1/.6
  werden frisch mit Python und JS geprüft, mit exakter Klassenbindung. Danach folgt ein Struktur-Replay des
  Teilbaums (`tbnb_certify.replay`), der nur frische Quittungen zählt.
- **Kostenrahmen:**
  - Pilot P3 insgesamt ≤ 8 CPU-h (Suche ≤ 5,5, Prüfung ≤ 2,5).
  - 4 Prozesse gleichzeitig, jeder LP mit einem Thread; Speichergrenze je Schritt 6 GiB (`--rss_gb`).
- **Abbruchregel:**
  - Phase B endet spätestens 16:05 UTC oder bei 5,5 CPU-h Suche.
  - Sie endet früher, wenn nach Phase A weniger als 4 der 18 Enkel bei I0 schließen und die Median-Lücke über 0,03
    liegt. Dann ist kein Pilotabschluss im Fenster erreichbar; die Restmittel gehen in die exakte Prüfung und in die
    G3-Hochrechnung.
- **Zertifikatspfad:**
  - je Blatt `fresh/<Baum>/<b>_cert.json`, `_verify.json` (Python), `_js_out.json` (JS) und `_fresh.json`
    (Abgleich + Bindung);
  - Teilbaum-Replay mit `tbnb_certify.replay`;
  - Übernahme der fertigen Belege mit SHA-256 nach `results/`.

**Reihenfolge danach.**
- Bei Erfolg (ganzer Pilot r.2.4.3 exakt zu): dieselbe Methode begrenzt an r.1.5 (andere Händigkeit, eigene
  Messung) und eine Sättigungsmessung an einem f9_c4-Knoten des Asts r.0.5.3.0.
- Bei Stillstand: dokumentieren, welche Enkel offen bleiben, mit Lücken, Zensuswerten und konkretem fehlendem Schritt.
  Die verbleibende CPU geht in die frische exakte Prüfung vorhandener Blätter der Pilotteilbäume (Prüfrückstand) und
  in die G3-Kostenschätzung.
- Parallelität: 4 vCPU, also höchstens 4 gleichzeitige LP- bzw. Prüfprozesse.

## 6. Laufprotokoll

### 6.1 Angepasste Laufkopien (nur im eigenen `work/`, dokumentiert)

`work/runtime/phase2/F/schranke/tools/tree_driver.py`:
- Laufkopie vor der Anpassung: SHA-256 `7a55fe31…8704` (Prefix-Relokation durch `prepare.py`).
- Nach der ersten Anpassung (14:00): SHA-256 `ced7b53a…e8f8`; nach der zweiten (14:42, `--full`): `acebf074…272f`.
  Vollständiger Diff: `results/tools/pilot/tree_driver_cloud.patch`.
- Änderungen:
  1. `TIMEF = []`, wenn `/usr/bin/time` fehlt. Das betrifft nur das Ressourcenprotokoll der Schritte.
  2. `--only PREFIX`: Nur Knoten unter dem Präfix werden gerechnet; alle anderen bleiben unberührt.
  3. `--i0_only`: nur Start-LP. Der Knoten bleibt `pending` mit gespeichertem I0-Zustand. Ein späterer normaler Lauf
     übernimmt diesen Zustand unverändert über `lp_step`.
  4. `--full PREFIXES`: Mit `--i0_only` werden diese Präfixe trotzdem normal gerechnet (Runden, Teilung).
- Teilungsregeln, LP und Prüfweg sind unverändert.
- Betrieb: Der Treiber wurde dreimal mit anderer Reihenfolge (`--prefer`) neu gestartet. Dabei wurde nur die eigene,
  registrierte PID beendet (`work/pilot/pids.txt`). Laufende Rechenschritte liefen weiter; der neue Treiber wartet auf
  sie (`inflight`) und übernimmt ihr Ergebnis. Es wurde nichts doppelt gerechnet und nichts verworfen.
- Gespeicherte `running`-Status: Der Snapshot von r.2 enthielt keine. Die Laufkopie von r.1 wurde nur für die
  Kontrollmessung an r.1.5.2.5.3 geöffnet. Ihre eine gespeicherte `running`-Markierung (r.1.3.4) setzt der Treiber
  beim Laden nur in dieser Laufkopie auf `pending`; Klassen und Eingabedateien bleiben unverändert. r.1.3.4 liegt
  außerhalb von `--only` und wurde nicht gerechnet. Die vier `running`-Knoten von f9_c4 (Ast r.0.5.3.0) blieben
  unberührt; der f9_c4-Baum wurde in diesem Lauf nicht geöffnet.

Weitere Dateien:
- Pilot-Umgebung `work/pilot/pilot_env.sh`: Sie sourct nur `work/env.sh` und übernimmt die eingefrorenen
  Suchparameter aus `ft_f10_c3r2/env.sh`, plus `RR_ZERO_STOP=6 RR_ZERO_TOL=5e-5`.
- Sicherung des Ausgangsbaums: `work/pilot/tree_f10_c3_r.2.snapshot.json`, SHA-256 `f5e559aa…61cb` wie im Manifest.

### 6.2 Messungen

**Frische exakte Blattprüfungen** (`fresh_cert.sh` → `fresh_match.py`):
- Weg: Verdichtung → `export_rules.py` → `verify_classprofile_rules.py` (Python) → `verify_box.js` (JS).
- Abgleich: Status, Überschuss, Klassenminima, SHA-256 der JS-Eingabe, Ziel T, exakte Klassenbindung an den Baumknoten.
- Es werden keine historischen Quittungen gelesen.

| Blatt | Status | Überschuss (Einheiten 10⁻⁹·Budget-Skala) | CPU Python / JS | Zertifikat bytegleich zum historischen Export |
|---|---|---:|---:|---|
| f10_c3 r.2.4.3.6 (I0) | **PASS_FRESH_EXACT** (VERIFIZIERT-EXAKT) | 19 354 095 | 253 s / 991 s | ja (SHA-256 `ce1f2442…1bb6`) |
| f10_c3 r.2.4.3.0 (PR1) | **PASS_FRESH_EXACT** (VERIFIZIERT-EXAKT) | 39 597 050 | 491 s / 1 713 s | ja |
| f10_c3 r.2.4.3.1 (PR3) | **PASS_FRESH_EXACT** (VERIFIZIERT-EXAKT) | 2 534 836 | 888 s / 2 795 s | ja |
| f10_c3 r.2.4.3.5.4 (I0, **neu in diesem Lauf**) | **PASS_FRESH_EXACT** (VERIFIZIERT-EXAKT) | 5 651 861 | 396 s / 1 548 s | – (neues Blatt) |
| f10_c3 r.2.4.3.4.3 (I0, **neu in diesem Lauf**) | **PASS_FRESH_EXACT** (VERIFIZIERT-EXAKT) | 67 899 847 | 189 s / 896 s | – (neues Blatt) |
| f10_c3 r.2.4.3.5.0 (PR1, **neu in diesem Lauf**, Burns-Schatten-Knoten) | **PASS_FRESH_EXACT** (VERIFIZIERT-EXAKT) | 2 670 620 | 408 s / 1 580 s | – (neues Blatt) |

Reichweite dieser Stufe: Jedes Zertifikat schließt genau das gebundene Klassenprofil seines Knotens (Box, Kettenbereich,
Anzahl, Vorzeichen [1]) im T-Modell. Der Prüfweg ist der etablierte Blattweg der Quelle. Dessen dokumentierte Vorbehalte
gelten unverändert (schranke RESULT §3.4):
- Der für Regel-Bahnen erweiterte Python-Prüfer hat noch kein unabhängiges Review.
- Der JS-Prüfer gleicht nicht gegen das Basiszertifikat ab.
- Der unveränderte Produktionsprüfer greift nur ohne Zusatzregeln.

**Start-LP-Sweep im Pilot r.2.4.3** (`--i0_only`, NUMERISCH):
- `EARLY_OPEN = 0,02` wie in der Produktion. Ein Start-LP mit Lücke ≥ 0,02 ab Iteration 10 wird früh als offen gemeldet.
- Mehr Schnittzeilen erhöhen M nur; die gemeldete Lücke ist dann eine **untere Schranke** des konvergierten Start-LP.

| Knoten | Profil (Zählkind) | Start-LP-Lücke | CPU |
|---|---|---:|---:|
| r.2.4.3.2.0 | 2 Wand achsennah, 4 Wand ≥ 36° | ≥ +0,0201 | 418 s |
| r.2.4.3.2.1 | 2 achsennah, 1 Wand 11,8–36°, 3 Wand ≥ 36° | ≥ +0,0467 | 1 081 s |
| r.2.4.3.2.3 | 2 achsennah, 3 Wand 11,8–36°, 1 Wand ≥ 36° | ≥ +0,0478 | 1 311 s |
| r.2.4.3.3.0 | 3 achsennah, 3 Wand ≥ 36° | ≥ +0,0674 | 189 s |
| r.2.4.3.5.0 | 5 achsennah, 1 geneigt; alle 4 Ringquadrate ≥ 36° (**Burns-Schatten-Knoten**, Zensus L−T = 0,028) | **+0,0085** (konvergiert, It. 37) | 542 s |
| r.2.4.3.5.1 | 5 achsennah, 1 geneigt; Ring 1 < 36°, 3 ≥ 36° | ≥ +0,0221 | 349 s |
| r.2.4.3.5.2 | 5 achsennah, 1 geneigt; Ring 2 < 36°, 2 ≥ 36° | ≥ +0,0203 | 331 s |
| r.2.4.3.5.4 | 5 achsennah, 1 geneigt; alle 4 Ringquadrate < 36° | **ausgeschlossen bei I0, −0,0037** (It. 144; Float-Überschuss +9,7·10⁻⁵); frisch exakt geprüft: **VERIFIZIERT-EXAKT** | 1 380 s |

- Laufzeit je Start-LP hier 94–1 380 CPU-s, Median 349 s. Auf s17 waren es 76–174 s.
- Ein Teil des Unterschieds kommt von der Überbuchung: bis zu 7 Prozesse auf 4 vCPU während der Prüfungen.
- r.2.4.3.5.4 pendelte im Start-LP lange an der Grenze (Float-Überschuss um −0,0001 bis It. ≈ 95). Bei It. 144 bestand
  die Float-Prüfung mit +9,7·10⁻⁵. Die anschließende frische exakte Prüfung (Python + JS) bestand (Tabelle oben).
- Der Burns-Schatten-Knoten r.2.4.3.5.0 hat mit +0,0085 die **kleinste** Start-LP-Lücke der nicht sofort
  ausgeschlossenen Enkel.
  Die Knoten ohne Beinahe-Packung im Zensus (r.2.4.3.2.x: L−T ≥ 0,07 bzw. kein Fund) liegen bei ≥ +0,020 … +0,048.
  Die Lücke folgt also der Bandbreite der gemischten Klassen, nicht der Nähe einer echten Konfiguration. Im Knoten
  r.2.4.3.5.0 sind Wand und Ring schon schmal, in r.2.4.3.2.x mischen Wand, Ring, Kernring und Ecken über weite
  Neigungsbereiche.
- Das stützt den Quellbefund vom 02.10. 20:21: Das LP wird erst bei schmalen Bändern mehrerer Klassen zugleich scharf
  (NUMERISCH).
- Weitere Start-LPs (NUMERISCH):

  | Knoten | Profil | Start-LP-Lücke | CPU |
  |---|---|---:|---:|
  | r.2.4.3.3.1 | 3 achsennah, 1 Wand 11,8–36°, 2 Wand ≥ 36° | ≥ +0,0804 | 314 s |
  | r.2.4.3.4.0 | 4 achsennah, 2 geneigt; Kernring alle 3 ≥ 20° | ≥ +0,0858 | 177 s |
  | r.2.4.3.4.1 | 4 achsennah, 2 geneigt; Kernring 1 < 20°, 2 ≥ 20° | ≥ +0,0868 | 167 s |
  | r.2.4.3.5.3 | 5 achsennah, 1 geneigt; Ring 3 < 36°, 1 ≥ 36° | **+0,0121** (konvergiert) | 556 s |
  | r.2.4.3.2.2 | 2 achsennah, 2 Wand 11,8–36°, 2 Wand ≥ 36° | ≥ +0,0517 | 714 s |
  | r.2.4.3.2.4 | 2 achsennah, 4 Wand 11,8–36° | ≥ +0,0262 | 276 s |
  | r.2.4.3.3.2 | 3 achsennah, 2 Wand 11,8–36°, 1 Wand ≥ 36° | ≥ +0,0784 | 393 s |
  | r.2.4.3.4.2 | 4 achsennah, 2 geneigt; Kernring 2 < 20°, 1 ≥ 20° | ≥ +0,0202 | 94 s |
  | r.2.4.3.4.3 | 4 achsennah, 2 geneigt; Kernring alle 3 < 20° | **ausgeschlossen bei I0, −0,0882**; frisch exakt geprüft: **VERIFIZIERT-EXAKT** | 180 s |
  | r.2.4.3.3.3 | 3 achsennah, 3 Wand 11,8–36° | ≥ +0,0564 | 216 s |

- **Kontrollmessung andere Händigkeit (hugR):** Start-LP des Burns-Schatten-Knotens r.1.5.2.5.3 (Zensus L−T = 0,028)
  auf einer eigenen Laufkopie von r.1, mit `--only r.1.5.2.5.3 --i0_only`.
  - Profil: hugR 1, int.ring 5, int.core.ring 2, Wand θ < 0,11° (k < 6) 5, Wand geneigt 1, Ecken < 20° 3.
  - Ergebnis: **exakt entartet**, M = 5,000000000008 = need (It. 119, 224 CPU-s). Die automatische Umnormierung findet
    keine Zielklasse (`used: none`).
  - Der hugL-Gegenknoten r.2.4.3.5.0 ist dagegen informativ (+0,0085).
  - Die beiden Händigkeiten verhalten sich im gebundenen LP also verschieden. Im hugR-Ast r.1.5.2.5 tritt dieselbe
    Sättigung auf wie im f9_c4-Ast r.0.5.3.0 (NUMERISCH; Elternknoten r.1.5.2.5 war schon entartet und wurde nach
    Ecken-Neigung geteilt).
  - Eine weitere f9_c4-Kontrolle wurde nicht gerechnet. Die Sättigung dort ist in der Quelle an 23 Knoten belegt, und
    die CPU dieses Fensters reichte nicht.
- **Ergebnis Phase B:** r.2.4.3.5.0 (Burns-Schatten-Knoten, hugL) ist nach **einer** Runde PR1 numerisch ausgeschlossen.
  - Werte: M = 4,99808, Lücke −0,0019, Float-true_check-Überschuss +2,2·10⁻⁵ > `CHECK_SAFETY` 10⁻⁵, It. 148.
  - Kosten: 2 492 CPU-s, 3 285 s Wanduhr, 1,57 GB RSS.
  - Frische exakte Prüfung (15:37–16:10 UTC): Python PASS, JS PASS, Überschuss 2 670 620, Klassenbindung exakt.
    Der Knoten ist damit **VERIFIZIERT-EXAKT** ausgeschlossen, genau in seinem gebundenen Profil (Zertifikat-SHA-256 im
    Paket `results/pilot_f10_c3_r.2.4.3/MANIFEST.json`).
  - Die Bibliotheksrunde schließt damit genau den Knoten, der die bekannte Beinahe-Packung (L−T = 0,028) enthält.
  - Das bestätigt am vollständigen gebundenen Knoten den Quellbefund: Schmale Bänder machen das LP auch dort scharf.
- **Abbruchregel aus §5 erfüllt:** Nach Phase A schlossen 2 statt mindestens 4 der 18 Enkel bei I0. Der Median der
  Start-LP-Lücken der offenen Enkel lag bei ≥ +0,047 (untere Schranken), also über 0,03. Ein Pilotabschluss war damit im
  Fenster nicht mehr erreichbar.
  - Phase B wurde deshalb auf den einen Knoten mit kleiner konvergierter Lücke beschränkt, der zugleich die
    Beinahe-Packung trägt (r.2.4.3.5.0).
  - r.2.4.3.5.3 (+0,0121) bekam aus Zeitgründen keine Runde mehr.
  - Die übrige CPU ging in frische exakte Prüfungen, auch in den Prüfrückstand von r.1.5 (§7), und in die G3-Schätzung.
- **Betriebsende Phase B:** Um 15:24 UTC wurde `STOP_TREES` gesetzt. Danach startete kein neuer Schritt; die laufende
  Runde rechnete zu Ende. Der Treiber endete um 15:37 regulär (`Treiber Ende`).
- **Phase B ab 14:42 (Verlauf):** Runde PR1 für r.2.4.3.5.0, mit Bibliotheksimport wie in der Produktion. Die Rundenzeit ist auf
  3 600 s Wanduhr begrenzt (`TREE_ROUND_TBUDGET`, nur Suche). Gleichzeitig läuft der Start-LP-Sweep für die übrigen
  Enkel weiter (`--full r.2.4.3.5.0,r.2.4.3.5.4`, Treiber-SHA-256 `acebf074…272f`).

## 7. Stand je Pilot (Abschluss des Laufs)

| Pilot | Ausgangszustand (Snapshot) | neu vollständig exakt geprüft (VERIFIZIERT-EXAKT) | ganzer Pilot zu? | offene Verpflichtungen | CPU Suche / Prüfung | G1 / G2 / G3 |
|---|---|---|---|---|---|---|
| **f10_c3 r.2.4.3** (hugL, Burns-Schatten) | 26 Knoten: 3 Blätter nur numerisch, 18 ungerechnete offene Enkel | 6 Blätter: r.2.4.3.0, .1, .6 (vorhanden; Zertifikat bytegleich neu exportiert) und **neu** r.2.4.3.5.4, r.2.4.3.4.3, **r.2.4.3.5.0 (Burns-Schatten)** | **nein** | 15 offene Enkel; je ein I0-Zustand ist gespeichert | 3,10 / 3,38 CPU-h | G1 nein · G2 nein (Teilbaum unvollständig) · G3 siehe §8 |
| **f10_c3 r.1.5** (hugR) | 68 Knoten: 7 Blätter, 45 offen | alle 7 vorhandenen Blätter frisch exakt geprüft (Zertifikate bis auf eines bytegleich neu exportiert). Darunter ist **r.1.5.2.1.3.2.0.0**, dem im Export die Zertifikateingaben fehlten; sein Zertifikat wurde aus dem gebundenen Endzustand neu erzeugt (Überschuss 2 478 478). Neue Blätter: keine | **nein** | 45; Prüfrückstand des Teilbaums abgebaut | 0,06 (Kontroll-I0) / 2,55 CPU-h | nicht bearbeitet |
| **f9_c4 r.0.5.3.1** (historisches Familie-1-Profil) | ID wiederverwendet, aktueller Knoten ≠ Pilot; Profil in r.0.5.3 enthalten (520 Knoten, 76 offen) | – | **nein** | 76 (über r.0.5.3) | 0 / 0 | nicht bearbeitet |

**Teilbaum r.2.4.3 nach dem Lauf** (Struktur-Replay mit dem unveränderten `tbnb_certify.replay`, nur frische
Quittungen; `results/pilot_f10_c3_r.2.4.3/fresh/subtree_r.2.4.3_replay.json`): Status `INCOMPLETE`: 6 Blätter frisch exakt, 0 wartend, 0 Fehler, **15 offene Knoten** (r.2.4.3.2.0–.2.4, .3.0–.3.3, .4.0–.4.2, .5.1–.5.3). Baum-SHA-256 nach dem Lauf `d06a8583…c278`.

**CPU-Bilanz des ganzen Laufs** (aus den RESULT-Zeilen und Prüfprotokollen; Wanduhr 13:49–16:45 UTC, 4 vCPU):

| Posten | Anzahl | CPU-s | CPU-h |
|---|---:|---:|---:|
| Einrichtung: prepare.py + audit.py (gemessen mit `time`) | 2 | 152 | 0.04 |
| Suche: Start-LPs Pilot r.2.4.3 | 18 | 8686 | 2.41 |
| Suche: Runden Pilot r.2.4.3 | 1 | 2492 | 0.69 |
| Suche: Kontroll-Start-LP r.1.5.2.5.3 | 1 | 224 | 0.06 |
| Prüfung (frisch, Python + JS) ft_f10_c3r1: r.1.5.0.0 PASS, r.1.5.1.0 PASS, r.1.5.2.1.0 PASS, r.1.5.2.1.3.0 PASS, r.1.5.2.1.3.1.1 PASS, r.1.5.2.1.3.2.0.0 PASS, r.1.5.2.6 PASS | 7 | 9176 | 2.55 |
| Prüfung (frisch, Python + JS) ft_f10_c3r2: r.2.4.3.0 PASS, r.2.4.3.1 PASS, r.2.4.3.4.3 PASS, r.2.4.3.5.0 PASS, r.2.4.3.5.4 PASS, r.2.4.3.6 PASS | 6 | 12179 | 3.38 |
| **Summe abgeschlossener Schritte** | | 32909 | **9.14** |

Entwicklung (Skripte, Inventur, Paketierung) lag unter 0,05 CPU-h. Es gab keine eigenen Abbrüche: Die
Treiber-Neustarts übernahmen laufende Schritte, und kein Rechenschritt wurde verworfen. Die Wanduhr der Prüfungen war
wegen bis zu 7 gleichzeitiger Prozesse auf 4 vCPU länger als ihre CPU-Zeit.

## 8. G3 – begründete Hochrechnung (NUMERISCH, grobes Modell)

**Gemessene Stückkosten dieses Laufs** (4 vCPU, zeitweise 6–7 Prozesse, daher eher obere Werte):

| Schritt | Anzahl | CPU je Schritt | Summe |
|---|---:|---|---:|
| Start-LP (I0) f10_c3 | 18 + 1 Kontrolle | 167–1 380 s, Median 349 s | 2,48 CPU-h |
| Runde (PR) mit Bibliotheksimport | 1 | 2 492 s (Wanduhr 3 285 s) | 0,69 CPU-h |
| frische Blattprüfung Python | 13 | 42–888 s | 1,18 CPU-h |
| frische Blattprüfung JS | 13 | 580–2795 s | 4,73 CPU-h |

Zum Vergleich die Quelle (s17): Start-LP 76–174 s, Runde 1 300–1 900 s (Median), Blattprüfung 10–20 CPU-min.

**Modell.**
- Die Quelle passt ein Teilbaummodell S(g) = exp(1,52 + 42,3·g) an 89 aufgelöste Teilbäume an (`worth_round` im
  Treiber). Es ist NUMERISCH und nur bis g ≈ 0,15 kalibriert.
- Je offenem Ast wird die konvergierte Lücke des nächsten Vorfahren mit LP-Wert eingesetzt, je Vorfahr genau einmal
  (`results/tools/g3_estimate.py`).
- Kosten je Knoten: 1 500 CPU-s auf s17-Niveau (Start-LP, Runden, anteilige Blattprüfung; Treiberparameter
  `NODE_S`). Auf dieser Cloud-Maschine ist es etwa das Dreifache.

| Wurzel | offene Verpflichtungen | Modell: weitere Knoten | CPU-h (s17-Niveau) | CPU-h (diese Cloud) |
|---|---:|---:|---:|---:|
| f10_c3 r.1 | 66 | ≈ 440 | ≈ 180 | ≈ 690 |
| f10_c3 r.2 | 70 | ≈ 465 | ≈ 190 | ≈ 730 |
| f9_c4 r.0 | 87 | ≥ 226 außerhalb des entarteten Asts; Ast r.0.5.3.0 nicht kalibrierbar | ≥ 95 + entarteter Ast | – |

**Gegenprobe am Pilot.**
- Für den Pilot r.2.4.3 sagt das Elternmodell ≈ 232 weitere Knoten voraus, also ≈ 97 CPU-h auf s17-Niveau.
- Die gemessenen Start-LPs der 18 Enkel liegen **nicht** unter den konvergierten Elternwerten: 14 von 18 bei
  ≥ +0,020, bis +0,087. Nur 2 von 18 (11 %) schlossen sofort; die Quelle nennt 35 % für Teilungskinder in f10_c3.
- Die Hochrechnung ist daher eher optimistisch.
- Entwicklung, eigene Neustarts und Prüfungen dieses Laufs sind in §7 getrennt ausgewiesen.

**Urteil G3.**
- Mit der vorhandenen Methode (gebundenes B&B, Bibliotheksrunden, exakte Blattprüfung) liegt der Restaufwand für die
  drei Wurzeln in der Größenordnung **mehrerer hundert CPU-h auf s17-Niveau**. Die Unsicherheit beträgt etwa Faktor 3
  in beide Richtungen; für den entarteten f9_c4-Ast gibt es keine belastbare Zahl.
- Das liegt über dem Rahmen von 40 CPU-h je Wurzel und voraussichtlich auch über 300 CPU-h gesamt.
- Eine Abschlusszeit wird deshalb **nicht** angegeben.
- Ohne einen der Schritte aus §9 ist ein Abschluss im Budget nicht zu erwarten (VERMUTUNG auf Basis der Messungen).

## 9. Der konkret fehlende Schritt

Die Gesamtbefunde dieses Laufs (NUMERISCH, außer wo anders vermerkt) grenzen ein, was fehlt.

1. **Gemischte breite Bänder.**
   - Die offenen Enkel von r.2.4.3 mit großer Lücke (≥ +0,047 … +0,087) mischen Wandquadrate über 11,8–45°. Ring,
     Kernring und Ecken sind dort ungeteilt (0–45°).
   - Die Lücke fällt erst, wenn mehrere Klassen zugleich auf schmale Bänder beschränkt sind:
     - r.2.4.3.4.3 (Kernring < 20°) −0,088;
     - r.2.4.3.5.4 (Ring < 36°) −0,004;
     - dagegen r.2.4.3.4.0/.4.1 (Kernring ≥ 20°) ≥ +0,086.
   - Im gebundenen B&B entstehen dadurch Zählprodukte über mehrere Klassen: (n+b−1 über b−1) je Klasse bei b Bändern.
   - Fehlend ist eine **gültige Kopplungsungleichung zwischen den Neigungen verschiedener Klassen**. Sie müsste im
     gebundenen LP oder im physischen Modell eine Mischung „Wand achsennah + Innen steil“ ausschließen, ohne alle
     Zählvektoren aufzuzählen.
   - Kandidat aus den Quellen: Wand-Neigungs-Kapazität mit tatsächlicher Wandzuordnung. Sie braucht die physische
     Zerlegung, die bisher zu langsam bzw. entartet war.
   - Status: OFFEN (kein Beweis, keine Implementierung in diesem Lauf).
2. **Sättigung (M = need)** in f9_c4 r.0.5.3.0 und nach dieser Messung auch im hugR-Ast r.1.5.2.5 (r.1.5.2.5.3: M =
   need bis 10⁻¹¹).
   - Die Relaxation lässt dort eine fraktionale Packung mit exakt erfüllten Klassenzahlen zu.
   - Spalten und Normierung ändern daran nichts (F/degen, BEWIESEN für c = 4 mit Ecknormierung).
   - Fehlend ist eine Einschränkung, die diese fraktionale Lösung abschneidet: eine bewiesene Kopplung der
     Eck-/Hug-Neigung an die Wandquadrate oder ein Satz über die Lage gesättigter Eckklassen.
   - Gegenwärtig wirkt nur das Verengen der Eckneigung, mit großem Baum.
   - Status: OFFEN.
3. **Geometrische Route.**
   - Weiterhin fehlt der vollständige Überdeckungssatz, der jede hypothetische Packung eines Restprofils in exakt
     geprüfte Normalform-/Kartenkästen oder Ladungsblätter legt (superhart RESULT, „fehlende universelle Brücke“).
   - Die Pilotknoten erfüllen das Lokalisierungs-Gate (Breite ≤ 0,12, Winkel ≤ 8°) nicht.
   - Status: OFFEN.
4. **Kosten statt Beweislücke** im LP-Teil.
   - Dort, wo das LP informativ ist (r.2.4.3.5.x, r.2.4.3.2.0/.2.4/.4.2 bei +0,02), fehlt kein Beweisschritt, sondern
     Rechenzeit: Runden mit Bibliotheksimport, Teilungen und exakte Blattprüfungen.
   - Ein Blatt kostet hier 25–45 CPU-min Prüfung (Python + JS).

## 10. Reproduktion

Alle Befehle aus dem Repository-Wurzelverzeichnis; die Umgebung kommt ausschließlich aus `work/env.sh`.

```bash
P=research/cloud-superhart-20261005
python3.12 -m venv $P/.venv && $P/.venv/bin/python -m pip install -r $P/requirements.txt
$P/.venv/bin/python $P/tools/prepare.py
source $P/work/env.sh && "$PY" "$CLOUD_PACKAGE/tools/audit.py"
# Inventur und Pilotbindung (liest nur die eingefrorenen Bytes):
"$PY" $P/results/tools/inventory.py
# Laufkopie des Treibers wie in diesem Lauf anpassen (nur work/, dokumentiert):
patch -p0 -d $P/work/runtime/phase2/F/schranke < $P/results/tools/pilot/tree_driver_cloud.patch   # Pfade im Patch sind relativ zu schranke/
# Werkzeuge in die eigene Laufumgebung kopieren:
mkdir -p $P/work/fresh/tools $P/work/pilot && cp $P/results/tools/fresh/* $P/work/fresh/tools/ && cp $P/results/tools/pilot/*.sh $P/results/tools/pilot/*.py $P/work/pilot/
# Pilot-Sweep (Start-LPs) und Runde im Burns-Knoten:
$P/work/pilot/launch_driver.sh r.2.4.3 4 --i0_only --full r.2.4.3.5.0,r.2.4.3.5.4 --prefer r.2.4.3.5
# frische exakte Blattprüfung eines Knotens bzw. Dauerschleife für den Teilbaum:
$P/work/fresh/tools/fresh_cert.sh ft_f10_c3r2 f10_c3 r.2.4.3.6 I0
$P/work/fresh/tools/fresh_certloop.sh ft_f10_c3r2 f10_c3 r.2 r.2.4.3 1
# Struktur-Replay des Teilbaums nur mit frischen Quittungen:
"$PY" $P/work/fresh/tools/fresh_subtree_certify.py ft_f10_c3r2 f10_c3 r.2 r.2.4.3
```

## 11. Fortsetzung 05.10. abends: Recherche umgesetzt und Befunde einzeln geprüft (Stand 20:25 UTC)

Neustart nach Containerneustart (18:22): Treiber f10_c3 r.2 (par 2), r.1 (par 1, 19:16–19:57 pausiert für Tests) und
Prüfschleifen. Recherche: `results/recherche/RECHERCHE_2026-10-05.md`. Alle Tests unten sind Start-LPs (I0) mit den
Produktionsparametern (`work/prod/exp_*.sh`), also NUMERISCH; Ausschlüsse gelten erst nach frischer Python-/JS-Prüfung.

| Befund | Prüfung | Urteil |
|---|---|---|
| Bibliotheksartefakt als Ursache der Sättigung (f9_c4) | Mehr Spalten können den LP-Wert nur senken (Monotonie des Minimums, BEWIESEN, elementar). Gefilterter Import bricht M = need also nicht. | kein Nutzen |
| ECK_WAND_HOHE_NEIGUNG (+ Ecknormierung) an r.0.5.3.0 | 6 Kinder mit Satz gegen 6 Kinder ohne Satz (gleiche Teilung mid t 1680): Lücken −0,142/−0,053/−0,0003/+0,023/+0,026/−0,017 gegen −0,149/−0,044/−0,011/+0,022/+0,026/−0,022 | kein Zusatznutzen; die **Teilung** wirkt |
| **Teilung mid t 1680 an entarteten Knoten** | r.0.5.3.0 (Baum: int.ring t 1495, danach bis Tiefe 46 entartet, 69 offene Knoten): 4 von 6 Kindern bei I0 ausgeschlossen (66–244 CPU-s je Kind). r.0.6.2: 3 von 6 aus, Rest +0,002/+0,017/+0,021. r.0.5.3.1/.2: nur das Kind „alle steil“ aus, Rest +0,02…+0,08 | **nützlich** an r.0.5.3.0 |
| NACHBARWAND_NEIGUNG | braucht ein Wandquadrat der Nachbarwand in fester Lage neben dem Hug-Quadrat; das gebundene Modell faltet Klassen unabhängig | im gebundenen Modell nicht anwendbar |
| ZWEI_HOCHGENEIGTE / WAND_NEIGUNG_KAPAZITAET | Zählzeilen erst ab |t| ≥ 2/5 bzw. mit achsennahen Ecken je Wand; nicht gesondert gerechnet | offen, geringe Erwartung |
| **Eck-Normalform (ECK_BEGRADIGUNG, ab 17/100)** als Leerblatt | im Treiber (`NF_CORNER_K=1020`, Patch `results/tools/pilot/tree_driver_nf.patch`), Prüfer `results/tools/nf_leaf_check.py` | **nützlich**: q.0 8 Leerblätter, r.1 3 (darunter r.1.5.2.5.0–.2) |
| Kleddamag „ein Quadrat > 4,09°“ (GLOBAL_PROOF_ROUTE.md @17d1824) | Rechnung neu nachvollzogen: cos+sin bei t = 1/28 ist 839/785; U·839/785 < 5 exakt | BEWIESEN (elementar); als Leerblattregel `NF_TILT=1` eingebaut, noch nicht ausgelöst |
| Kleddamag 4,6601 / Guzhou R071 als Spalten | 4,6601 hat dieselben Orbits/Gewichte wie 4,66001; R071 ändert zwei Punktorbits | kein Nutzen (R071 außerdem nur Autorenangabe) |
| jlevy n17 (24 Zellen, Teilmuster W7/A/SW9/N1) | Übersetzung in Klassenprofile grundsätzlich möglich, bedingt auf deren Zertifikate | offen (Probe nötig) |
| Prüfung bündeln | Γ_k hängt nur von Gewichten und Klasse ab (verify-Ausgabe je Klasse) | möglich, nur bei gemeinsamen Gewichten; nicht umgesetzt |
| Nagamochi Lemma 1 (falsch) | keine Abhängigkeit in Quellen/Code | – |

**Ersatzteilbaum q.0 für f9_c4 r.0.5.3.0** (`ft_f9_c4/state/tree_f9_c4_q.0.json`). Gleiche Klassen wie r.0.5.3.0. Die
Bindung an den Hauptbaum über exakte Profilgleichheit ist noch zu dokumentieren. Erste Teilung mid t 1680, Treiber mit
`NF_CORNER_K=1020`. Stand 20:25: 3 Blätter ausgeschlossen (q.0.0 frisch exakt geprüft, Überschuss 122 128 163,
VERIFIZIERT-EXAKT; q.0.1, q.0.5 warten auf Prüfung), 8 Normalform-Leerblätter (Prüfer PASS), 9 offen/laufend. Die
Kinder mit gemischten Wandneigungen (q.0.3, q.0.4) werden nach einer Runde wieder exakt entartet. Erst die Eckteilung bei
1057 macht dort 4 von 5 Kindern leer.

**Muster in allen entarteten Knoten** (r.0.5.3.0 und hugR r.1.5.2.5.3): Jede Neigungsteilung schließt alle Kinder außer
dem achsennahen; dieses bleibt bei M = need. Im hugR-Burns-Knoten r.1.5.2.5.3 gilt das für mid.t1 bei 1680, hugR bei 1680
und die Ecken bei 620 (je ein entartetes Kind). Das passt zur bekannten Burns-Beinahe-Packung (L−T = 0,028) in diesem Ast.

**Urteil.** Keine Wurzel ist geschlossen. Neu und tragfähig sind zwei billige Bausteine: Normalform-Leerblätter
(BEWIESEN, Prüfer vorhanden) und die Wandneigungsteilung an entarteten Knoten (NUMERISCH, große Wirkung an
r.0.5.3.0). Der entartete achsennahe Rest bleibt die Lücke.

### 11.1 jlevy-Zellmuster (n17) an allen offenen Knoten (Stand 21:00 UTC)

Vorgehen (`results/tools/jlevy_cell_probe.py`, exakt rational, Daten `results/recherche/jlevy_probe/`):
- **Quelle:** jlevy/squares, PR #307, Kopf 1525d4e03.
- **Zellen:** Design `ring-3-voronoi-8-tabbed-unique`, 24 Zellen im Behälter U = 1169/250, aus
  `check_n17_capacity_one_cover.build_cover` ausgelesen.
- **Zugelassene verbotene Teilmuster:** W7, A, SW9, N1 samt allen D4-Bildern.
- **Einbettung:** Eine Packung in [0,T]² wird konzentrisch in [0,U]² gelegt.
- **Kandidatenzellen einer Klasse:** alle Zellen, die eines der 8 D4-Bilder ihrer Zentrumsbox treffen. Das ist eine
  Obermenge, also sicher.
- **Test:** Für jede 17er-Zellmenge mit zulässiger Zuordnung der Klassenquadrate wird geprüft, ob sie ein verbotenes
  Muster enthält.
- **Bedingung:** Ein Ausschluss wäre nur BEDINGT gültig, nämlich auf jlevys Zellkapazität und Musterzertifikate, die wir
  nicht nachgerechnet haben.

Ergebnis:
- Untersucht wurden 240 Knoten: die drei Wurzeln, alle offenen Knoten von f9_c4 r.0, f10_c3 r.1 und r.2 sowie q.0.
- **0 Knoten ausgeschlossen.** Je Knoten bleiben 28 368 bis 40 228 von 46 816 bis 77 520 Zellzuständen ohne verbotenes
  Muster.
- Grund: Unsere Klassen lokalisieren nur radial (Ecke, Wand, Ring, Kern), nicht entlang der Wand. Jede Ring- oder
  Kernklasse erreicht über die D4-Bilder 16 bzw. 8 Zellen. Die verbotenen Muster sind dagegen einseitige Ansammlungen
  (z. B. W7: Ecke SW, drei Westwandzellen, zwei Innenzellen) und werden durch keine Klassenvorgabe erzwungen.

Urteil:
- Im gebundenen Klassenmodell bringen die Zellmuster **keinen Nutzen**.
- Nutzbar wären sie erst in einem physisch lokalisierten Modell (Zellzustände statt Klassen). Das wäre jlevys globale
  Route mit 15 953 offenen Orbits, also kein billiger Weg.
