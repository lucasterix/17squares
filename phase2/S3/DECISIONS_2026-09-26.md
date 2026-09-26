# Entscheidungen zum Preprint (OPEN_DECISIONS S3.5), 26.09.2026

Der Nutzer hat am 26.09.2026 gegen 18:45 MESZ entschieden; vorbereitet wurde das in einer Helfer-Session. Grundlage ist `S3/s35-preprint/OPEN_DECISIONS.md`. Diese Datei ändert keine bestehenden Dateien.

## Kurzfassung
- **Erst weiterforschen.** Vorerst gibt es kein Posting, keine Zenodo-Veröffentlichung und keinen Kontakt nach außen. Die Priorität sichern der Hash-Datensatz und die OTS-Stempel.
- **Ein langes Paper** mit den Teilen I–III. Ergebnisse aus Welle 1 kommen nach der PLAN-Regel hinein.
- **Prüfung:** Das Cross-Modell-Review durch Codex (gpt-6-astra) läuft jetzt. Die Suche nach einem Endorser, der zugleich liest, wird vorbereitet; Kontakt gibt es erst nach Freigabe durch den Nutzer.

## 1. Autor
- Einziger Autor ist der Nutzer, mit Klarnamen: „Independent researcher, [STADT], Germany“, dazu [E-MAIL]. Name, Stadt und E-Mail trägt der Nutzer nach.
  - Es gibt keine Co-Autoren. Im Repo steht nur seine Git-Identität, 102 Commits. Die übrigen Beiträge stammen von KI-Agenten und gehören in §21.
- Modellversionen für §21, belegt aus den Sitzungsprotokollen:
  - Claude Opus 5.5 (`claude-opus-5-5`) in Claude Code / Agent SDK: alle Claude-Sitzungen vom 22. bis 26.09.2026.
  - OpenAI Codex mit `gpt-6-astra`: Master-Agent des Projekt-Repos und Team B, 22. bis 25.09.2026. Beleg: `~/.codex/sessions`.
  - Die Repo-Phase wird in §21 genauso beschrieben: Ein Codex-Master koordinierte Forschungsteams aus Claude- und Codex-Agenten. Danach entfällt `[AUTHORS: confirm]`.
  - Woher `SOLUTION_20260922_2045.tex` stammt (Agenten-Workspace vom 22.09., vor dem Repo-Start), bestätigt der Nutzer.
- Menschlicher Beitrag in §21, wahrheitsgemäß; der Nutzer passt ihn an, falls er mehr geprüft hat. Er hat die Ziele gesetzt, die Arbeitsweise der Agenten aufgesetzt, Pläne, Budgets und Downloads freigegeben und über die Form der Veröffentlichung entschieden. Die Beweise hat er nicht Zeile für Zeile geprüft.
- In §21 wird der Satz „the session records of the agents are available“ ersetzt durch „are retained by the author and can be made available to referees on request“.

## 2. Prüfung vor dem Posten
- **S3.4 jetzt: Cross-Modell-Review des ganzen Preprints durch Codex (gpt-6-astra).**
  - Der Nutzer startet es selbst mit `S3/s34-codex-review/PROMPT_CODEX.md`; die Ausgabe landet in `S3/s34-codex-review/`.
  - Der Lead prüft die Befunde, übernimmt sie nicht blind, und arbeitet sie ein. Mathematische Befunde haben Vorrang.
  - Warum jetzt: SEMI-E1 baut auf LOCAL-E1 auf. Ein Fehler in Teil I muss vorher gefunden werden.
- **Referee-Guide** (3–5 Seiten) für Teil I und §17. Er nennt die tragenden Lemmata und was jedes Zertifikat leistet, zeigt, wo das Risiko liegt, und sagt, was ein Leser in 2–3 Stunden prüfen kann.
- **Kandidatenliste für Endorser und Leser**, recherchiert nur lesend im Web, zu jedem Namen Links auf seine arXiv-Mathe-Arbeiten der letzten 3 Monate bis 5 Jahre. Boris Alexeev steht zuerst.
  - **Kein Kontakt ohne ausdrückliche Freigabe des Nutzers.**
  - Die Frist für die Lektüre (14 Tage) beginnt erst mit dem Kontakt.

## 3. arXiv
- Primär math.MG, Cross-List math.CO. MSC 2020: 52C15; 05B40; 68V05 (statt 90C57).
- Ein Endorsement ist Pflicht. Seit Dezember 2025 (Mathematik) bzw. 21.01.2026 (alle Bereiche) genügt eine Institutions-Mail allein nicht mehr.

## 4. Lizenz
- Das Paper erscheint unter CC BY 4.0; die Wahl ist unwiderruflich.
- Im Archiv stehen Daten und Text unter CC BY 4.0, Code unter MIT.
- Die Kleddamag-Kopie bleibt unverändert, mit MIT-Lizenztext.

