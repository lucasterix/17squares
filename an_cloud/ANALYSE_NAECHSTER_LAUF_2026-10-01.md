<!-- Kopie aus 17squares-solo/phase2/F/nextrun/ANALYSE_2026-10-01.md (Mac, Fork-Workspace); Skripte und JSON-Ergebnisse liegen dort. -->

# Warum Schritt 2a/2b nicht geschlossen wurde – und wie der nächste Lauf bezahlbar wird

Fork, 01.10.2026, ab 10:30 MESZ. Auftrag des Nutzers: „mit allen Daten herausfinden, warum wir es nicht geschafft haben, die Familien zu schließen; was man im nächsten Run machen könnte, damit alles bezahlbar wird“.

**Datenstand:**
- Gesicherte s17-Zustände vom 01.10. 10:13: 12 Familien, darunter f10_c0 mit der neuen Methode.
- Mac-Live-Klon von local-results, Stand 00:05: f6_c0, f9_c0, f11_c0, f10_c3, f10_c4.
- Mac-Lauf f10_c1 mit der neuen Methode, bis 10:45.
- Alle Fork-Auswertungen: degen, lowf, probe, theo, cellcap, fracsplit, grb, LOESUNG_2026-10-01.

**Skripte** (in diesem Ordner): `famanalysis.py`, `branching.py`, `pathstats.py`, `f10c0_compare.py`. Ergebnisse: `fam_*.json`, `branch_fam.json`, `path_fam.json`.

**Evidenzstufen:** Alle Zahlen sind NUMERISCH (Float-Werte der B&B-Läufe), sofern nicht als BEWIESEN markiert. Schätzungen sind als VERMUTUNG markiert.

**Einheit:** 1 s17-Tag = 48 Kerne × 24 h = 1 152 CPU-h.

## 0. Kurzfassung

1. **Bilanz:**
   - In den aktuellen Bäumen stecken ≈ 1 330 CPU-h.
   - 27 Wurzelfälle sind fertig und haben zusammen nur 9 CPU-h gekostet.
   - 42 begonnene Wurzelfälle sind nicht fertig; auf sie entfallen 1 325 CPU-h (99,3 %). 38 weitere sind noch unberührt.
   - Die 12 teuersten offenen Wurzelfälle tragen 84 % der CPU. Vollständig geschlossen ist nur f6_c0.
   - Die Kosten je Wurzelfall sind binär: Entweder er schließt an oder nahe der Wurzel für ≤ 3 CPU-h, oder es entsteht ein Baum ohne absehbares Ende.
2. **Hauptursache: An den harten Wurzeln ist die Relaxation zu schwach, und Teilen gleicht das kaum aus.**
   - Punkt-CG an der Wurzel sättigt bei einer Lücke von +0,08 … +0,24. Das gilt für 13 von 21 gemessenen f10-Wurzelfällen.
   - Eine Teilung senkt die Lücke der offenen Kinder im Mittel nur um 0,003–0,026 (alte Methode) bzw. 0,015–0,09 (neue Methode, oben, mit abnehmender Tendenz).
   - Das bedeutet 10–30 Ebenen bei 2–5 Kindern je Teilung, also 10³–10⁹ Knoten auf einzelnen Pfaden.
3. **Zweite Ursache: Die Normierung sättigt (M = need exakt).**
   - Rund 400 CPU-h (30 %) liegen in Teilbäumen unter einem exakt entarteten Knoten: f7_c4 97 %, f9_c4 96 %, f6_c4 71 %, f10_c4 61 %, im neuen f10_c0-Lauf 48 % (r.13).
   - In diesem Bereich zeigt die Lücke nichts an. CG mit der üblichen Bepreisung bleibt wirkungslos, und die Teilung wird blind gewählt.
4. **Die neue Methode wirkt nur unterhalb einer Schwelle.**
   - In f10_c0 schlossen alle 7 Wurzelfälle mit CG-Grenze ≤ +0,023 für zusammen 6,6 CPU-h.
   - Die 8 übrigen (Grenze +0,04 … +0,14) verbrauchten im neuen Lauf (6,5 h) ≈ 260 CPU-h, ohne dass einer fertig wurde. Die Front wuchs auf ≈ 730–800 offene Knoten.
   - Ein Knoten kostet jetzt im Median 348 s statt 115 s.
