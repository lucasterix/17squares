# Schritt 1: Höchstens 11 Rahmenquadrate

Stand: in Arbeit, siehe `STATUS.md`. Dieses Dokument enthält Satz, Beweisaufbau und Evidenz. Alle Prüfungen sind Autor-Prüfungen; das unabhängige Review steht aus.

## Satz

Sei L ≤ U und P eine Packung von 17 abgeschlossenen Einheitsquadraten in [0, L]². Dann haben höchstens 11 Quadrate von P einen Zentrumsabstand < (4/5)·L/T zum Rand. Dabei ist T = 4675530093604551/10¹⁵.

Äquivalent, nach Skalierung auf Seite T (FRAMEWORK §0): Die Rahmenzahl f bei D = 4/5 erfüllt f ≤ 11.

## Beweisaufbau

1. **Skalierung** (FRAMEWORK §0).
   - Jede Packung bei L ≤ T geht in eine Packung bei Seite T über.
   - Dabei werden die Zentren mit T/L gestreckt, und jedes Quadrat wird um sein Zentrum auf Seite 1 geschrumpft.
   - Winkel bleiben gleich, Wandabstände werden mit T/L multipliziert.
2. **Lemma A.** Höchstens 4 Quadrate sind nahe an einer Wand (Sehnenargument, FRAMEWORK §1).
3. **Lemma B.** Höchstens 1 Quadrat ist nahe an zwei benachbarten Wänden.
4. **Rahmenmuster.**
   - Jede Packung hat ein Muster (besetzte Ecken, Seitenzahlen je Wand) mit s_W + #Ecken(W) ≤ 4.
   - Bis auf D4 gibt es für f ≥ 12 genau 57 Muster: 32 mit f = 12, 15 mit f = 13, 7 mit f = 14, 2 mit f = 15 und 1 mit f = 16.
   - Die Aufzählung wurde doppelt geprüft: `frame_patterns.py` und unabhängig `check_patterns.py` mit D4 über Koordinaten. Beide liefern dieselben Anzahlen für alle f.
5. **Ausschluss jedes Musters** durch ein Ladungszertifikat (FRAMEWORK §2), entweder:
   - gebunden (D4-invariante Gewichte) für ganze Profile, per Monotonie auf alle Muster mit gleicher Eckenzahl ausgedehnt; oder
   - ungebunden für ein Muster. Die exakten Minima der 9 Standardklassen (Pool) schließen dann jedes Muster aus, von dem ein D4-Bild Σ n_k Γ_k > M erfüllt.
6. **Vollständigkeit der Überdeckung.** `verify_coverage.py` ist eine zweite, unabhängige Implementierung (D4 über Koordinaten). Sie prüft für alle 57 Muster die Ungleichung aus den exakt verifizierten Minima.

## Zertifikate (in `step1/certificates/`)

| Zertifikat | Art | deckt ab | Prüfung |
|---|---|---|---|
| `iv_f12_c4` | gebunden, Profil (5 Innen, 4 Ecken, 8 Seiten) | alle Muster mit 4 Ecken | exakt (Python) und JS identisch |
| `iv_f12_c3` | gebunden, Profil (5, 3, 9) mit Monotonie Γ_Seite ≥ Γ_Innen | alle Muster mit 3 Ecken | exakt (Python) und JS identisch |
| `u12_BLBR_2323` | ungebunden | f = 13 … 16 vollständig, 3 Muster mit f = 12 | exakt; Pool-Minima per JS identisch |
| `u12_none_0444`, `…_1344`, `…_1434`, `…_2244`, `…_2334`, `…_2343`, `…_2424`, `u12_BL_2342` (weitere folgen) | ungebunden | eigenes Muster und weitere per Pool | exakt; Pool-Minima per JS identisch |

## Das Muster (3,3,3,3) ohne Ecke: gebundener B&B (in Arbeit)

Kein einzelnes Ladungszertifikat kann (3,3,3,3) ausschließen, siehe `ANALYSE_3333.md`:
- Für das D4-invariante Muster ist das ungebundene LP gleich dem gebundenen.
- Das Gitter-LP des vollen Systems liegt exakt beim Bedarf 5.