## 5. Datenarchiv (vorbereiten, nicht veröffentlichen)
- Das Archiv kommt auf Zenodo. Die DOI wird erst zur Veröffentlichung reserviert.
- Inhalt: alle 1 178 Dateien von `provenance/PROVENANCE_20260926T115006Z.tsv`, **byte-gleich**.
  - Die `/Users/`-Pfade werden NICHT entfernt. 647 Dateien enthalten solche Pfade, und jede Änderung würde SHA-256 und OTS-Nachweis brechen. Das Archiv-README erklärt das.
  - Dazu kommen die späteren Arbeitspakete mit MANIFEST, die OTS-Dateien und der Preprint-Build.
- **Nicht ins Archiv:**
  - die Roh-Transkripte `checkpoints/*/*.jsonl` und `phase2/checkpoints/*/*.jsonl`. Alle 68 enthalten private Daten aus einem anderen Projekt. Keines steht im Hash-Datensatz.
  - `work/` (Scratch).
- Vor jedem Upload wird nach Secrets und projektfremden Begriffen gescannt. Der Stichtest vom 26.09. ergab: Hash-Datensatz sauber, Digests PROGRESS/RESULT sauber.
- Die SLOT-Daten werden gepackt, so wie im Datensatz.
- ProjectRepo: Option (b). `SOLUTION_20260922_2045.tex` und die zugehörige `.sha256` kommen ins Archiv, zitiert wird das Archiv. Das Repo bleibt privat.
- Tabellenzeile „earlier certificate for E1 (unpublished, project archive) 6·10⁻⁶“: Entweder die zugehörige Datei kommt ins Archiv, oder die Zeile wird gestrichen. Der Lead macht einen Vorschlag.

## 6. Ancillary files
- Ja: der A3-Node-Prüfer, der Pocket-Tree-Prüfer v2, `verify_hash_table.mjs` und ein README mit dem Aufruf gegen die Archivdaten. §22 listet sie auf.

## 7. Zuschnitt
- **Ein langes Paper** (Option A). Der Titel wird an beide Teile angepasst; der Lead schlägt ihn vor.
- Die langen Zertifikatstabellen aus §20 und `ch_numerics` wandern in einen Anhang.
- Burns (§18) bleibt drin.
- Ergebnisse aus Welle 1 kommen nur hinein, wenn sie BEWIESEN bzw. VERIFIZIERT-EXAKT und reviewt sind (PLAN-Regel). Kandidaten:
  - S1.5: das Fenster (0,45; 0,65);
  - S4.2: der offene Burns-Typ;
  - S3.3: der zweite Prüfer, der das Caveat „Independence“ ausräumt;
  - S1.3: SEMI-E1, falls es zustande kommt.
- Danach werden `tools/check_math_preserved.py` und die Schnitttabelle aktualisiert.

## 8. Timing
- **Erst weiterforschen.** Über das Posting wird frühestens nach dem Ausgang von SEMI-E1 (S1.3) bzw. G2 entschieden; der Nutzer entscheidet.
- Priorität jetzt:
  - `ots upgrade` für die offenen Stempel;
  - ein neuer datierter Hash-Datensatz mit OTS über alle Ergebnisse seit 26.09., 11:50 UTC (Preprint, S3.x, S8, fertige Pakete aus Welle 1);
  - dasselbe bei jedem weiteren Meilenstein wiederholen.
- **Stolperdraht:** Front-Check, nur lesend, bei jedem Meilenstein-Bericht, spätestens alle 3 Tage. Er umfasst Kleddamag, Guzhou, jlevy/squares einschließlich der PRs, Mira, Burns und eine arXiv-Suche.
  - Veröffentlicht jemand ein lokales Resultat um E1 oder eine Typ-Optimalität, wird das sofort gemeldet. Dann entscheidet der Nutzer über schnelles Posten.
- S3.3 (zweiter Prüfer für Teil I) startet mit Priorität, denn er prüft zugleich die Grundlage für SEMI-E1.

## 9. Höflichkeit und Priorität
- Vorabinfos an Burns, jlevy und Kleddamag werden als Entwürfe vorbereitet, aber **nicht gesendet**. Der Nutzer versendet sie erst vor dem Posten.
- Die Bemerkung zu Gensane–Ryckelynck bleibt als neutrale Fußnote.
- Mira: Der Fragetext (GitHub-Issue) wird vorbereitet, aber nicht gesendet.

## 10. Technik
- Der pdflatex-Test kommt erst vor dem Posten; bis dahin reicht tectonic. Optionen dann: BasicTeX (≈ 100 MB) oder die arXiv-Vorschau, die erst nach dem Endorsement zugänglich ist.
- Die Datumszeile wird bei der Einreichung angepasst.
- Göbel bleibt „partial“; das blockiert nichts.
- Danksagung als Entwurf:
  - Dank an alle, die offene Tabellen, Repositories und Zertifikate pflegen: Ellsworth/Friedman, Squares Project, Kleddamag, Burns, Guzhou, Mira.
  - Später kommt der Leser dazu, mit seiner Zustimmung.
  - KI wird in §21 offengelegt, nicht bedankt.
