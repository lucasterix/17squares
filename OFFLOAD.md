# Rechenaufgaben und Auslagerung (Stand 27.09.2026, ≈ 16:40 MESZ)

**Neu (16:20): n2 ist fertig.** Das Abdecken des Konfigurationsraums Würfel für Würfel mit einem lernenden Solver ist strukturell zu teuer: ≥ 3·10¹⁰ CPU-h schon für die Stufe 4,645. Daher ist O3 gestrichen und O4 zurückgestellt. Offen und lokal getestet werden zwei Gates: G-S (Master auf Klassenebene) und G-P (PB-Schnittebenen-Leiter). Details in `phase2/N/n2-cegar-arch/RESULT.md`.

Dieses Dokument listet **alle** Rechenaufgaben des 17squares-Programms. Zu jeder Aufgabe steht:
- wozu sie dient;
- mit welchem Werkzeug oder Löser sie gerechnet wird;
- der ungefähre Aufwand;
- ob sie lokal bleibt oder auf die Workstation geht.

Die Lead-Sitzung auf dem Mac pflegt dieses Dokument. Neue Auslagerungen entstehen nur über dieses Dokument.

---

## 0. Regeln für die Workstation

1. **Branches:**
   - `solo/offload` enthält die Aufgabenpakete; nur die Lead-Sitzung pusht dorthin.
   - Ergebnisse gehen auf den Branch `solo/offload-results` in den Ordner `results/<Aufgabe>/`.
   - `main` wird nie angefasst. Nichts wird veröffentlicht, nichts nach außen geschickt.
2. **Ablauf je Paket:** README lesen → `setup.sh` → `SMOKE_TEST.sh` → Lauf → Prüfskript → Ergebnisse committen → dem Nutzer Bescheid geben.
3. **Keine eigenen Forschungsentscheidungen.**
   - Parameter werden nur so geändert, wie das Paket-README es erlaubt.
   - Scheitert etwas, wird es genau protokolliert, nicht umgangen.
4. **Rückgabe:**
   - `RESULT.json`, die Logs, die Zertifikate und `SHA256SUMS`;
   - dazu Plattform, Compiler- und Python-Versionen, Kernzahl und Laufzeit.
5. **Vertrauen:** Jedes zurückgegebene Zertifikat wird auf dem Mac mit dem unabhängigen Prüfer nachgerechnet, bevor es zählt. Die Deutung der Ergebnisse bleibt in der Lead-Sitzung.
6. **Weitergabeverbot:** Dateien aus jlevys Repository dürfen nicht weitergegeben werden. Die Pakete enthalten keine.

---

## 1. Entscheidungsregel: lokal oder Workstation

**Lokal bleibt**, was
- Methoden entwickelt: neue Zertifikate, neue Sätze, Solver-Architektur;
- Zwischenergebnisse liefert, die innerhalb von Stunden den nächsten Forschungsschritt steuern;
- während des Laufs Urteilsvermögen braucht.

**Auf die Workstation geht**, was
- eine feste Spezifikation hat (eingefrorener Code, feste Eingaben, festes Abnahmekriterium);
- lange läuft;
- danach nur noch geprüft und gedeutet werden muss.

**Präzisierung des Auftrags:**
- Ausschlaggebend ist nicht „wichtig oder unwichtig“, sondern „Forschungsschleife oder Produktionslauf“.
- Nach der Regel „nur Unwichtiges auslagern“ könnten die größten wichtigen Läufe (O3, O5) nie rechnen: Sie brauchen 10³ CPU-h und mehr, der Mac hat 10 Kerne.
- Diese Läufe gehen also auch auf die Workstation, sobald ihre Spezifikation feststeht. Deutung und Folgeentscheidungen bleiben lokal.

---

## 2. Übersicht aller Rechenaufgaben

### 2.1 Lokal, laufend (Forschung)

