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

## Evidenzstufen

- **Exakte Arithmetik.** Alle Minima werden mit Kleddamags Integer-Sweep berechnet (exakte Geometrie).
  - Seit der Umstellung läuft die schnelle Variante, die das Minimum nachweislich nicht ändert (FRAMEWORK §6).
  - Gegen die Originalroutine wurde sie auf 1.680 Zufallsfällen ohne Abweichung verglichen.
- **Zweiter Rechenkern.**
  - Gebundene Zertifikate: `verify_box.js`, Kleddamags BigInt-Code mit Boxpolygon.
  - Ungebundene Zertifikate: `verify_untied.js`, selbstbeschreibendes Format (FRAMEWORK §7). Es wurden alle 9 Poolminima nachgerechnet, nicht nur die des eigenen Musters.
- **Offen.** Das unabhängige analytische Audit (Lemmata A und B, Skalierung, Klassensemantik, Musterlogik) steht aus; alle Prüfungen sind Autor-Prüfungen.
