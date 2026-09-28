# Globaler Weg zu s₁₇: Prüfung von Astra Phase 3 und neue quantitative Befunde

Stand 28.09.2026. Branch `claude/epic-wozniak-59y8ab`. Unabhängige Sitzung im Auftrag des Nutzers. Keine Änderung an `control/`, an Team-Queues oder an eingefrorenen Belegen.

## Kurzfassung

- **Ein vollständiger globaler Optimalitätsbeweis wurde nicht gefunden.** Die gesicherte Front bleibt 4,66001 < s₁₇ ≤ U ≈ 4,6755300936. Die 4,66001 stammen von Kleddamag; das Repository hat bisher 23099/5000 zugelassen.
- **Astra Phase 3 taugt nicht als Hauptweg.** Die Kontaktstruktur-Enumeration (planarer Stützkomplex, Kettenkatalog) ist mathematisch korrekt, aber als vollständiger Aufzähler aussichtslos. Die „exakte Barriere isolierter Teilgruppen“ betrifft ausschließlich die Grobzelle von E1 selbst und ist deshalb kein Argument gegen verzweigende Architekturen. Einzelne Lemmata bleiben als Werkzeuge nützlich (Abschnitt 1).
- **Eine globale Zähl- oder Ladungsschranke kann den Optimalbeweis prinzipiell nicht allein rechnerisch schließbar machen.** Jede solche Schranke ist der Dualwert einer Relaxation. Diese bräuchte bei U exakt den Wert 17 (tight). Gemessen liegt die Relaxation mit Kleddamag-Features bei U deutlich darüber, bei ≈ 17,48; genau das stellt Abschnitt 2 dar.
- **Was konkret fehlt, ist kein weiterer Zahlenwert, sondern ein Einschlusssatz** („Konfinement“). Er muss jede Packung mit L < U in den bereits behandelten E1-Worttyp einordnen (Solo-S1.6 mit SEMI-/LOCAL-E1) oder in Typen, deren eigener Typsatz L > U zeigt.
- **Ein neues, exakt verifiziertes Teilergebnis (autorgeprüft, noch ohne unabhängiges Review):** Jede Packung mit L ≤ T = 4675530093604551/10¹⁵ (> U) enthält ein Quadrat mit Neigung > 21°. Bisher war RDZB-WB95 mit 9,5° der stärkste zugelassene Winkelsatz. Das neue Ergebnis ist ein eingeschränkter Strukturbaustein, keine Lösung (Abschnitt 2a).
- **Diagnose der eigentlichen Lücke:** Die fraktionalen Optimallösungen der Relaxation bestehen aus einem Rahmen von Achsenquadraten plus einem Kranz geneigter Quadrate im Zentrum. Ihnen fehlt die Information, wie viel ein Teilgebiet im Kontext fassen kann (etwa s(5) = 2,707 > L−2). Das ist Level-2-Information, keine Einzelplatzierungs-Information. Daraus folgt die in Abschnitt 4 vorgeschlagene hierarchische Architektur.

## 1. Prüfung von Astra Global Phase 3