| ID | Aufgabe | Wozu | Werkzeug / Löser | CPU-h | Stand |
|---|---|---|---|---|---|
| n2-cegar-arch | lernendes Abstraktionsverfahren (CEGAR) über Winkelintervallen, Kostenmodell | entscheidet, ob der Solver-Pfad den Winkelraum abdecken kann | HiGHS-MIP als Master; z3/cvc5 und eigenes Winkelintervall-Orakel | 5,4 | **fertig 16:19: NO-GO für globales Abdecken; GO für die Zertifikats-Infrastruktur** |
| n5-gs-classmaster | Gate G-S: Master auf Klassenebene mit lokalen geometrischen Klauseln | einziger verbliebener Kandidat für die Oberschicht aus Programm N | MIP-Master (HiGHS), lokales Orakel (C++-LP oder cvc5), Klauseln aus le6 | ≤ 10 | läuft bis ≈ 01:30 |
| n5-gp-pbladder | Gate G-P: PB-Schnittebenen-Leiter (Zählen × Besetzung × Klassen) | neuer Rekord s₁₇ > T > 4,640020, mit VeriPB-Beweis | pb_ladder, S8-Ladungsmotor, HiGHS, RoundingSat/Exact + VeriPB | ≤ 10 | läuft bis ≈ 01:30 |
| n4-portfolio | Solver-Vergleich auf den n1-Instanzen, Cube-and-Conquer-Skalierung, dReal-Pilot | wählt Löser und Einstellungen für O3 | Yices2, MathSAT5, OpenSMT2, SMTInterpol, z3, cvc5, SCIP (exakt), dReal | ≤ 25 | läuft bis ≈ 22:25 |
| le6-cluster-cuts | Nahfeld-Lemmas als Schnitte im CEGAR-Orakel | könnte den Exponenten senken, nicht nur eine Konstante | n2-Orakel plus g10-Tabellen (höchstens 2 Quadrate + Wand), neue Dreier-Tabellen | ≤ 6 | läuft |
| le5a-e1-angular | E1-Winkellücke (W* bis 0,03 rad) | Übergabe vom Solver an das E1-Endspiel | exakte LP-/Intervall-Zertifikate (S1.3/S1.6-Motoren), Beweis in LaTeX | ≤ 8 | läuft |
| le5b-e1-outside | E1 außerhalb des Typs (8\|7-Wort, φ₇ < 5°, θ ∉ [10°, 80°]) | Vollständigkeit des E1-Endspiels | S1.6-/S4.2-Motoren | ≤ 8 | läuft |
| le1-arch | Cantrell-Doppelbogen: 80 offene Gradpaare | Endspiel vollständig | g4b-Bisektor-Motor mit neuem lokalem Treiber und Prüfer | ≤ 6 | läuft |
| le2-m2b | M2 Region B (Nabe 33°–39,5°) | Endspiel vollständig | S4.2-Motor mit vollem M2-Wort | ≤ 8 | läuft |
| le3a/le3b-types | sechs offene Stufe-1-Typen | Endspiel bis U + 0,01 | S4.2-Motor mit Bisektorzeilen; mehrere Basen an Beckenkreuzungen | ≤ 10 je | läuft |
| le4-atlas-exact | exakte Beckenzuordnung der 68 Stufen | verbindet den Atlas exakt mit den Sätzen | Intervall-Politur (mpmath, python-flint) | ≤ 3 | läuft |
| le7-transit | Übergangszonen zwischen Becken | neue lokale Frage, Benchmark B-g1 | Pfadmethoden (FLOAT), danach Kandidatensätze | ≤ 4 | läuft |
| rv-bisector | Review des Bisektor-Werkzeugs durch das zweite Modell (Fable) | Korrektheit der L3-, Cantrell- und M2-Sätze | Nachrechnen der Prüfer, eigener Stichprobenprüfer | ≤ 2 | läuft |
| S5 | Auswertung der Blindsuche C (Pfadpolitur) | FLOAT-Indiz für die Vollständigkeit des Atlas | eigener Polierer | Rest offen | läuft seit 26.09., niedrige Priorität |

### 2.2 Workstation, jetzt

| ID | Aufgabe | Wozu | Werkzeug / Löser | CPU-h | Stand |
|---|---|---|---|---|---|
| **O1** | **L3-Tal: 203 Gradzellen** | schließt den L3-Typ für alle Neigungen in [10°, 80°]² (Fenster 0,1°) | **kein SMT.** Intervall-Branch-and-Bound mit exakten LP-Dualzertifikaten (S4.2-Kalkül, Bisektorzeilen). Primär: Python mit python-flint (arb) und HiGHS; Prüfer: C++17 mit Außenrundung | ≤ ≈ 110 gemessen, adaptiv weniger | Paket `O1-l3-valley/` |
| **O2** | **Replikation aller unabhängigen Prüfer** | Plattformunabhängigkeit der exakten Ergebnisse (Rundungsmodi, Compiler); nötig für die Veröffentlichung | vorhandene Prüfer: Rust, C++17, Python mit mpmath/python-flint | Schätzung im Paket | Paket `O2-replication/`, Daten als Release-Anhang |

### 2.3 Workstation, später (bedingt)