5. **Die Organisation hat zusätzlich gekostet:** Tiefensuche in einem einzigen Wurzelfall, keine Triage, keine Budgets, der Kettenfehler und Frühabbruch-Werte. Sie ist aber nicht der Hauptgrund.
6. **Ohne stärkere Relaxation ist nur der leichte Teil bezahlbar:**
   - Triage der ≈ 182 offenen Wurzelfälle: 100–150 CPU-h.
   - Schließen der billigen Fälle: 200–600 CPU-h.
   - Zusammen < 1 s17-Tag.
   - Der harte Kern (≈ 55–110 Wurzelfälle) kostet ≈ 3 000–50 000 CPU-h, mit schwerem Schwanz nach oben (VERMUTUNG).
7. **Für „alles bezahlbar“ muss die Relaxation an den harten Wurzeln um ≈ 0,1–0,25 stärker werden als Punkt-CG.**
   - Das ist die Messlatte für jede neue Idee.
   - Prüfbar ist sie mit einem Pilot von ≤ 10 CPU-h an 5 Wurzeln, bevor man in die Breite rechnet.

## 1. Befunde

### 1.1 Die Kosten liegen fast vollständig in nicht fertigen Wurzelfällen

| Familie | Wurzelfall | CPU-h | Knoten | offen | kumuliert |
|---|---|---:|---:|---:|---:|
| f10_c1 | r.5 | 232,4 | 6 927 | 175 | 17 % |
| f10_c2 | r.2 | 155,3 | 3 901 | 113 | 29 % |
| f10_c0 | r.13 (neue Methode) | 147,1 | 1 721 | 305 | 40 % |
| f6_c4 | r.0 | 105,1 | 784 | 24 | 48 % |
| f9_c4 | r.0 | 78,0 | 1 572 | 67 | 54 % |
| f7_c4 | r.0 | 74,6 | 2 104 | 132 | 59 % |
| f10_c4 | r.0 | 73,8 | 1 765 | 35 | 65 % |
| f11_c2 | r.1 | 67,3 | 1 957 | 78 | 70 % |
| f10_c3 | r.0 | 64,6 | 1 494 | 43 | 75 % |
| f9_c3 | r.0 | 42,0 | 1 507 | 189 | 78 % |
| f10_c2 | r.0 | 40,0 | 1 068 | 118 | 81 % |
| f11_c2 | r.3 | 35,7 | 1 022 | 30 | 84 % |

- Alle 27 fertigen Wurzelfälle kosteten je ≤ 2,6 CPU-h.
- Kein Wurzelfall mit mehr als 31 Knoten ist je fertig geworden.

### 1.2 Die Relaxation hat an der Wurzel eine harte Grenze

Wurzel-CG der neuen Methode. Pro Runde sinkt die Lücke um immer weniger; die Grenze ist geometrisch aus den letzten zwei Rundengewinnen extrapoliert (VERMUTUNG für den Grenzwert, die Runden selbst sind NUMERISCH).

| Wurzelfall | Lücke M0 → Runden | Grenze ≈ | Ergebnis |
|---|---|---:|---|
| f10_c1 r.0 | +0,186 → +0,004 → −0,079 | −0,15 | zu an der Wurzel |
| f10_c0 r.6 / r.2 / r.9 | z. B. +0,256 → +0,089 → +0,006 | −0,08 … −0,03 | zu, 1–10 Knoten |
| f10_c0 r.3 | +0,271 → +0,131 → +0,070 | +0,023 | zu, 31 Knoten, 2,6 CPU-h |
| f10_c1 r.1, f10_c0 r.12, r.4 | | +0,03 … +0,05 | offen, 16–28 offene Knoten |
| f10_c0 r.13, r.10, r.11, r.7, r.14, r.8 | z. B. r.8: +0,326 → +0,213 → +0,169 | +0,08 … +0,14 | offen; r.13 hat 1 721 Knoten |
| f10_c1 r.4, r.2, r.3, r.7, r.6, r.9, r.8 | z. B. r.9: +0,441 → +0,329 → +0,277 → +0,253 | +0,11 … +0,24 | offen |

