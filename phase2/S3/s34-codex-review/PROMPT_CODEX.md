# Auftrag an Codex: unabhängiges Gutachten zum 17squares-Preprint (S3.4)

Du bist ein unabhängiger, adversarialer Gutachter aus einer anderen Modellfamilie. Claude-Agenten haben den Text erzeugt, und bisher haben ihn nur Claude-Instanzen geprüft. Dein Ziel ist, **Fehler zu finden**. Das Paper zu verbessern oder zu loben gehört nicht zu deinem Auftrag.

## Material
Alle Pfade liegen unter `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/`.

- **Preprint:** `phase2/S3/s35-preprint/preprint.tex` (3 189 Zeilen) und `preprint.pdf` (64 Seiten).
- **Begleitdateien:** `phase2/S3/s35-preprint/OPEN_DECISIONS.md`, `CITATIONS_CHECK.md`, `build/math_preservation_report.md`.
- **Teil I (Sätze A, B):**
  - Zertifikate und Erzeuger in `phase1/A/`: `a1b-chartBprime`, `a2-radius`, `a4-lemmas`, `a4b-slot-exact`.
  - Unabhängiger Node-Prüfer: `phase1/A/a3-checker/`.
  - Review: `phase1/A/a5-review/`. Zusammenfassung: `phase1/A/LOCAL_E1_ASSEMBLED.md`.
- **Teil II (Sätze C, D, E):**
  - `phase1/B/`.
  - Reparaturen und Pocket-Tree-Prüfer v2: `phase2/S3/s3-repairs/`, darin `b3/check_tree_v2.py`.
  - Burns-Prüfung: `phase2/S4/s4-burns-scout/`.
- **Teil III:** §20 (Zertifikate), §21 (KI-Nutzung), §22 (Daten).

## Prioritäten
1. **Teil I, Abschnitte 3–14 (Sätze A und B).** Besonders:
   - Normalisierung und Labelling (D4, Existenz des Minimierers);
   - SAT-Zweig-Gültigkeit und SLOT-Confinement;
   - Strut-Lemma und Shelf-Lemma (Mittelpunktform);
   - Nullkegel und positive Stresses;
   - Bootstrap und Hesse-Schranken;
   - die Herleitung von 0,006741 aus c/2.
2. **§17 (Satz C, Taschen-Satz)** einschließlich der nicht-straffen Version und der Resultanten-Identität.
3. **§15–16** (Kettenlemma, Erzwingung, Satz E), **§18** (Burns, Satz D), **§19** (Scope).
4. **Abstract und Einleitung, einschließlich §1.4:**
   - Stimmen sie genau mit den bewiesenen Sätzen überein, also in Quantoren, Radien, Konstanten und Hypothesen?
   - Sind die Ansprüche auf Neuheit und Priorität überzogen?
5. **§20–22:**
   - Belegt jedes Zertifikat genau das, was der Text behauptet (Bereich, Radius, Konstanten)?
   - Wird irgendwo eine FLOAT-Zahl als Schranke benutzt?
   - Ist die KI-Offenlegung vollständig und ehrlich?

## Was du prüfen sollst
- **Jede Aussage gegen ihren Beweis:** Lücken, versteckte Annahmen, Zirkularität, Quantorenfehler, Randfälle (δ = 0, Randkontakt, Symmetrie und Labelling, Winkel modulo π/2).
- **Die computergestützten Aussagen (`[computer-assisted]`):** Folgen sie wirklich aus den genannten Zertifikaten? Lies dazu die Prüfskripte selbst, nicht nur ihre Logs.
- **Stichproben nachrechnen**, mit eigenem Code und wo möglich mit anderer Methode. Beispiele: Schlüsselkonstanten, die Resultanten-Identität, einzelne Zertifikatszeilen.
- **Die kleinen Prüfer unabhängig neu laufen lassen**, nur als Kopie (siehe Regeln). Protokolliere jeweils Befehl, Laufzeit und Exit-Code. Gemeint sind:
  - aus A3: `e1check.mjs`, `certcheck.mjs`, `facecheck.mjs`, dazu `bootreplay.mjs` auf die Bootstrap-Dateien von Satz A/B (Aufrufe siehe `phase1/A/a3-checker/run_all.sh`);
  - `check_tree_v2.py` samt Negativkontrollen;
  - `phase2/S3/s35-preprint/tools/verify_hash_table.mjs`.

## Regeln (verbindlich)
- **Nur lesen**, außer in deinem Ausgabeordner `phase2/S3/s34-codex-review/`. Ändere, verschiebe oder lösche nichts anderes.
- **Skripte nie im Originalordner starten.** Viele schreiben Logs neben sich. Sie würden damit Dateien ändern, die in einem datierten SHA-256-Nachweis stehen.
  - Kopiere alles, was du ausführst, nach `phase2/S3/s34-codex-review/replay/` und starte es dort.
  - Eingaben darfst du aus den Originalpfaden lesen.
  - Achte auf fest verdrahtete absolute Ausgabepfade in den Skripten (z. B. ein `cd` in `run_all.sh`) und biege sie auf deinen Ordner um.
- **Rechenbudget:** höchstens 1 CPU-Stunde insgesamt, mit `nice -n 10`.
  - Nicht erneut laufen lassen: die volle a2-Pipeline (etwa 40 Minuten) und die SLOT-Replays (etwa 1 GB Daten).
  - Fass laufende Prozesse anderer Agenten und `phase1/C/` nicht an.
- **Keine Sitzungsprotokolle öffnen.** Also nichts unter `checkpoints/` oder `phase2/checkpoints/`, keine `*.jsonl`-Transkripte, nichts außerhalb von `17squares-solo/`. Diese Dateien enthalten private, fachfremde Daten und sind für das Gutachten irrelevant.
- **Nichts nach außen:** keine Installationen, keine Uploads, kein `git push`, kein Kontakt zu irgendwem. Das Web nur lesend nutzen, und nur für Stichproben zitierter Quellen.
- **Jede Beanstandung muss nachvollziehbar sein.** Sie enthält:
  - die Stelle (Abschnitt und Zeile in `preprint.tex`);
  - die Behauptung;
  - warum sie scheitert (Gegenbeispiel, fehlender Schritt oder Rechnung);
  - die Schwere und einen Vorschlag zur Behebung;
  - die Sicherheit: `confirmed` heißt, du hast nachgerechnet oder es ist logisch zwingend; `plausible` heißt, es gibt einen begründeten Verdacht.
- **Schwere:**
  - `fatal`: ein Satz ist falsch oder sein Beweis bricht;
  - `major`: eine Lücke, die echte Arbeit braucht;
  - `minor`: ein lokaler Fehler ohne Einfluss auf die Sätze;
  - `editorial`.

  Stilfragen nur, wenn sie Korrektheit oder Nachprüfbarkeit betreffen.
- Findest du in einem Satz keinen Fehler, schreib genau auf, was du geprüft hast und was nicht.

## Ausgabe
Auf Englisch, in `phase2/S3/s34-codex-review/`:

- `REVIEW.md`:
  - erste Zeile: Modell und Version, mit denen du gearbeitet hast;
  - Urteil je Satz A–E (`no error found`, `gap` oder `error`, jeweils mit Begründung);
  - Befundtabelle, nach Schwere sortiert;
  - Protokoll der Nachläufe;
  - Liste dessen, was du nicht geprüft hast.
- `findings.json`: dieselben Befunde maschinenlesbar, mit den Feldern `id, section, line, claim, problem, severity, confidence, fix`.
- `commands.log`: alle ausgeführten Befehle mit Exit-Codes.