| ID | Aufgabe | Wozu | Werkzeug / Löser | CPU-h | Bedingung |
|---|---|---|---|---|---|
| ~~O3~~ | ~~Festprofil-SMT-Läufe (E1, Burns, S007 bei U − 10⁻⁴)~~ | **gestrichen (27.09., 16:20):** n2 zeigt, dass das Abdecken Würfel für Würfel strukturell scheitert (≥ 3·10¹⁰ CPU-h schon für die Stufe 4,645). Festprofil-Läufe dienen nur noch als Endspiel-Werkzeug für wenige Restprofile, nicht als Kalibrierung. | — | — | entfällt |
| O4 | Fensterverbreiterung bewiesener Typen: Burns 0,15° (zweite Hälfte), h-Wort Region C bei 3/20, L3-/Cantrell-Schnittstellenboxen 0,2°–1,5° | Fenster an die Auflösung des Solvers anpassen (Synthese K6) | Motoren von S4.2, g4a und g4b | 10–100+ | zurückgestellt: n2 findet keinen globalen Abdeckungsweg, für den breite Fenster nötig wären; erst wieder bei einer neuen Oberschicht (Gate G-S) |
| O5 | Abdeckungs-Produktionsläufe je Klasse | der eigentliche Vollbeweis-Rechenlauf | Architektur aus n2 und le6 | offen | nur wenn n2 und le6 zeigen, dass der Winkelraum beherrschbar ist |
| O7 | Produktionsschleife der PB-Leiter (Gate G-P): Bündelentwurf parallel, ≈ 5 CPU-min je Bündel | neuer Rekord s₁₇ > T > 4,640020 möglich (VeriPB-Beweis) | pb_ladder aus n2, S8-Ladungsmotor, HiGHS; PB-Löser mit VeriPB-Protokoll | 10–100 | nur wenn n5-gp-pbladder lokal ein Go liefert (bis ≈ 01:30) |
| O6 | neue untere Schranke per Besetzung und Ladungsbündel (h7) | im Wettrennen sichtbar, für den Vollbeweis nachrangig | g8-DP, g9-Bündel, Knoten-LPs (HiGHS, exakte Nachrechnung) | ≤ 30 | Entscheidung des Nutzers (Welle H, Option 1) |

### 2.4 Nicht mehr rechnen (kein Erkenntnisgewinn)

- LP-Zellbaum ohne Lernen (Stil S2.3): durch n1 überholt, Lernen bringt 3–4 Größenordnungen.
- Fortsetzung der Blindsuche C: Die Synthese findet keinen Informationsgewinn.
- KKT-Aufzählung (g5): ≈ 10³³ Kandidaten.
- SIX-TILT per Ladung und FULL-RING-V: Es gibt exakte Obstruktionen.
- Weitere Knotentest-Varianten im LP-Zellbaum.

---

## 3. Aufgaben im Detail

### O1: L3-Tal (Paket `O1-l3-valley/`)

- **Ausgangslage (g4b):**
  - Der L3-Taschentyp ist auf 4 697 von 4 900 Gradzellen von [10°, 80°]² bewiesen, mit Fenster 0,1°.
  - Übrig sind 203 Zellen des H_L3-Tals mit FLOAT-Marge ≤ 0,0063. Der Bisektor-Lauf hat sie wegen einer Frist nie versucht.
- **Verfahren:** adaptive Wurzeln, alle mit Fenster 0,1° und dem Ziel aus g4b.
  - 1°-Wurzel mit Knotendeckel;
  - wenn gedeckelt: 4 × ½°;
  - wenn weiter gedeckelt: 16 × ¼°, gemessen 107–127 CPU-s je Viertelzelle.
  - Danach: Zusammenführen, C++-Prüfer, Negativkontrollen.
- **Erwartung:** Alle Zellen schließen, weil die Marge positiv ist.
  - Eine offen bleibende Zelle ist eine echte Information, nämlich eine mögliche Lücke im L3-Familiensatz. Sie wird gemeldet, nicht umgangen.
- **Abhängigkeit:** Der Bisektor-Motor wird gerade geprüft (rv-bisector, bis ≈ 20:45).
  - Bei einem schweren Befund wird O1 nach der Reparatur wiederholt.
  - Die Rechnung lohnt sich trotzdem jetzt, weil die Workstation frei ist.

### O2: Replikation (Paket `O2-replication/`)

- **Umfang:** Alle unabhängigen Prüfer der exakten Ergebnisse laufen auf einer anderen Plattform: LOCAL-E1, SEMI-E1, Taschen-Fenster, offener E1-Typ, Burns (S4.1, S4.2), h-Wort/M2, L3/Cantrell, lokale Tabellen, FOUR-TILT, Klassenzählsätze, CENTRAL-FAR/AOF-count, Kleddamag-Replay.
- **Daten:** Die Zertifikate kommen als Release-Anhang, nicht ins Git.
- **Ergebnis:** `REPLICATION_RESULT.json` je Prüfer mit Soll- und Ist-Exitcode, Plattform und Versionen.
- **Erwartung:** Alles grün. Eine Abweichung wäre ein ernster Befund, zum Beispiel ein Rundungsmodus, den der Compiler wegoptimiert.

### O3: Festprofil-SMT (Spezifikation folgt)

