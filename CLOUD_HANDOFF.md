# Cloud-Brücke 17squares-solo (Stand 26.09.2026, ≈ 20:55 MESZ)

## Zweck
Diese Cloud-Sitzung überbrückt die Zeit, in der die lokale Lead-Sitzung auf dem Mac nicht arbeiten kann:
- Nutzungslimit, voraussichtlich ab ≈ 21:15;
- Internetstörung 21:50–22:50;
- Reset des 5-Stunden-Fensters um 22:50.

Budget: 250 € (Vorgabe des Nutzers). Ab ≈ 22:50 übernimmt wieder die lokale Sitzung. Beende deine Arbeit spätestens dann sauber: alles committen und pushen.

## Rahmen (verbindlich)
- **Kein Zugriff auf den Mac**, seine laufenden Rechenjobs oder die großen Zertifikatsdaten. Dieser Branch enthält einen kuratierten Schnappschuss von `17squares-solo/` (Code, TeX, Berichte, Ergebnisse, Dateien ≤ 2 MB) vom 26.09., ≈ 20:55.
- **Nur auf diesem Branch arbeiten.** Eigene Ergebnisse gehören in den Ordner `cloud/`: committen und auf `solo/cloud-bridge` pushen. Nie `main` anfassen, nie etwas veröffentlichen oder versenden.
- **Sparsam arbeiten:** du selbst plus höchstens 2 Subagenten; keine schweren Rechnungen, der Container hat wenig CPU.
- **Status-Labels wie im Projekt:** BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN. FLOAT ist nie eine Schranke. Keine Zahl erfinden; jede Zahl mit Quelldatei belegen.

## Stand in Kürze
Details: `phase2/GLOBALPROGRAMM.md`, `phase2/G1_BERICHT_2026-09-26.md`, `phase2/PLAN.md` (v2.1) und die jeweiligen `RESULT.md`/`STATE.md`.

**Ziel.** Vollbeweis s₁₇ = U = 4,675530… (Bidwells E1, Grad 18). Wir sind im Wettrennen mit anderen Teams.

**Fertig und geprüft**
- **LOCAL-E1** (Radius 1/100): von drei unabhängigen Codes bestätigt, zuletzt Rust (S3.3).
- **Taschen-Satz in E1s Typ** für alle Blockwinkel: Das Fenster hat S1.5 geschlossen; das Fable-Review sagt „angenommen mit Reparaturen“.
- **Kettenlemma B1**: vom Fable-Review angenommen, 0 Verletzungen in 89 428 Tests.
- **Burns** h(b) > U exakt (S4.1).
- **Kleddamag 4,640020** von uns unabhängig nachgerechnet (S8).
- **SIX-TILT** ist ab 25,5° exakt falsch (S6).
- **Methoden-Transfer (g7):** Beweise folgen dem Schema „lokalisieren, dann zertifizieren“; Markóts Besetzung-zuerst-Ansatz ist übertragbar.

**Läuft oder wurde unterbrochen (lokal)**
- S1.3 SEMI-E1 bei 0,03: STRUT-4 gilt nur bedingt, unter SLIDE-4 (S1.2c).
- S1.2b Typ-Erzwingung.
- S2.3 Baumgrößen.
- S4.2 Burns offener Typ.
- S1.6 E1 offener Typ.
- Welle G: g1 Kettenabdeckung, g2 SIX-TILT per Ladung, g3 Strukturlemmas, g4a Atlas und M2, g4b L3 und Cantrell, g5 KKT, g6 Knotenschranken, g8 Besetzung.
- Welle G2: g9 Ladungsbündel, g10 lokale Tabellen, g11 2-D-Kette, Review STRUT-4.
- Die Zwischenstände stehen in den `STATE.md` der Ordner.

## Aufgaben für die Brücke (in dieser Reihenfolge)
1. **M1-Entwurf** → `cloud/M1_ENTWURF.md`.
   - Lies alle `phase2/G/*/STATE.md` und `RESULT.md`, dazu `phase2/R/*` und die Welle-1-Ergebnisse.
   - Entwirf die Architektur-Synthese:
     - Architekturen A (Ketten-Wort-Überdeckung), B (Ladung und Besetzung), C (KKT), D (Hybrid);
     - je Architektur: Messzahlen mit Quelle, stärkstes Gegenargument, Kosten und P(Erfolg);
     - der kritische Pfad zum Vollbeweis und die nächste Welle.
   - Sei adversarial und ehrlich.
2. **Theorie g11** (2-D-Ketten-/Taschen-Ungleichung) → `cloud/g11_notes.md` oder `.tex`.
   - Grundlage: `phase2/G/g11-chain2d/STATE.md` (Zwischenstand), `phase2/S3/s3-repairs/tex/chain_lemma_v2.tex`, `pocket_theorem_v2.tex`.
   - Führe den besten Kandidaten weiter: menschlicher Beweis oder Gegenbeispiel.
   - Nur kleine numerische Tests.
3. **LaTeX-Entwurf SEMI-E1-Rahmen** → `cloud/semi_e1_frame.tex`.
   - Grundlage: `phase2/S1/s1-scout/RESULT.md`, `phase2/S1/s12a-strut4/`, `phase2/S1/s12b-types/`, `phase2/S3/s3-tex/local_e1_v2.tex`.
   - Alle Hypothesen ausdrücklich; STRUT-4 und SLIDE-4 als offene Voraussetzungen markieren. Keine neuen Zahlen.
4. **Adversariale Reviews** → `cloud/reviews/*.md`, mit Schweregraden.
   - S4.1: `phase2/S4/s4-burns-scout`, besonders die Behauptung h_min exakt.
   - S8: `phase2/S8/s8-kleddamag`, Beweislogik und Aussagenumfang.
5. Laufend ein Protokoll in `cloud/BRUECKE_LOG.md`: was getan, welche Dateien, was offen. Regelmäßig committen und pushen.

## Prompt zum Einfügen in die Cloud-Sitzung
> Du bist die Cloud-Brücke des 17squares-Projekts. Repository lucasterix/17squares, Branch `solo/cloud-bridge`. Lies zuerst `CLOUD_HANDOFF.md` im Wurzelverzeichnis dieses Branches und halte dich strikt an dessen Rahmen: nur dieser Branch, Ergebnisse nach `cloud/`, nichts veröffentlichen, sparsam mit höchstens 2 Subagenten, ehrliche Status-Labels. Arbeite die Aufgaben 1–5 in der angegebenen Reihenfolge ab. Committe und pushe mindestens alle 30 Minuten und spätestens um 22:45 MESZ. Beende dann mit einer kurzen Zusammenfassung in `cloud/BRUECKE_LOG.md`.