Ursache, nach den Vorbefunden:
- Die Level-1-Ladungen (Kleddamags System) haben global eine Grenze von ≈ 4,66–4,67 < U, begrenzt durch fraktionale Wandreihen (Cloud-REPORT, Befund A/B).
- Die Duale ist über viele Lagen verschmiert, z. B. 4 Innenringquadrate auf 241 Lagen mit ≤ 0,15 Masse je Lage (D2).
- Punkt-Sites können Cliquen ohne gemeinsamen Punkt nicht abschneiden. In der Dualpackung tragen echt überlappende, orientierungsabhängige Cliquen 1,53–1,58 statt ≤ 1 (cellcap).
- Die Geometrie ist dagegen nicht knapp: Der Zensus findet an den harten Knoten nichts unter L = 4,82.

### 1.3 Teilen bringt pro Ebene fast nichts

- **BEWIESEN (LP-Dualität, degen §9, fracsplit §3.2):** Das Kind (j, n−j) behält den Elternwert, sobald eine optimale Eltern-Duale links die Masse j tragen kann. Die optimale Dualseite ist breit (≥ 1), deshalb findet fast jeder Schnitt ein solches Kind.
- **Fortschritt je Ebene für offene Kinder** (Lücke Eltern − Kind, alle Familien):

  | Eltern-Lücke | alt: Anteil Δ = 0 | alt: mittleres Δ | neu (f10_c0): mittleres Δ |
  |---|---:|---:|---:|
  | 0 … 0,02 | 34 % | +0,003 | – |
  | 0,02 … 0,06 | 19 % | +0,007 | +0,015 |
  | 0,06 … 0,12 | 18 % | +0,008 | +0,020 |
  | 0,12 … 0,20 | 15 % | +0,011 | +0,045 |
  | 0,20 … 0,30 | 12 % | +0,026 | +0,093 |

- **Neuer f10_c0-Lauf, Median-Lücke der Teilungsknoten je Tiefe:** +0,102 (Tiefe 2) → +0,075 (4) → +0,061 → +0,058 → +0,056 → +0,049 (8). Ab Tiefe 4 sinkt sie also nur noch um ≈ 0,007 je Ebene.
- **Harter Pfad f10_c2 r.0 (CG und Erbe auf jeder Ebene):** −0,057, −0,030, −0,009 je Ebene, Grenzwert ≈ +0,15.
- **Strong Branching:** Kein Schnitt senkt das schlechteste Kind um mehr als ≈ 0,01 (f10_c2 r.0, f10_c1 r.1).
- **Kinder je Teilung:** 2 (n = 1) bis 5,4 (n ≥ 4). Davon bleiben je Teilung 0,5 (y-int n1) bis 1,9 (t-mid n≥4) offen.
- **Folge:** Bei Lücken von 0,1–0,3 braucht man 10–30 Ebenen. probe fand einzelne Pfade mit 10⁴ bis 3·10⁹ geschätzten Knoten.
- **Wo die CPU liegt:** 90 % in Knoten, in denen noch eine Klasse ≥ 3 Quadrate hat; 0,0 % in Knoten mit lauter n = 1. Die Bäume erreichen die feine Ebene also nie. Das geometrische Orakel B1 (schließt n = 1-Knoten in 0,2 s, exakt) hilft deshalb nicht.

Hinweis zur Methodik: Mittelt man die offenen Kinder je Teilung über einen fertigen Baum, kommt immer ≈ 1 heraus, weil die Zählung das erzwingt. Diese Zahl ist deshalb hier kein Befund. Aussagekräftig sind nur der Fortschritt je Ebene und die Wurzelgrenzen.

### 1.4 Die Normierung sättigt (M = need exakt)