| Baustein | Mathematisch | Als globaler Weg | Entscheidung |
|---|---|---|---|
| Planarer physischer Kontaktkomplex (≤ 52 Lasten, ≤ 70 Knoten, ≤ 104 Kanten; Welle 2: ≤ 44/84 Kernknoten/-kanten) | korrekt (Trennlinien-Lift, Baryzentrum, Einbettung) | Jeder lokale Minimierer erfüllt ihn; es gibt ~194 bekannte Becken ≤ 4,75. Die Anzahl planarer bipartiter Kerne dieser Größe ist astronomisch, eine Zählung fehlt, und jede Klasse bleibt ein volles reell-algebraisches Realisierungsproblem. | **Nicht als Aufzähler verfolgen**; als Hilfslemma für Endspiele und Typsätze behalten |
| Zweikraft-Ketten (≤ 5 Körper, 46 A/D-Wörter) | korrekt (unabhängig geprüft) | beschränkt nur unverzweigte Ketten; keine Typanzahl | als Werkzeug für Cluster-Typsätze behalten |
| Barriere isolierter Teilgruppen (alle 24310 Neunergruppen packbar) | exakt korrekt | Die Grobklasse wurde aus E1 selbst abgeleitet (Seeds = E1-Positionen/-Winkel) und **enthält E1 für L ≥ U**. Dass lokale Verbote diese Zelle bei 4,675 nicht schließen, ist zwingend und erwünscht: Diese Zelle muss an das E1-Endspiel übergeben werden. | Aussage korrekt, Schlussfolgerung „Informationsgrenze der Architektur“ **überinterpretiert** |
| Gepaarter Geometriepilot 29/32 Boxen | korrekt | Mikroboxen (0,02–0,06 Zentrum, 0,2–1,15° Winkel) um bekannte Minima; oberer Rand 4,67553 < U; keine Überdeckung | lokaler Messwert |
| Getrennte Kontaktzweige 0/154, Kraftfilter 0/32 | korrekt | kein Fortschritt | beenden |
| Kritischer-Wert-Gap | korrekte Existenzaussage | Die Berechnung des Gaps ist so schwer wie das Problem selbst. Die Trennungsschranken algebraischer Zahlen wären astronomisch klein. | kein Rechenweg |

Die vorhandenen B&B-Architekturen N2/N4/N5 sowie die Wellen 1 und 2 scheitern an denselben dokumentierten Stellen:

- **Scheiben-Boden:** Bei groben Winkelintervallen verhält sich jedes Quadrat wie eine Scheibe. Nichts schließt, bevor alle 17 Winkel auf ≈ 22° lokalisiert sind; das ergibt eine Multiplikation über 17 Quadrate.
- **UNK durch Trennachsen-Disjunktionen.**
- **Gelernte Klauseln** umfassen nahe den Optima 10–17 Quadrate.
- **Knuth-Schätzungen** liegen bei 10¹⁴–10¹⁶ Zellen je Würfel.

Ladungen wurden im Baum nur bei T ≤ 4,645 eingesetzt.

## 2. Neue Messungen: Stärke globaler Ladungsschranken bei U

Die gesamte Rechnung ist numerisch (Gleitkomma, Winkelgitter, Schnittebenen-LP) und liefert **kein Zertifikat**. Sie misst die Stärke der Methode.

**Werkzeug.** Eine exakte Arrangement-Sweep-Engine (Numba) für Ladungsfunktionen aus Punkten, Schwellenregeln, Gewinner-Masken und neu kollinearen k-aus-n-Linienregeln, jeweils mit strikten Kernen. **Validierung:** Auf Kleddamags 4,66001-Zertifikat reproduziert sie auf allen 23 Stichprobenintervallen exakt das zertifizierte Minimum 1000026844 (vgl. `evidence/publication/theorem.json`). Dabei wurden drei eigene Implementierungsfehler gefunden und behoben: Leaf-Bereich, fehlende Randslabs, nicht-legale Repräsentanten.

**Befund A – Wo Kleddamags Schranke klemmt.** Die Minimalladungen des 4,66001-Zertifikats werden bei *allen* Winkeln von Wand- und Eckplatzierungen angenommen: Quadrate, die an einer Wand entlanggleiten, haben überall exakt Γ. Die Schranke ist somit durch fraktionale Wandreihen limitiert.

**Befund B – Wert der Relaxation als Funktion von L.** Kleddamags Sites und Regeln wurden auf L skaliert und die Gewichte per LP optimal neu gesetzt. Tabelle: kleinster erreichbarer Wert M/Γ; ein Zertifikat existiert genau dann, wenn M/Γ < 17.

| L | 4,66001 | 4,662 | 4,665 | 4,67 | U |
|---|---:|---:|---:|---:|---:|
| M*/Γ (neu gewichtet) | ≈ 17,0 | ≥ 17,02 | ≥ 17,16 | ≥ 17,30 | **17,48** |

