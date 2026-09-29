# Schritt 2: Rahmenzahl f ≤ 11 (ohne E1-Muster) und E1-Klassifikation

Stand: in Arbeit, Zahlen in `STATUS.md`. Alle Prüfungen sind Autor-Prüfungen; das unabhängige Review steht aus.

## Satz 2a/2b (Ziel)

Sei L ≤ U und P eine Packung von 17 abgeschlossenen Einheitsquadraten in [0, L]². Nach Skalierung auf Seite T (FRAMEWORK §0) sei f die Rahmenzahl bei D = 4/5 und c die Zahl der besetzten Ecken. Behauptet wird:

- **(2a)** f ≥ 11.
- **(2b)** Für f = 11 ist das Rahmenmuster das E1-Muster: 4 Ecken, Seitenzahlen (1, 2, 2, 2) bis auf D4.

Mit Schritt 1 (f ≤ 11) bleibt also nur das E1-Muster.

## Beweisaufbau

1. **f ≤ 4:** gebundenes Aggregat (13 Innen, 4 Rahmen), `step2/certificates/iv_fa4_cert.json`, dazu die Monotonie Γ_Innen ≥ Γ_Rahmen.
2. **f = 5:** gebundene Profile (12 Innen, c Ecken, 5 − c Seiten) für c = 0 … 4, `iv_f5_c{c}_cert.json`. Jedes f=5-Muster hat genau eines dieser Profile.
3. **f = 6 … 11, Profilfamilien (f, c):** Jede Familie ist ein gebundener Klassen-B&B (`tbnb.py`) über das Profil (17 − f Innen, c Ecken, f − c Seiten).
   - **Wurzelfälle nach dem Eckzonen-Lemma** (`ANALYSE_3333.md` §4): Je Ecke liegt in den beiden Zonen der Breite 2/5 höchstens ein Quadrat, an besetzten Ecken keines. Also gilt hL + hR ≤ 4 − c.
   - **Aufteilungen:** Innenring/Kern, x/y- und Winkelhälften (Gültigkeit: `ANALYSE_3333.md` §8).
   - **Blätter:** Jedes Blatt hat ein gebundenes Profilzertifikat, exakt geprüft mit `verify_classprofile.py` bzw. `verify_classprofile_batch.py` und teilweise per JS nachgerechnet (`verify_box.js`).
   - **Baumprüfung:** `tbnb_certify.py` spielt den Baum exakt nach, einschließlich Fallregel und Lemma-Ungleichungen.
   - **Ungebundene Einzel- oder Pool-Zertifikate** (`exact_pool.py`, alle D4-Bilder) ergänzen die Familien. Ein Beispiel ist das lokal erzeugte und in der Cloud nachgerechnete `u10_none_0334`.
4. **Vollständigkeit:** `verify_coverage.py` prüft alle Muster mit f = 5 … 11 ohne das E1-Muster gegen die Pools, die gebundenen Profile und die Familienberichte (PASS).

## Schritt 2c: E1-Klassifikation (Plan)

Ziel: Jede Packung mit E1-Muster liegt in SEMI-E1 (δ ≤ 3/100, ungeskaliert) oder in einer gelisteten Restbox um ein Atlasbecken.

- **Werkzeug:** ungebundener B&B (`bnb2.py`, Wurzel `bnb2_e1p`). Der gebundene Rahmen genügt hier nicht, weil er jedes Quadrat einzeln kanonisiert.
- **Skalierung:**
  - Es gilt δ(P) ≤ δ(P_T) + (1 − L/T)·2,3378.
  - Die eigene exakte Nachrechnung der Schranke s(17) > 4,66001 (`step2/kled466_replay`, PASS) gibt L ≥ 4,66001.
  - Damit genügen Restboxen mit δ(P_T) ≤ 0,0222.
- **Stand:** Der Erkundungslauf zeigt, dass der Hauptknoten um E1 den LP-Wert exakt 6 hat (Bedarf 6). E1 ist eine echte Packung bei L = T; der B&B muss also bis zur Restboxgröße teilen.
- **Offen:** eine effiziente Lokalisierung. Geprüft werden Domänenreduktion und eine Vorstufe mit gebundenem B&B plus exakter Einbettungsaufzählung.

## Evidenz

Wie in Schritt 1: exakte rationale Arithmetik (Kleddamag-Integer-Sweep, schnelle exakte Geometrie, FRAMEWORK §6) und ein zweiter Rechenkern in JS. Das unabhängige analytische Audit (Lemmata, Skalierung, Klassensemantik, Fallregeln) steht aus.

## Schnittstelle 2c → SEMI-E1 (Vorgabe des Solo-Leads, 29.09.2026; übernommen, Herleitung noch nicht geprüft)

Die Vorgabe kam über den Nutzer. Die Herleitung soll in `phase2/SCHNITTSTELLE_2c_E1.md` stehen; die Datei war am 29.09. um ~17:05 UTC auf keinem Remote-Branch auffindbar. Bis zur eigenen Prüfung der Herleitung sind die folgenden Konstanten **bedingt**.

- **Messung:** δ in SEMI-E1/LOCAL-E1 wird von der Ecke (0,0) aus gemessen, ohne Umskalierung des Containers (LOCAL-E1, Def. 4.1).
- **Voraussetzung der Verschiebung:** Die mittenbasierte Abschätzung aus FRAMEWORK §8 gilt nur mit einem Zusatz. Die Kernquadrate von E1 berühren alle vier Wände: 1, 6, 15 links; 5, 11, 14, 16 rechts; 11, 12 unten; 1, 10, 14 oben. Deshalb liegt kein P + t mit L < U in Fam, und P darf mittig in [0, U]² verschoben werden. Dann gilt SEMI-E1 Theorem C(i) bzw. x(i).
- **Übertrag:** Die Abweichung ist e(L) = x^T·L/T + (U − L)/2 − a. Sie ist linear in L und wird an den Endpunkten L = 4,66001 und L = U geprüft. Die gleichmäßige Konstante ist (1 − L_min/T)(T/2 − 1/2) = 0,0061.
- **Verbindliches Kriterium je Restbox:** ein exakter Enthaltenseins-Test, nur für die 13 Kernquadrate {0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16}.
  - Winkel: ± r rad.
  - Position: |x^T·L/T + (U − L)/2 − a_i| ≤ r an beiden L-Endpunkten.
  - Radius: r = 3/100 (Theorem C) oder 17/500 (Theorem x, laut Solo-Lead reviewt).
  - Gleichmäßige Toleranzen: Position ± 0,0239 bzw. ± 0,0279, Winkel ± 1,72° bzw. ± 1,95°. Die bisherige Schranke δ(P_T) ≤ 0,0222 ist damit gedeckt.
- **B&B-Vorgaben:**
  - Die Quadrate 2, 4, 9 und 13 werden **nicht** lokalisiert, sonst terminiert der B&B nahe E1 nicht.
  - Im E1-Bereich gilt als Abbruchgröße `res_pos = 0,02` und `res_deg = 2°`. Die Voreinstellung 0,05 kann den Test nie bestehen; maßgeblich ist der exakte Test.
- **Übergabeprüfer:** Die Solo-Seite hat angeboten, den exakten Übergabeprüfer zu bauen. Die Cloud nimmt das an. Ein getrennter Prüfer ist für die Unabhängigkeit wünschenswert. Unser B&B liefert die Restboxen mit exakten rationalen Grenzen und den Quadrat-Indizes nach E1-Nummerierung.
