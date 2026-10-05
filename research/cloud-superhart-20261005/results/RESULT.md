# Cloud-Lauf f9_c4 r.0 / f10_c3 r.1 / f10_c3 r.2 – Bericht

Laufender Bericht der Cloud-Session vom 05.10.2026 (Beginn 13:49 UTC). Evidenzstufen: BEWIESEN / VERIFIZIERT-EXAKT /
NUMERISCH / VERMUTUNG / OFFEN. Diese Datei wird während des Laufs fortgeschrieben; der jeweils letzte Abschnitt
„Stand“ ist maßgeblich. **Keine der drei Wurzeln und keiner der drei Piloten ist geschlossen.**

Arbeitsbranch: `claude/serene-goodall-2h2lgf`. Er ist ein Fast-Forward des Auftragsbranchs
`cloud/superhart-f9c4-f10c3-r1-r2-20261005` (Commit `8225994c`). Gepusht wird nur auf den Arbeitsbranch der Session;
der Auftragsbranch bleibt unverändert und kann diesen Stand per Fast-Forward übernehmen.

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
- Nach der Anpassung: SHA-256 `ced7b53a…e8f8`.
- Änderungen:
  1. `TIMEF = []`, wenn `/usr/bin/time` fehlt. Das betrifft nur das Ressourcenprotokoll der Schritte.
  2. `--only PREFIX`: Nur Knoten unter dem Präfix werden gerechnet; alle anderen bleiben unberührt.
  3. `--i0_only`: nur Start-LP. Der Knoten bleibt `pending` mit gespeichertem I0-Zustand. Ein späterer normaler Lauf
     übernimmt diesen Zustand unverändert über `lp_step`.
- Teilungsregeln, LP und Prüfweg sind unverändert.

Weitere Dateien:
- Pilot-Umgebung `work/pilot/pilot_env.sh`: Sie sourct nur `work/env.sh` und übernimmt die eingefrorenen
  Suchparameter aus `ft_f10_c3r2/env.sh`, plus `RR_ZERO_STOP=6 RR_ZERO_TOL=5e-5`.
- Sicherung des Ausgangsbaums: `work/pilot/tree_f10_c3_r.2.snapshot.json`, SHA-256 `f5e559aa…61cb` wie im Manifest.

### 6.2 Messungen

(wird fortgeschrieben)