Werte mit „≥“ sind Zwischenstände vor Konvergenz (jede weitere Schnittebene erhöht den Wert). Schon bei 4,662 liegen die neu gewichteten Kleddamag-Features über 17. Das Zertifikat ist also extrem fein auf 4,66001 abgestimmt. Die Lücke bei U beträgt ≈ 0,48 „Quadrateinheiten“ (Winkelgitter 0,25° bis 1°; 181 Winkel ergeben 17,484).

**Befund C – Mehr Features helfen kaum.** Die spaltengenerierende Optimierung bei U fügt pro Runde 300 Punkt-Sites an den Stellen maximaler fraktionaler Überdeckung hinzu, außerdem Dreiecks- und Linienregeln. Das senkt den Wert nur um ≈ 0,02 pro Runde, von 17,476 auf 17,458. Die fraktionale Lösung weicht jeweils auf andere Stellen aus (Überdeckung bleibt > 3).

**Befund D – Keine Lokalisierung durch Ladungsüberschuss.** Jede Packung muss Σᵢ(F(pᵢ)−1) ≤ g = 0,488 erfüllen.

- Punktweise erfüllt E1 die Bedingung mit 0,461. Burns, L3, M2 und Cantrell liegen dagegen darüber (0,54–0,79), wenn man ihre Zentren in den U-Container transportiert.
- Bereits in Nachbarschaften von ±0,02 Länge und ±0,5° fällt die minimale Überschusssumme aller Becken jedoch auf 0,07–0,30 < g.
- Die Ladungslandschaft ist zu feinkörnig für eine grobe Trennung.

**Befund E – Verankerung schließt die Lücke nicht (Level 1).** Die fraktionale Masse bei U, bezogen auf den tatsächlich benötigten Wert:

| Knoten | fraktionale Masse | benötigt |
|---|---:|---:|
| unverankert | 17,48 | 17 |
| 4 E1-Ecken fixiert (±0,02; ±1°) | 4 + 14,22 | 17 |
| 10 E1-Rahmenquadrate fixiert, Innenraum frei | 10 + 7,77 | 17 |
| Klasse k ≤ 5 (≥ 12 Quadrate mit Neigung ≤ 1°) | 12,29 + 5 | 17 |
| Klasse k ≤ 5 nach 4 Feature-Runden | 12,283 + 5 | 17 |
| alle Neigungen ≤ 15° | 16,34 | 17 |
| alle Neigungen ≤ 25° | 17,01 | 17 |

**Befund F – Struktur der Lücke.** Die fraktionale Lösung der Klasse k ≤ 5 sieht so aus (`kc5_primal.png`): Die Achsenquadrate liegen als Rahmen entlang aller Wände, die fünf freien Quadrate als drehsymmetrischer Kranz im Zentrum. Real ist diese Anordnung unmöglich: Die Zentralfläche hat die Seite L − 2 = 2,6755 < s(5) = 2 + 1/√2. Der Relaxation fehlt diese **kontextuelle Kapazität eines Teilgebiets**. Einzelplatzierungs-Ladungen können sie nicht ausdrücken, weil die Kapazität davon abhängt, wo die anderen Quadrate liegen. Dasselbe Muster zeigt sich unverankert: 11,45 Masse an den Wänden, 6,0 im Inneren.

## 2a. Neues Ergebnis: maximale Neigung > 21° (MT21)

**Satz MT21.** Sei T = 4675530093604551/10¹⁵; es gilt T > U. Betrachte eine beliebige Packung von 17 abgeschlossenen Einheitsquadraten mit paarweise disjunktem Inneren in einem Quadrat der Seite L ≤ T (Randkontakt erlaubt, freie Drehungen). Dann besitzt mindestens ein Quadrat eine Neigung größer als 2·arctan(9267/50000) = 21,000105…° > 21°. Neigung heißt dabei der Winkel zur nächstgelegenen Koordinatenachse.

**Beweis (computergestützt, exakte Arithmetik).** Das Argument ist ein Ladungs-/Zählbeweis mit dem vollständigen Site- und Regelsystem aus Kleddamags 4,66001-Zertifikat (SHA-256 `280af3d4…`, unverändert: 20856 Sites, 7048 Regelbilder). Neu sind nur die nichtnegativen ganzzahligen Gewichte und das Ziel T.