- **Vorläufiges Verfahren:** SMT über linearer Arithmetik mit Fallunterscheidungen (QF_LRA).
  - Kodierung: Bei festen Winkeln heißt „zwei Quadrate überlappen nicht“, dass eine von 8 linearen Trennbedingungen gilt (Trennachsen-Satz). Die Daten sind nach außen gerundete Dyadik 2⁻²⁰, damit die Aussage sicher ist.
  - Löser: der N4-Sieger, Basis cvc5.
  - Parallelisierung: Cube-and-Conquer, das heißt Aufteilen nach den ersten k Trennentscheidungen oder nach Belegungsmustern der Kacheln, dann die Teilwürfel parallel lösen.
  - Beweis: UNSAT-Nachweis per cvc5-Beweisausgabe; die Theorie-Lemmata (Farkas) werden exakt nachgerechnet.
- **Aussagekraft:** Ein Festprofil-Lauf beweist nur dieses Winkelprofil (± 2⁻²⁰).
  - Er dient der Kalibrierung, also der Frage, ob die Kostenprojektion im echten Maßstab hält.
  - Er ist kein Teil des Vollbeweises, solange n2 das nicht ändert.

### O4: Fensterverbreiterung (bedingt)

Nur wenn n2s Kostenmodell zeigt, dass breitere Fenster die Solver-Kosten entscheidend senken. Kandidaten:
- Burns 0,15° (zweite Hälfte);
- h-Wort Region C bei w = 3/20 (≈ 1,3 CPU-h);
- die FLOAT-Schnittstellenboxen von L3 (Q3 0,8°, sonst 1,5°) und Cantrell (Q3, Q4 0,2°, sonst 1°).

---

## 4. Prüfung des Auftrags: Ergibt die Auslagerung Sinn?

**Ja, für O1 und O2.** Die 10 Kerne des Mac sind mit Forschungsagenten ausgelastet. Das L3-Tal allein würde ihn bis zu 11 Stunden vollständig belegen und die Forschung um diese Zeit verzögern.

**Rechenzeit ist derzeit nicht der Engpass.**
- Der kritische Pfad ist die Oberschicht K3, also die Typ-Erzwingung. Das ist eine Forschungsfrage, keine Rechenzeitfrage (Synthese §4.1).
- Die Workstation erhöht die Erfolgswahrscheinlichkeit heute nicht direkt. Sie vervollständigt das Endspiel und macht die Ergebnisse belastbarer.
- Ihre große Rolle kommt erst mit den Produktionsläufen (O3, O5), falls sich der Solver-Pfad bewährt.
- Daraus folgt: Die Workstation wird vorerst nicht dauerhaft ausgelastet sein. Das ist kein Mangel. Rechnen um des Rechnens willen würde vom Ziel ablenken.

**Wissenslücke: Das Risiko ist gering, wenn fünf Punkte gelten.**
1. Code und Spezifikation entstehen hier und sind per Commit festgeschrieben.
2. Die Läufe liefern strukturierte Diagnosen, nicht nur bestanden oder nicht bestanden. Wichtig sind gedeckelte Zellen, Knotenzahlen und Raten.
3. Jedes Zertifikat wird hier unabhängig nachgeprüft.
4. Die Deutung bleibt in der Lead-Sitzung.
5. Auf der Workstation werden keine Forschungsentscheidungen getroffen.

**Zielverlust: Das Risiko ist gering, wenn die Liste geschlossen bleibt.** Neue Auslagerungen gibt es nur über dieses Dokument, und nur, wenn sie eine konkrete Frage des Beweisprogramms beantworten.

---

## 5. Ablauf auf der Workstation

```
git clone --branch solo/offload --single-branch https://github.com/lucasterix/17squares.git 17sq-offload
cd 17sq-offload/O1-l3-valley                 # README.md lesen
bash setup.sh && bash SMOKE_TEST.sh          # erst wenn grün: Lauf starten (Befehle im README)
# nach dem Lauf: check.sh, dann Ergebnisse nach results/O1-l3-valley/ auf Branch solo/offload-results committen und pushen
```

**Prompt für eine Claude-Sitzung auf der Workstation** (optional):

> Du rechnest Aufgabenpakete des 17squares-Projekts ab. Repository lucasterix/17squares, Branch `solo/offload`. Lies `OFFLOAD.md` im Wurzelverzeichnis des Branches (Regeln §0) und das README des Pakets. Arbeite genau nach README: setup, Smoke-Test, Lauf, Prüfung. Triff keine Forschungsentscheidungen und ändere keine Parameter außer den im README erlaubten. Committe die Ergebnisse nach `results/<Paket>/` auf Branch `solo/offload-results`. Fasse `main` nie an, veröffentliche nichts. Melde Abweichungen genau.
