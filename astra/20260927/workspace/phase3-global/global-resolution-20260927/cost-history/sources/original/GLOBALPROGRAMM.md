# Globalprogramm Vollbeweis s₁₇ = U (ab 26.09.2026, 18:40)

Auftrag des Nutzers (26.09., 18:30): mehr Agenten und Kerne, Fokus auf **globale Struktur** und echten Fortschritt zum Vollbeweis. Das Preprint wartet, bis substanzieller Fortschritt da ist. Wir sind im Wettrennen mit anderen Teams.

Welle 1 (lokal und semi-lokal) läuft weiter. Ihre Ergebnisse sind die Endspiel-Bausteine jeder globalen Architektur.

## 1. Befund: Wo steht der Vollbeweis?

Ein Beweis braucht drei Schichten:

| Schicht | Aufgabe | Stand |
|---|---|---|
| A: Fernbereich | ganze Klassen ausschließen: Orientierungsprofile, Neigungszahlen, Wandmuster | Counting universell bis 4,640 (Kleddamag, von uns nachgerechnet); SIX-TILT offen; Repo: k ≤ 2, CM9, H16W105 |
| B: Zwischenzone | Typ-Erzwingung: Jede Packung mit L ≤ U liegt in der offenen Umgebung eines „Wortes“ | **Engpass.** Der LP-Zellbaum bei festen Winkeln ist sehr teuer (S2); eingefrorene Ladung bricht bei U ein (S8) |
| C: Endspiel | Wortsätze mit Margen: E1 (LOCAL/SEMI/Tasche), Burns, M2, L3, Cantrell, … | E1 und Burns weit, S4.2 und S1.3 laufen; M2, L3 und Cantrell offen |

**Kernfrage:** Welche globale Knotenschranke ist genau genug (Margen 0,002–0,006 an den Beinahe-Becken) und zugleich billig?

**Kandidaten:**
- **Kettenlemma B1:** global gültig und scharf an E1 und Burns. B4 zeigt (FLOAT): An allen KKT-Becken unter U + 0,005 schlägt die Level-0-Kette U.
- **Klassenbedingte Ladung:** Kleddamag-Technik mit Klassenbedingung, etwa „≥ 12 Quadrate mit Neigung ≤ α“.
- **Strukturlemmas:** Ecken, Wände, Neigungs-Dichotomie, Block.
- **KKT-Enumeration:** Optimale Packungen sind gespannte Kontaktgerüste.

## 2. Meilensteine

| Nr. | Meilenstein | Kriterium | Ziel |
|---|---|---|---|
| **M1** | Architektur-Entscheid | Messzahlen aus G1–G7: Kettenabdeckung, SIX-TILT-Machbarkeit, Kandidatenliste mit Margen, Wort-Atlas, KKT-Machbarkeit, Knotenschranken-Faktoren; Synthese GX mit Wahrscheinlichkeiten | Ende Welle G (≈ 8–10 h) |
| **M2** | Endspiel vollständig | offene Wortsätze für alle Typen unter U + 0,005: E1 (SEMI-E1), Burns (S4.2), L3, M2, Cantrell; dazu das Fenster des Taschen-Satzes | Tage |
| **M3** | erster globaler Struktursatz exakt | z. B. SIX-TILT(α; V) per Ladungszertifikat, CORNER-AXIS oder Kettenschließbarkeit einer Klasse | Tage bis Wochen |
| **M4** | Überdeckung einer ganzen Klasse, exakt | ein Klassen-Pilot Ende-zu-Ende mit der besten Knotenschranke und Zweitprüfer | Wochen |
| **M5** | Vollbeweis-Skelett | vollständige Zerlegung des Konfigurationsraums; jede Klasse mit Methode und Kosten ≤ verfügbarer Rechenzeit | Wochen |

**Abbruch- und Umsteuerkriterien**
- Zeigt M1, dass keine Knotenschranke die Zwischenzone mit ≤ 10¹⁰ Knoten je Klasse schließt, wird offen gesagt: Ein Vollbeweis ist mit unseren Mitteln nicht erreichbar. Dann gilt Plan B: die stärksten Teilsätze, also lokale und semi-globale Theorie, Struktursätze und eine neue untere Schranke.
- Jeder Strang liefert Messzahlen statt Hoffnung. FLOAT ist nie eine Schranke.

## 3. Welle G (Start 26.09., ≈ 18:45), 8 Stränge plus Synthese