Der Nachweis läuft deshalb über einen gebundenen Klassen-B&B für das ganze Profil (5 Innen, 0 Ecken, 12 Seiten). Das Profil deckt alle f=12-Muster ohne Ecke ab.

1. **Wurzelfälle (Eckzonen-Lemma):**
   - An jeder Ecke gibt es zwei Zonen der Breite W = 2/5 am Wandende, mit Zentren in [D, D+W] × [1/2, D).
   - In beiden Zonen zusammen liegt höchstens ein Quadrat, denn der Zentrumsabstand ist ≤ (D+W−1/2)·√2 < 1.
   - Die Seitenquadrate werden deshalb nach ihrem kanonischen Bild in Zone links (hL), Zone rechts (hR) und Mitte eingeteilt, mit hL + hR ≤ 4. Das ergibt 15 Fälle.
2. **Aufteilungen im Baum:**
   - Innenring/Kern eines D4-invarianten Quadratstücks. Ist der kleinste Wandabstand < R, wird diese Wand nach unten gedreht und das Quadrat liegt im Ring; sonst liegt es im Kern.
   - x-, y- und Winkelhälften.
   - Die Kinder (k, n−k) decken den Knoten jeweils ab.
3. **Blätter:** Jedes Blatt hat ein gebundenes Profilzertifikat mit den Gewichten des Knotens oder eines Vorfahren. Es wird exakt geprüft (`verify_classprofile.py` bzw. `verify_classprofile_batch.py`) und mit `verify_box.js` nachgerechnet.
4. **Prüfung des Baums:** `tbnb_certify.py` spielt ihn exakt nach, einschließlich der Fallliste und der Lemma-Ungleichungen in rationaler Arithmetik.

Stand: Die Fälle (0,0) und (0,1) sind numerisch ausgeschlossen. (0,0) ist zusätzlich exakt PASS mit Überschuss 74706669.

## Evidenzstufen

- **Exakte Arithmetik.** Alle Minima werden mit Kleddamags Integer-Sweep berechnet (exakte Geometrie).
  - Seit der Umstellung läuft die schnelle Variante, die das Minimum nachweislich nicht ändert (FRAMEWORK §6).
  - Gegen die Originalroutine wurde sie auf 1.680 Zufallsfällen ohne Abweichung verglichen.
- **Zweiter Rechenkern.**
  - Gebundene Zertifikate: `verify_box.js`, Kleddamags BigInt-Code mit Boxpolygon.
  - Ungebundene Zertifikate: `verify_untied.js`, selbstbeschreibendes Format (FRAMEWORK §7). Es wurden alle 9 Poolminima nachgerechnet, nicht nur die des eigenen Musters.
- **Offen.** Das unabhängige analytische Audit (Lemmata A und B, Skalierung, Klassensemantik, Musterlogik) steht aus; alle Prüfungen sind Autor-Prüfungen.

## Abschluss (29.09.2026)

Mit dem gebundenen B&B für (3,3,3,3) in `step1/tbnb_3333/` sind **alle 57 Muster mit f ≥ 12 ausgeschlossen** (`step1/coverage_12_16.txt`).

- **(3,3,3,3):**
  - 50 Blätter, keine offenen Knoten.
  - Alle 50 Blattzertifikate sind exakt PASS, der kleinste Überschuss beträgt 793096 Einheiten.
  - Der Baum ist mit Eckzonen-Fallregel und Lemma-Ungleichungen exakt nachgespielt (`tbnb_certify.py`, mit den Reparaturen S1/S2 aus CLOUD_DECISION Nachtrag 11).
  - Die JS-Nachrechnung stimmt für alle 50 Blätter in Status, Überschuss und allen Klassenminima überein. 49 Blätter hat der Server gerechnet, eines die Cloud; angenommen wurde jede Ausgabe nur bei passendem Zertifikats-Hash.
- **Evidenzstufe:** Autorprüfung mit zwei unabhängigen Rechenkernen.
  - Das adversarielle Review der Solo-Seite (`solo/step3:an_cloud/PHASE_A_FUER_CLOUD.md`) fand keinen fatalen Fehler; seine beiden ernsten Befunde sind behoben.
  - Die Master-Annahme nach `control/RESULT_REVIEW.md` steht aus.