- **Mechanismus (BEWIESEN für c = 4, degen §1):** Bei Normierung auf ein Eckstück ist der Zählvektor zulässig, also gilt M ≤ need an jedem Knoten. M = need bedeutet dann nur „nicht ausgeschlossen“ und verdeckt den echten Abstand (f7_c4 r.0.6.4.2: renormiert +0,207).
- **Dasselbe bei den Hug-Klassen an der Grenze des Eckzonen-Lemmas** (NUMERISCH):
  - In f10_c0 r.13 (hugL = 3, hugR = 1, also hL + hR = 4) wandert die Normierung in Tiefe 8 auf hugL (n = 3).
  - Der Elternknoten hatte +0,084, das Kind steht exakt bei 0. Danach zeigen 569 Teilungen M = 3,0000, vor und nach der CG-Runde (cg_M0 3,0000 → M 3,0000).
  - Ketten von t-Teilungen bei 1243/1553/1727 laufen bis Tiefe 30.
- **CPU in Teilbäumen unter einem exakt entarteten Knoten:**

  | Familie | CPU-h im Bereich | Anteil |
  |---|---:|---:|
  | f7_c4 | 72,4 | 97 % |
  | f9_c4 | 74,6 | 96 % |
  | f6_c4 | 74,1 | 71 % |
  | f10_c4 | 45,0 | 61 % |
  | f10_c0 (neue Methode) | 120,8 | 48 % |
  | übrige | ≤ 7 je Familie | ≤ 4 % |
  | **Summe** | **≈ 400 von ≈ 1 330** | **30 %** |

- In diesem Bereich haben 88–98 % der offenen Kinder exakt Δ = 0.
- Testkopf für den Fix: f10_c0 `r.13.5.1.0.5.3.5.2` mit 1 440 Knoten, 147 offen, 116,6 CPU-h.

### 1.5 Neue Methode im Produktionstest

**f10_c0 auf s17**, 03:43–10:13 MESZ, 40 Worker, 254 CPU-h:
- 7 von 15 Wurzelfällen sind fertig: r.0, r.1, r.2, r.5 und r.9 an der Wurzel, r.3 mit 31 und r.6 mit 10 Knoten. Zusammen 6,6 CPU-h.
- Die 8 harten Wurzelfälle sind nicht fertig:

  | Wurzelfall | Knoten | offen | CPU-h |
  |---|---:|---:|---:|
  | r.4 | 52 | 19 | 4,3 |
  | r.7 | 107 | 59 | 15,3 |
  | r.8 | 154 | 84 | 18,8 |
  | r.11 | 180 | 88 | 22,3 |
  | r.12 | 63 | 28 | 10,2 |
  | r.13 | 1 721 | 305 | 147,1 |
  | r.14 | 185 | 105 | 16,6 |

  r.10 wurde gestutzt: davor +0,361 → +0,126 nach drei CG-Runden, 600 Orbits.
- Die offenen Knoten stiegen von 53 auf ≈ 800 (nach 5 h) und standen am Ende bei ≈ 730.
- Knotenkosten (alte CG-Ära gegen neu): Median 115 s gegen 348 s, Mittel 180 s gegen 507 s, Blätter 204 s gegen 451 s.

**f10_c1 auf dem Mac**, ab 03:40, 2 Worker:
- 9 Wurzelfälle neu gerechnet: 1 an der Wurzel zu (r.0), die übrigen 8 mit Grenze +0,03 … +0,24.
- Die offenen Knoten stiegen von 228 auf 375.

**Urteil:** Die A/B-Ersparnis von −94 % betraf Teilbäume, deren Wurzel CG schließt. Für Wurzelfälle über der CG-Grenze macht die neue Methode die Knoten teurer, ohne den Baum zu beenden.

### 1.6 Organisation und Fehler (Zusatzkosten, nicht Hauptursache)

- **Tiefensuche statt Triage:**
  - f10_c1 steckte 232 von 234 CPU-h in r.5, die anderen 9 Wurzelfälle waren unberührt.
  - In f10_c0 waren vor der Fork 12 von 15 Wurzelfälle unberührt (theo).
  - Es gab weder Budgets noch Abbruchregeln je Wurzelfall.
