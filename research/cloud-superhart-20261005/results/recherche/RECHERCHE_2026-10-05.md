# Recherche fremder und älterer Forschung für f9_c4 r.0 / f10_c3 r.1 / f10_c3 r.2 (05.10.2026)

Fünf parallele, nur lesende Recherchen (Web/GitHub, ältere Repo-Forschung, aktueller Repo-Stand). Proxy sperrte arXiv,
combinatorics.org, Springer, Friedman-Seiten, Wikipedia; GitHub war lesbar. Klassische Lemma-Wortlaute nur aus Snippets
bzw. Gedächtnis – vor Zitat am PDF prüfen. **Nichts davon ist hier geprüft oder vom Master akzeptiert**; alle externen
Angaben sind Autorenangaben (öffentlich verfügbar ≠ akzeptiert).

## 1. Externe Ergebnisse (Autorenangaben, nicht begutachtet)

| Quelle (gepinnt, soweit bekannt) | Behauptung | Methode | Bezug zu uns |
|---|---|---|---|
| Kleddamag/17-squares-certified-bound v1.2.0 | s17 > 46601/10000 | Ein-Quadrat-Ladung, 2543 Winkelintervalle, Schwellenbilder | Unsere Baum-Ladung nutzt Kleddamag 4.66001 (57519bb). Level-1 deckelt bei ≈ 4,66 |
| Guzhou0806/n17-square-packing R071, 8c11f696 | s17 > 18641771/4000000 ≈ 4,66044 | Erweiterung von Kleddamag, 5114 Intervalle; laut jlevy T-093 am 05.10. unabhängig bytegleich nachgerechnet | Weit über akzeptierter 23099/5000; braucht RESULT_REVIEW durch Master |
| jlevy/squares PR #307 (Kopf 1525d4e03) | Angriff auf s17 = U: lokale Hälfte (Isolation r = 1/5000) nach eigener Angabe zu; global 24-Zellen-Überdeckung, 43 593 Orbits, **15 953 verbleibend** (selbst geprüft in `docs/project/n17-optimality-explainer.md:242`) | Zellmuster + Teilmuster-Zertifikate + Stress-Isolation | Unabhängige Struktur-Route; Bidwell-Zeuge laut jlevy nicht starr (2 Gleiter) |
| Queuingtheorydotcom/11SquaresOptimal f9e0de71 | s(11) = Trump-Wert | 16 Voronoi-Zellen → 2184 Muster → 2180 exakt ausgeschlossen → D4-Overlay → Fang + lokale Isolation | Einzige vollständige Vorlage mit gedrehten Quadraten; Lean noch mit 6 `sorry` |
| chelokot, Karakuş | Nagamochi 2005 Lemma 1 falsch | Lean-Gegenbeispiel | Keine Abhängigkeit davon zulassen |

Klassisch (begutachtet): Göbel 1979, Stromquist 2003 (EJC 10 R8), Kearney–Shiu 2002, Nagamochi 2005 (EJC 12 R37, s. Warnung),
Bentz 2010/2016, Friedman DS7. Kein veröffentlichtes Lemma „Wandabstand ⇒ Neigungsschranke" und nichts zu 4-Ecken-Sättigung.
Markót–Csendes (aktive Gebiete, Kachelmuster), Flyspeck (Typ-Aufzählung + exakte Duale je Typ): Prinzip übertragbar, siehe §3.

## 2. Ältere eigene Forschung, bisher nicht auf die drei Wurzeln angewandt (Stufen laut Quelle)

1. `sources/phase2/F/superhart/NACHBARWAND_NEIGUNG_BEWEIS.md` (Konstanten VERIFIZIERT-EXAKT): achsennahes Quadrat an der
   Nachbarwand begrenzt die Hug-/Ecken-Neigung, chiral. Nur auf f11_c3 benutzt. Kandidat für §9.1/§9.2.
2. `ECK_WAND_HOHE_NEIGUNG_BEWEIS.md` (VERIFIZIERT-EXAKT, c = 4): Wandquadrate mit |t| ≥ 7/25 haben Tangentialmitte in
   [31/20, T − 31/20]; D4-invariant, im gefalteten Modell zulässig. Nie mit neu optimierten Gewichten auf f9_c4 r.0.5.3.0
   (fraktionale Lösung dort ≈ 2,07 Mittelquadrate bei 30–45°).
3. `ZWEI_HOCHGENEIGTE_WANDQUADRATE_BEWEIS.md`, `WAND_NEIGUNG_KAPAZITAET_BEWEIS.md`: Zählzeilen (≤ 1 je Wand mit |t| ≥ 2/5,
   ≤ 4 gesamt), einbaubar über `angular_capacity_lp.py` (superhart §13, Gültigkeit BEWIESEN, ohne Zählprodukte).
4. `LADUNGSLOKALISIERUNG_BEWEIS.md` (BEWIESEN): LP-Spielraum δ ⇒ Lagebeschränkung je Quadrat (Mechanismus für §9.3).
5. `WANDWINKEL_TEILUNG_BEWEIS.md`: Vorlage, bewiesene Neigungskopplungen als gewöhnliche, replaybare t-Teilungen einzubauen.
6. Hypothese (schranke-Einträge 22:55/18:05): Sättigung M = need in r.0.5.3.0 tritt erst mit importierten Bibliotheksspalten
   unter jeder Normierung auf (alter Baum ohne Bibliothek: 1 von 205). Möglicher Dual-Artefakt durch einen universellen
   Zählvektor in der Bibliothek. VERMUTUNG, Test kostet Minuten.
7. „Prüfung bündeln" (SCHRANKEN §2.4): Geschwister mit gleichen Gewichten brauchen jedes Γ_k nur einmal. Nie umgesetzt.

Blockiert/ohne Gewinn gemessen (nicht unverändert wiederholen): DEGEN_RENORM und andere Normierungen, mehr Spalten,
Teilungsregel-Varianten, Kapazitätszellen, Schatten im gebundenen LP, Eck-/Ankersätze an den fünf Testknoten,
2n_N + 3n_H ≤ 9, physisches Rahmen-LP f9_c4 unverändert.

## 3. Bewertung

- Die bisherige Ladungsmethode stößt nach externen und eigenen Befunden nahe 4,66 an eine Grenze; die drei Wurzeln liegen
  bei T = U. Das erklärt die langsam fallenden Lücken (≈ 0,04 in Tiefe 4–7 bei f10_c3) und die Sättigung in f9_c4.
- Billig testbar (Minuten bis wenige CPU-h): §2 Punkt 6, dann 2+3 an f9_c4 r.0.5.3.0, dann 1 an hugL/hugR-Knoten; 7 senkt
  Prüfkosten.
- Strukturell (groß): Zellmuster-/Besitz-Hüllen-Route wie s(11) bzw. jlevy n17. Gegenüber dem Klassenmodell ist sie
  disjunktiv statt fraktional (Abhilfe für Sättigung) und liefert Neigungskopplung über propagierte Lagehüllen.
- Für den Master: R071 (4,66044) und die s(11)-Arbeit sind ungeprüfte externe Kandidaten mit Review-Bedarf.

Rohnotizen der Rechercheure: `research_*.md` in diesem Ordner.