| Label | Frage | Wand / CPU-h |
|---|---|---|
| g1-chain-coverage | Taugt das Kettenlemma als globale Knotenschranke? Kettenschlupf über große Stichproben echter Konfigurationen, kettendefizitäre Menge, schließbare Radien | 6 h / 4 |
| g2-sixtilt-charge | SIX-TILT(α; V) per klassenbedingtem Ladungszertifikat (12Γ_klein + 5Γ_alle > M), exakt mit S8-Engine | 10 h / 20 |
| g3-structure-census | Kandidaten für globale Strukturlemmas (Ecken, Wände, Rahmen, Neigungs-Dichotomie, Block …) mit FLOAT-Margen per Zwangssuche | 8 h / 10 |
| g4a-atlas-m2 | Wort-Atlas aller Typen ≤ U + 0,01 (+ 0,02), Status je Typ; M2-Wortsatz-Scouting | 10 h / 8 |
| g4b-l3-cantrell | L3- und Cantrell-Wortsätze (offene Typen), Scouting wie S4.1 | 10 h / 8 |
| g5-kkt-enum | Alternative Architektur KKT-Enumeration: Bedingungen, Validierung an kleinem n, Wachstum, Urteil | 8 h / 6 |
| g6-engine-bounds | Knotenschranken für die Überdeckung: Kettenschranke, Normalisierung „stabiler Haufen“, lokalisierte Ladung; Faktoren an validierten Bäumen | 8 h / 10 |
| g7-methods-lit | Technologie-Transfer: Kreispackungs-Intervall-B&B (Markót–Csendes), s(10)/s(11)-Techniken, jlevy Stufe 1, SDP/Lasserre, Lean-Stand | 4 h / 0,2 |
| g8-occupancy-tiling | (nachgestartet 19:10, aus g7-Empfehlung R2) Markót-artige Besetzung zuerst: 6×6-Kacheln mit höchstens einem Zentrum je Kachel, Ladungstabelle je Kachel, Grow/Join-Elimination; Vergleich mit dem LP-Baum | 5 h / 4 |
| gx-synthesis | adversariale Synthese nach allen Strängen: Architekturen mit Kosten, Risiken und P(Erfolg); kritischer Pfad; nächste Welle | 2 h / 0,2 |

**Budget.** Der Rundendeckel steigt mit dem Auftrag des Nutzers von 175 auf 250 CPU-h:
- Welle G: ≤ 66 CPU-h.
- Welle 1: ≤ 102 CPU-h.
- Bisher verbraucht: ≈ 10 CPU-h.

Einzelrechnungen über 50 CPU-h weiterhin nur nach Rückfrage. Threads in Welle G: 1 je Prozess, weil sich 10 Kerne auf bis zu 14 Agenten verteilen.

## 4. Welle G2 (Start 26.09., ≈ 20:10; Nutzer: „so viele Agenten wie nötig, keine Einschränkungen“)

| Label | Inhalt |
|---|---|
| g9-charge-bundles | Bibliothek von Ladungsbündeln, bei L = U für lokalisierte Zellen optimiert (für g8, S2.3, g6) |
| g10-local-tables | zertifizierte lokale Ungleichungen (≤ 3 Quadrate + Wand) und LP-Zusammensetzung nach Kepler-Art |
| g11-chain2d | universelle 2-D-Ketten-/Taschen-Ungleichung, scharf an E1; alternativ der Nachweis einer Decke |
| p2-s16-e1open | offener E1-Typ außerhalb der SEMI-E1-Kugel (Analogon zu S4.2) |
| rv-window-pocket, rv-chain-forcing, rv-strut4 | adversariale Reviews mit anderem Modell (Fable) |

Die Budget-Drosselung ist aufgehoben. Das Budget erhöht der Nutzer bei Bedarf.

## 5. Welle E: Endspiel und lokale Fragen für den Solver-Pfad (Start 27.09., 15:44)

Anlass: Frage des Nutzers, welche lokalen Sätze der Solver-Pfad (Programm N) noch braucht. Grundlage: Synthese §2.1 und §4 (K3 Engpass; K6 Fenster an die Auflösung der Oberschicht anpassen) sowie n2-Zwischenstand (Tiefenboden ≈ 2²⁹ je E1-Würfel, FLOAT). Skript `tools/workflows/phase2-wave-e.js`, zwei Läufe (wf_74b14601-d4d mit 8 Agenten, wf_3b68b85d-6b2 mit 2 Agenten). Alle schweren Prozesse unter `nice -n 10`.