- **Kettenfehler** (vor dem Fix 29./30.09.): Plateau-Anteil 12–90 % in den betroffenen Ären (fracsplit §2).
- **Frühabbruch-Werte:** Die angezeigten Lücken waren an Teilungsknoten nur halb so groß wie konvergiert (+0,25 statt +0,44). Die CG-Schwelle 0,12 griff deshalb an den falschen Stellen.
- **Phase 1 der Fork-Produktion ohne Wurzel-CG:** 12 Wurzelfälle mussten neu gerechnet werden.
- **Betrieb:** DFS-Verhungern der Wurzelfälle (TOP_FIRST-Fix), mehrere Neustarts, ein OOM auf s17b, f7_c4 pausiert.

## 2. Was nachweislich nicht hilft

- **Andere Teilungswahl oder Strong Branching:** Das schlechteste Kind bleibt beim Elternwert, Abstand ≤ 0,01. Die frac-Regel brachte nur den Ersatz von STAGNANT (−29 % an einem Mini-Baum).
- **Kapazitätszellen mit festem Gitter:** 0,0000. Runde Regionen: 0,0001–0,018, nicht zertifiziert (cellcap).
- **Vorhandene globale Sätze:** ≈ 1×; an der heutigen Front feuern sie an 0 offenen Knoten (theo).
- **Mehr CG-Runden an der Wurzel:** Der Gewinn halbiert sich je Runde, z. B. 0,112 → 0,052 → 0,024 bei f10_c1 r.9.
- **Billige Familien weglassen oder vorziehen:** < 1 % der Rechnung (lowf).
- **Schnellerer LP-Löser:** LP_TUNE bringt 1,22×, weiterer Rechentechnik-Rest ≈ 1,3–1,5× (grb, theo).

## 3. Plan für den nächsten Lauf

Grundsatz: erst messen und sortieren, dann nur das rechnen, was nachweislich billig ist. Der harte Kern wird erst gerechnet, wenn eine stärkere Relaxation die Messlatte erreicht.

### 3.0 Vor dem Lauf: Code und Tests (1–3 Arbeitstage, ≤ 30 CPU-h)

1. **Neue Methode als Standard:** CG oben + Vererbung + TOP_FIRST + adaptive Wurzelrunden (code_adapt). Belegt durch A/B −94 % an 3 Teilbäumen, exakt PASS, und durch die Produktion (7/15 Wurzelfälle billig zu).
2. **Sättigungs-Fix.** Die Normierung nie auf eine Klasse legen, die an ihrer Zählgrenze sitzt: Eckstücke bei c = 4 und Hug-Klassen bei hL + hR = 4 − c. Stattdessen die größte nicht gesättigte Klasse.
   - Gültig, weil das Blattzertifikat normierungsfrei ist (D5).
   - Damit werden Lücke, Duale, CG-Bepreisung und Vererbung wieder informativ.
   - Bausteine: `degen/patch/degen_renorm_on_cg.diff` (renormiert bepreiste CG: 0,225 → 0,124 → 0,076 → 0,055 → 0,044 an f7_c4 r.0.6.4.2), `DEGEN_CORNER_FIRST` in `degen/code_v2` (ungetestet).
   - A/B-Tests mit exakter Zertifizierung der neuen Blätter:
     - f10_c0 `r.13.5.1.0.5.3.5.2` (Produktion 1 440 Knoten, 116,6 CPU-h);
     - f9_c4 r.0.7.7.1.0.4.4.4.4.3.2.0 (849 Knoten);
     - f7_c4 r.0.6.4.2.
   - Erwartung (VERMUTUNG): Der Kopf zeigt wieder ≈ +0,08 statt 0 und schließt wie die Teilbäume oben mit 1–30 Knoten.
3. **Triage-Treiber:** Breitensuche über alle Wurzelfälle. `lowf/code/lowf_bfs.py` existiert.
   - Je Wurzelfall: konvergiertes LP, CG-Runden, bis der Gewinn < 0,02 fällt, dann die extrapolierte Grenze.
   - Ausgabe: Tabelle mit Wurzelfall, Grenze und Klasse A/B/C.
