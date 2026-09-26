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