| Label | Inhalt | Wand / CPU-h |
|---|---|---|
| le6-cluster-cuts | Nahfeld-Lemmas (g10-Tabellen, intervallgenaue Paartrennung, Dreier-Tabellen) als Schnitte in n2s Orakel; senkt das den Tiefenboden? | 6 h / 6 |
| le5a-e1-angular | E1-Winkellücke (W* bis 0,03 rad): Lokalisierungslemma bzw. winkelbasiertes SEMI-E1; Taschenband θ ∈ [45°, 48°] | 8 h / 8 |
| le1-arch | Cantrell-Doppelbogen: 80 offene Gradpaare (h2a) | 6 h / 6 |
| le2-m2b | M2 Region B (h2b) | 8 h / 8 |
| le3a-types | offene Typen X000, B012, 4,683507 (h3) | 10 h / 10 |
| le3b-types | offene Typen 4,683014, 4,683018, 4,685293 (h3), dazu Fensterkosten 0,5°/1° | 10 h / 10 |
| le4-atlas-exact | exakte Beckenzugehörigkeit der 68 Stufen (h4) | 4 h / 3 |
| rv-bisector | Fable-Review des Bisektor-Werkzeugs (Lemma lem:bisector, drei Prüfer) | 5 h / 2 |
| le5b-e1-outside | E1 außerhalb des Typs: 8\|7-Wort, φ₇ < 5°, θ ∉ [10°, 80°] | 8 h / 8 |
| le7-transit | Übergangszonen: Sättel zwischen Becken, Transit-Konfigurationen, Benchmark B-g1 | 6 h / 4 |

Offen beim Nutzer: L3-Tal (203 Zellen, gemessen ≈ 110 CPU-h, adaptiv evtl. ≤ 60), weil > 50 CPU-h. Fensterverbreiterung (Punkt 2 der Antwort vom 27.09.) erst nach n2s Kostenmodell.

**Front-Check 27.09., 15:45 MESZ:** jlevy PR #236 (27.09., 12:31 UTC, offen) übernimmt Kleddamag 4,640020 nach eigener Fable-Prüfung (kein Befund); für n = 17 nur Zählarbeit (Obergrenzen-Lemma der Ladungsarchitektur, Familiensuche bei 4,65); Nachtqueue: n = 11 Stufe 0 auf 10⁻⁴, Rechteck-Leitern. Laut jlevys Plan arbeitet Kleddamag unveröffentlicht an „4,65“. Kleddamag-Repo: letzter Commit 26.09.; Guzhou: 25.09. Neu: evand s(32) = 6 (Lean-Skalierungsargument für die Null-Marge), wand125 Rechteck-Zertifikate n = 18–78. Keine lokalen Sätze anderer Teams für n = 17 bekannt.

## 6. Ergebnis n2 und Programm N5 (27.09., 16:20–16:35)

**n2 (CEGAR-Architektur), fertig 16:19:**
- **NO-GO** für das Abdecken Würfel für Würfel, also für CEGAR bzw. Cube-and-Conquer als globale Architektur. Der Grund ist strukturell, nicht die Hardware:
  - Äußeres Lernen über stetige Winkel komprimiert nur um den Faktor 1,005.
  - Der Suchbaum hat einen Boden von 2²⁹ je E1-Würfel für T = 4,55–4,665.
  - Bei 4,645 überleben etwa 8,4·10⁷ Würfel; das ergibt ≥ 3·10¹⁰ CPU-h.
  - Ein 80-Kern-Server liefert 7·10⁵ CPU-h pro Jahr, also 4–7 Größenordnungen zu wenig.
- Beim Abschluss sind die Winkelintervalle etwa 22° breit, und die Widerlegung tragen nur etwa 4 Quadrate. Der Boden ist also ein Artefakt davon, dass immer nur ein Quadrat auf einmal geteilt wird.
- **GO** für die Zertifikats-Infrastruktur: s(5) > 2697/1000 und s(6) > 14/5 mit freien Winkeln sind VERIFIZIERT-EXAKT (2,43 bzw. 6,70 Mio. Farkas-Blätter, 9/9 Manipulationen abgewiesen).

**Offen: zwei Gates, gestartet als Lauf wf_c033bf39-278 (je 9 h, je ≤ 10 CPU-h):**
- **n5-gs-classmaster (Gate G-S):** Master auf Klassenebene mit lokalen Klauseln, der einzige verbliebene Oberschicht-Kandidat aus Programm N. Kalibriert wird bei T = 4,62/4,64, dann folgen ≥ 10⁴ Iterationen bei 4,645.
- **n5-gp-pbladder (Gate G-P):** PB-Schnittebenen-Leiter, zuletzt 3,1 % zu kurz bei 4,645. Möglich ist ein neuer Rekord s₁₇ > T mit VeriPB-Beweis. Die Produktion könnte später auf die Workstation gehen (O7).

**Folgen für die Workstation-Liste:** O3 (Festprofil-SMT) ist gestrichen, O4 (Fensterverbreiterung) zurückgestellt.
