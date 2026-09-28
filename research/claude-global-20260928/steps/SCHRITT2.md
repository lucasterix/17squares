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