4. **Budget und Kostenschätzer:**
   - Budget je Wurzelfall, z. B. 10 CPU-h für Klasse B.
   - Vor jedem größeren Einsatz 10–20 Knuth-Abstiege (`probe/descent.py`, ≈ 0,1 CPU-h je Abstieg).
   - Abbruch, sobald die Schätzung das Budget übersteigt.
5. **Betrieb:**
   - Ergebnisse mit Zeitstempel und Code-Version (Ära) schreiben.
   - RAM einplanen: ≈ 4–5 GB je Worker mit Wurzel-CG. Auf s17 also ≤ 35 Worker, auf dem Mac (16 GB) ≤ 3.

### 3.1 Phase 1: Triage aller offenen Wurzelfälle

- Umfang: ≈ 182 Wurzelfälle (209 minus 27 fertige). Die lowf-Wurzelläufe aus `fork/lowf/runs` lassen sich übernehmen.
- Kosten: 0,2–0,8 CPU-h je Wurzelfall, zusammen **≈ 100–150 CPU-h**. Auf s17 sind das ≈ 3–5 h; auf dem Mac allein wegen RAM ≈ 2 Tage.
- Klassen:
  - **A:** Grenze < 0, schließt an der Wurzel.
  - **B:** 0 ≤ Grenze ≤ 0,03.
  - **C:** Grenze > 0,03.
- Erwartung nach den f10-Daten (VERMUTUNG): f10 ≈ 20 % A, 20 % B, 60 % C. Für kleinere f ist der Anteil von A deutlich höher (f6_c0, f7_c0, f6_c1 schließen vollständig an der Wurzel).

### 3.2 Phase 2: A und B schließen

- A ist mit der Triage erledigt.
- B wird mit der neuen Methode plus Sättigungs-Fix gerechnet, Budget 10 CPU-h je Wurzelfall. Wird das Budget überschritten, wandert der Fall nach C.
- Kosten: ≈ 70–125 Wurzelfälle, typisch 0,5–5 CPU-h, zusammen **≈ 200–600 CPU-h** (VERMUTUNG).
- Ergebnis: rund die Hälfte bis zwei Drittel aller Wurzelfälle wäre zu, für < 1 s17-Tag.

### 3.3 Phase 3: Harter Kern C, nur mit Gate

Diese Phase nicht blind ausrollen. Zwei Wege:
- **(a) Die Forschungsspur (3.4) liefert δ ≥ 0,1:** C mit der stärkeren Relaxation neu triagieren. Die meisten Fälle wandern dann nach A/B. Von den gemessenen f10-Grenzen +0,08 … +0,24 fielen bei δ = 0,1 sechs von 13 unter +0,01, bei δ = 0,15 acht von 13 und bei δ = 0,25 alle.
- **(b) Sonst:**
  - Je Fall eine Knuth-Schätzung.
  - Nur die günstigsten Fälle im Budget rechnen.
  - Für den Rest strukturelle Hebel prüfen: Wurzelfälle nach h zusammenlegen (theo B, 1,3–2×) und Joker-Replay c → c+1 (theo D, 1–2,5×).

### 3.4 Forschungsspur: entscheidet über „alles bezahlbar“

**Messlatte (NUMERISCH aus 1.2):** Die neue Relaxation muss an harten Wurzeln wie f10_c0 r.8, r.13, r.14 und f10_c1 r.6, r.9 die Grenze der Punkt-CG um ≥ 0,1 unterbieten.

Kandidaten, je mit Pilot (Float-LP an diesen 5 Wurzeln, ≤ 10 CPU-h):
1. **Orientierungsbewusste Cliquen-Ungleichungen** für Platzierungen (x, y, θ), die sich paarweise überlappen, ohne gemeinsamen Punkt.
   - Die Dualpackung verletzt sie deutlich (1,53–1,58 statt ≤ 1).
   - Punkt-Sites können sie prinzipiell nicht ausdrücken. Positionsregionen allein brachten nichts, weil Punkt-Sites sie dominieren.
   - Aufwand: Separation (lokale Suche), neue Zertifikatszeile, Erweiterung von `verify_classprofile.py` und `verify_box.js`.