- **Skalierung:** Container 4613/1000, Elternquadrate der Seite A = (4613/1000)/T.
- **Winkel:** Der Halbwinkelbereich [0, 9267/50000] ist in 56 lückenlose rationale Intervalle zerlegt.
- **Je Intervall wird exakt geprüft:**
  - Ein konzentrischer Kern der Seite B im Mittelpunktswinkel liegt strikt in jedem Elternquadrat des Intervalls; die Bedingung ist A − B·max(cos δ + |sin δ|) > 0.
  - Das Minimum der ganzzahligen Ladung über eine konservative Überdeckung aller legalen Zentren wird mit Kleddamags eigenem Integer-Sweep bestimmt (`geometry`/`accumulate`, Möbius-Rechteckzerlegung).
- **Ergebnis:** Γ = 999999961, Budget M = 16967259076, 17Γ − M = 32740261 > 0.

Angenommen, alle 17 Quadrate hätten Neigung ≤ 2·arctan(9267/50000). Durch die D4-Invarianz der Ladung reduzieren sich Winkel in [90° − α, 90°) auf [0, α]. Die Kerne wären paarweise disjunkt und trügen je Ladung ≥ Γ, zusammen also ≥ 17Γ > M. Das widerspricht der Budgetschranke, die für jede Menge disjunkter Kerne gilt. Eine Packung in [0, L]² mit L ≤ T ist auch eine Packung in [0, T]². ∎

**Belege.**

- `certificates/cert_maxtilt21.json` (SHA-256 `ad8c4e06…`) mit Prüfprotokoll `certificates/verify_maxtilt21.json` (PASS).
- Eigenständiger Prüfer: `code/verify_maxtilt_cert.py`.
  - Er vergleicht Struktur und Hash mit dem Kleddamag-Basiszertifikat.
  - Er prüft Intervallkette, Kernstriktheit und Hülle.
  - Er berechnet das Budget neu und führt den Integer-Sweep aus.
- Alle vier gezielten Negativkontrollen verhalten sich wie erwartet:
  - Intervalllücke: abgelehnt;
  - falsches Budget: abgelehnt;
  - zu großer Kern: abgelehnt;
  - ausgedehnte Behauptung bis Halbwinkel 0,21 mit denselben Gewichten: FAIL, Überschuss −6,1·10⁹.
- Zusätzlich gibt es einen Beleg mit größerer Marge für > 20°: `cert_maxtilt20.json`, 17Γ − M = 160419791.
- Rechenzeit der exakten Prüfung: ≈ 5 s.
- **Evidenzstufe:** Autor-Beweis mit exakter Rechnung. Unabhängige Nicht-Autor-Prüfung und Master-Zulassung stehen aus. Die Rechnung stützt sich auf Kleddamags exakten Sweep-Code; Astra hat ihn für 4,66001 vollständig nachgespielt und analytisch geprüft.

**Einordnung.**

- MT21 verschärft RDZB-WB95 (> 9,5°) und CM9 (> 9°) deutlich.
- Es bleibt ein *Einzelquadrat*-Satz. Die entsprechenden *Mehrquadrat*-Aussagen sind mit denselben Level-1-Ladungen nicht beweisbar; die Relaxation ergibt Werte über dem Bedarf:
  - „≥ 2 Quadrate mit Neigung > 20°“: 16,14 bei Bedarf < 16;
  - „≥ 3 Quadrate > 15°“: 15,28 bei Bedarf < 15;
  - „≥ 6 Quadrate > 1°“: 12,29 bei Bedarf < 12.
- Das passt zur Diagnose in Befund F: Level-1-Ladungen erfassen extremale Einzeleigenschaften, aber keine kontextabhängige Kapazität.
- Für den Gesamtbeweis ist MT21 ein Baustein des Winkelprofils, kein Durchbruch.

## 3. Konsequenz für „die fehlende globale Schranke“

1. Eine Schranke, die den Beweis bis U schließt, müsste von einer bei U *tighten* Relaxation stammen. Level-1-Ladungen sind das nachweislich nicht (Lücke ≈ 0,48). Ihre Obergrenze liegt nach Befund B knapp über 4,66, bestenfalls um 4,67.
2. Selbst eine beliebig nahe Schranke U − ε löst das Endpunktproblem nicht. Man muss dann immer noch alle Konfigurationen im Fenster [U − ε, U) klassifizieren.
3. Was die vorhandene lokale Arbeit tatsächlich als Eingabe braucht, steht exakt fest. Solo-S1.6 verlangt: E1s Wort mit 16 Nicht-Rattlern und 19 offenen Forcing-Zellen, θ ∈ [10°, 80°], 5° ≤ φ₇ ≤ θ − 5°, Relativwinkel und Rahmenneigungen ≤ W*. W* beträgt nahe E1 nur 1/50°, sonst bis 3°. Hinzu kommt die dort benannte Winkellücke zwischen W* und 0,03 rad.
4. **Die globale Aufgabe ist also ein Einschlusssatz**, nicht eine weitere Dezimalstelle.

## 4. Empfohlene Architektur (hierarchisch, parallelisierbar)

1. **Rahmen-Klassifikation für fast achsenparallele Quadrate.** Sie stützt sich analytisch auf die bereits zugelassene FOUR-LINE-CAPACITY, THREE-CORE-BUDGET, UNIT-CHORD-FENCE und SHORT-NEIGHBOUR. Ergebnis wäre eine endliche Liste von Rahmentypen: Anzahl pro Wand, Ecken, Reihenfolge, Gleitparameter.
2. **Komplement-Kapazitäten** statt globaler Ladungen. Zu jedem Rahmentyp wird die Kapazität des Restgebiets bestimmt, entweder durch bekannte Sätze (s(n), n ≤ 10) oder durch kleine exakte Teil-B&B mit 6–8 Quadraten. Genau diese Information fehlt der Level-1-Relaxation (Befund F).
3. **Typsätze im Stil von S1.6** für jede überlebende Rahmen-/Clusterklasse: Burns (U + 0,0021), M2 (U + 0,0034), Cantrell (U + 0,0046), S007 … Sie sind lokal, unabhängig voneinander und auf dem 80-Kern-Server parallel rechenbar; S1.6 selbst brauchte etwa 1,65·10⁴ CPU-s. Die Kettenlemmata aus Phase 3 schränken die Cluster ein.
4. **Globale Ladungen nur als grober Vorfilter** (bis etwa 4,66–4,67), nicht als Abschluss.
5. **E1:** SEMI-/LOCAL-E1 zulassen und die in S1.6 benannte Winkellücke schließen.

Das Risiko liegt vollständig in Schritt 1–2: Ein Rahmen-Klassifikationssatz für *alle* Packungen mit L ≤ U, einschließlich geneigter Wand- und Eckquadrate, ist unbewiesen. Das ist der eigentliche nächste Forschungsschritt.

## 5. Artefakte

- `code/`: Sweep-Engine (`sweep.py`), Laden des Kleddamag-Zertifikats (`kload.py`), Neugewichtung (`kopt.py`, `reopt_inc.py`), verankerte/Klassen-LPs (`anchor_lp.py`, `*_exp.py`), Feature-Generierung (`genopt.py`, `genclass.py`), Linienregeln (`linefeat.py`), Primal-/Analyseskripte.
- `logs/`: Rohlogs der oben zitierten Läufe.
- **Eingaben:**
  - Kleddamag-Repository auf Commit `57519bb74085157cb7047ae94c599bce4a006430`; Pfad über `KLEDDAMAG_SRC`;
  - `e1_exact.json` aus dem Astra-Branch (`astra/20260927/extra-inputs/17squares-solo/phase1/shared/e1_exact.json`);
  - Nah-Optima aus `.../probe-structure/basins_all.json`.
- **Evidenzstufe:** Abschnitt 2 ist numerische Exploration. Abschnitt 2a ist ein exakt geprüftes Autor-Ergebnis mit Zertifikat; das Review steht aus. Es gibt keine neue Skalarschranke für s₁₇.