2. **Level-2-Merkmale** (Paare benachbarter Quadrate, Wandpaare).
   - Bricht die Level-1-Grenze ≈ 4,67, die einzige bekannte globale Obstruktion.
   - Größter Hebel, größter Aufwand (Zertifikatsformat und Prüfer).
3. **Geometrisches Voll-Orakel als Blatttest an flachen Knoten** (theo, Hebel A).
   - Erfolgswahrscheinlichkeit ≈ 0,25.
   - Gegenindiz: B1 schaffte 0/12 an den harten Knoten.

**Gate:** δ ≥ 0,1 an ≥ 3 von 5 Wurzeln führt zu Zertifikatserweiterung und Phase 3a. Sonst Phase 3b oder ein Umbau der Beweisarchitektur für den harten Kern.

### 3.5 Kostenrahmen (VERMUTUNG, aus den Messungen oben)

| Teil | Wurzelfälle | CPU-h | s17-Tage |
|---|---:|---:|---:|
| Vorbereitung und Tests | – | ≤ 30 | – |
| Phase 1 Triage | ≈ 182 | 100–150 | ≈ 0,1 |
| Phase 2 A + B | ≈ 70–125 | 200–600 | 0,2–0,5 |
| Phase 3 harter Kern, ohne neue Relaxation | ≈ 55–110 | ≈ 3 000–50 000, schwerer Schwanz | 3–45+ |
| Phase 3 harter Kern, mit δ ≈ 0,1–0,15 | dto. | ≈ 800–8 000 (δ-Tabelle: −76 … −87 %) | 0,7–7 |
| Endspiel 2c + Burns-Äste (theo; von diesen Hebeln nicht berührt) | – | ≈ 2 000–3 000 | 2–3 |

**Fazit:**
- Phase 1 und 2 sind sicher bezahlbar (< 1 s17-Tag) und schließen etwa die Hälfte bis zwei Drittel der Wurzelfälle.
- Ob der Rest bezahlbar wird, hängt an genau einer messbaren Größe: wie viel stärker die Relaxation an den harten Wurzeln wird.

### 3.6 Betriebsregeln für den Lauf

- **Reihenfolge:** Wurzelfälle breit vor tief, Familien parallel. Ein Wurzelfall bekommt erst nach der Triage Rechenzeit.
- **Budget je Wurzelfall:** Überschreitung bedeutet Anhalten und Melden, nicht weiterrechnen.
- **Stündliche Kennzahlen:**
  - offene Knoten je Wurzelfall;
  - Median-Lücke je Tiefe;
  - Anteil M = need;
  - CPU je geschlossenem Wurzelfall.
  
  Alarm, wenn die offenen Knoten eines Wurzelfalls 3 h lang wachsen.
- Zertifizierung fertiger Wurzelfälle sofort, nicht am Ende.

## 4. Unsicherheiten

- Die Wurzelgrenzen sind aus 2–3 Runden extrapoliert, also VERMUTUNG. Einzelne Fälle können mit mehr Runden doch schließen (r.6: +0,006 nach 2 Runden).
- Die Klassenanteile A/B/C stammen nur aus f10 (21 Fälle). Für f7–f9 und f11 fehlen konvergierte Wurzel-CG-Messungen; die Triage liefert sie.
- Die Kosten des harten Kerns sind nach oben offen. probe und die Produktion zeigen schwere Schwänze; keine Schätzung ist belastbar, solange kein harter Wurzelfall je fertig wurde.
- Der Sättigungs-Fix ist nur an Einzelknoten belegt. Sein Teilbaum-A/B steht aus (3.0, Punkt 2).

## 5. Dateien

- Analyse-Skripte und Ergebnisse: `phase2/F/nextrun/`.
- Gesicherte Server-Daten: `phase2/F/s17_save/20261001/` (README dort), ausgepackt unter `restore/`.
- Vorbefunde: `phase2/F/{degen,lowf,probe,theo,cellcap,fracsplit,grb}/RESULT.md`, `phase2/F/LOESUNG_2026-10-01.md`.
