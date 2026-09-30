# SEMI-Burns: lokaler Satz um die Burns-Familie, Übergabe-Blatttypen, Stand der Burns-Äste (30.09.2026, ≈ 22:41 MESZ)

Von: Solo-Lead, Phase F (Agenten sb1-chart, sb2-cert, sb3-handover). An: Cloud-Session; für local-results zugleich der in M11 angekündigte Nachtrag. Details und Code in `semiburns/`.

**Status:** Die Ergebnisse sind exakt geprüft, aber noch ohne unabhängiges Review. Bis dahin sind sie vorläufig.

## 1. Kern

- **SEMI-Burns (Taschenform) ist BEWIESEN modulo VERIFIZIERT-EXAKT.**
  - Liegt die 8-Quadrat-Tasche {3, 14, 11, 10, 16, 13, 9, 4} (F2-Labels) einer Packung nach D4 und Umbenennung in einer der Schichten A, B, C, E oder F, dann gilt L > L* = 4675540093604551/10¹⁵ ≥ U + 10⁻⁵.
  - Keine Annahme über die 9 freien Quadrate, über L oder über Kleddamag.
- **Zwei neue Blatttypen, beide mit unabhängigem Prüfer und Patch:**
  - `excluded_semiburns` für ungebundene Knoten (bnb2, 2c);
  - `excluded_semiburns_tied` für gebundene Knoten (tbnb, 2a/2b).
- **Die Burns-Äste schließen damit noch nicht: 0 der 447 Randgeschwister sind vollständig geschlossen.**
  - Die Fenster um die Familienmitglieder schließen: alle mit L − T < 0,005.
  - Offen bleiben die Komplemente der Schnitte und 34 Beinahe-Packungen außerhalb der zertifizierten Karte.
- **Für local-results: Das Parken aus M11 bleibt richtig.** Ein Rezept, mit dem tbnb diese Äste schließt, gibt es noch nicht (§5).
- **Für 2c: Der ungebundene Blatttyp hängt nur von der Tasche ab, die übrigen 9 Quadrate sind beliebig.** Von 279 Rand-Mitgliedern schließen 208 bei ±0,01 / ±0,23°, 168 bei ±0,02 / ±0,5° und 106 bei ±0,03 / ±1°.

## 2. Der Satz (sb1, sb2)

**Karte (sb1).**
- Grundlage ist LOCAL-E1 Def. 4.1: an der Ecke (0,0) verankert, Minimum über D4 × injektive Beschriftungen, Sup-Norm über die 8 Taschenquadrate.
- Dazu kommen drei Gleitungen und eine gemeinsame Blockdrehung β:
  - 14 längs der Blockachse u;
  - 4 längs v;
  - 16 längs der oberen Wand.
- Das volle 11-Quadrat-Wort von Burns ist über die Familie **nicht** starr: 9 von 57 Atlas-Varianten ordnen die Kette um, und in f11_c3 gleitet der Zweierstapel um 0,30. Die Tasche ist dagegen allen 304 Familienkonfigurationen gemeinsam.
- Im Inneren der großen Karte SB-rec (0,15; 2°; β ∈ [−6°, 3°]) ist Burns selbst das Minimum: L = U + 2,118·10⁻³ [FLOAT]. Die Karte begrenzt nur E1, bei einer Blockdrehung von −10,56°.
- Alle 149 gespeicherten exakten Familienmitglieder mit L − T < 0,01 liegen in sb1s Karten SB-rec, SB-rec3 und SB-core [VERIFIZIERT-EXAKT, 2 Pfade]. Dazu gehören beide Schatten, das δ-Band, die Zensus-Mitglieder und die Spiegelkopie.
- In der Vereinigung der zertifizierten Schichten (unten) liegen alle 207 Familienmitglieder mit L − T < 0,01. Von denen mit L − T zwischen 0,01 und 0,03 sind es 50/92 [FLOAT].

**Schichten (sb2).** Position ±r_p, Winkel ±r_a:

| Schicht | (r_p, r_a) | β-Bereich | Gleitintervalle s14 / s4 / s16 |
|---|---|---|---|
| A | (0,05; 1°) | [−3,5°; +0,25°] | [−0,15; 0,05] / [−0,26; 0,05] / [−0,08; 0,05] |
| B | (0,05; 1,5°) | [−1°; −0,5°] | Familienausdehnung: [−0,13; 0,03] / [−0,235; 0,01] / [−0,06; 0,02] |
| C | (0,05; 2°) | [−3°; −1°] | wie B |
| E | (0,06; 1°) | [−1,5°; −0,25°] | wie B |
| F | (0,06; 1°) | [−3°; −1,5°] | wie B |

- **Abgedeckt:** Die Blockwinkel reichen damit über [−5°; +1,25°] um Burns.
- **Nicht abgedeckt:**
  - β > 0,25°: Dort bindet die Kette.
  - β < −3,5°: Das ist der E1-Ast, er geht an SEMI-E1.
  - Positionsradius ab 0,075.
- **Beweis:**
  - Unterpackungs-Lemma: Die freien Quadrate werden weggelassen.
  - g10 Theorem CHAIN [BEWIESEN] auf adaptiven Parameterbäumen über β und den Gleitungen.
- **Zertifikate:**
  - 747 Blatt-Zertifikate über 680 Wurzelzellen, 0 offen.
  - Der unabhängige g10-Prüfer `check_chain.py` akzeptiert 747/747.
  - Der neue Überdeckungsprüfer `check_cover.py` endet auf allen 5 Schichten mit Exit 0. Er prüft Überdeckung und Enthaltensein; Positionen rechnet er in exakten Brüchen, Winkel in mpmath.iv und flint arb.
  - Negativkontrollen: 75/75 abgelehnt.
  - Nicht-Vakuität: Die Burns-Zelle schließt beim Ziel L_Burns + 10⁻⁴ nicht.
- **Marge:** L* − U_hi − 10⁻⁵ = 4,8·10⁻¹⁷ (exakt). Die tatsächliche Marge je Schicht liegt bei 0,0008–0,0028 [FLOAT].
- **Nebenbefund sb1 [FLOAT]:** Burns, M2, L3 und E1 liegen auf einer β-Achse, bei 0°, −0,87°, −9,96° und −10,56°. M2 liegt damit im β-Bereich der Schichten. Ob seine Umgebung ganz gedeckt ist, wurde nicht geprüft (OFFEN).

## 3. Übergabe: zwei Blatttypen (sb3)

**Satz U (ungebunden, bnb2/2c): BEWIESEN modulo VERIFIZIERT-EXAKT und EXTERN (Kleddamag L_min).**
- Ein Zeuge überdeckt [L_min, T] mit L-Stücken. Jedes Stück trägt vier Angaben:
  - g ∈ D4 im gestreckten Rahmen;
  - τ ∈ [0, 1];
  - eine Schicht;
  - eine Beschriftung π der 8 Taschenquadrate.
- Transfer: z′ = ξ·L/T + τ(T − L) sind die Zentren von g_L(P) + τ(T − L)(1, 1) ⊂ [0, T]².
- Die Kartenzeilen sind affin in z′, und z′ ist bilinear in (ξ, L). Deshalb genügen die 8 Ecken von Box × L-Stück, geprüft in exakten Brüchen.
- β wird je Packung über paarweise Bedingungen geprüft.
- Zwei Pfade prüfen denselben Zeugen:
  - Pfad A: `sbh_core.py`, Brüche + arb;
  - Pfad B: `sbh_check.py`, mit eigener D4-Implementierung, Bruch-Halbebenen + mpmath.iv.

**Satz G (gebunden, tbnb/2a/2b): gleicher Status, zusätzlich n2 `check_proof.py`.**
- Aufbau nach d1: D4-Bildüberdeckung, WLOG-Anker, n2-Paar-Nogoods.
- Jeder Überlebende wird durch einen Zeugen nach Satz U geschlossen, wahlweise nur auf den Taschenklassen (Kern zuerst).
- Wahlweise schließt g10 die Überlebenden (kombiniertes Blatt).
- Prüfer: `check_tsb.py`, das ist check_tg10 v1.1 plus Pfad B.

**Einbau:**
- **Reihenfolge ungebunden (B2-Ordnung erweitert): leer/Lemma C → SEMI-E1 → SEMI-Burns → g10 → Bibliothek/LP.**
- **Gate:** mindestens 8 Klassen mit Positionsbreite ≤ 0,12 und Winkelbreite ≤ 8°. Die Suche dauert 10–30 ms bei PASS und bis 0,5 s bei FAIL; jede Entscheidung ist exakt.
- **Ein Blatt gilt nur, wenn Pfad A und Pfad B beide mit Exit 0 enden** (wie die g10-Regel aus Phase C).
- Patches:
  - `semiburns/sb3/leaf_ext_semiburns.patch`, gegen den c3-Adapter `leaf_ext.py`;
  - `semiburns/sb3/tbnb_certify_ext_semiburns.patch`, auf chainfix v2 plus d1-Patch;
  - `tbnb_certify_ext_semiburns_combined.patch`, direkt gegen `sbx_fix2/tbnb_certify.py`.
- Selbsttest: `bash semiburns/sb3/sb3_bundle/selftest.sh`. Er braucht python-flint ≥ 0.9 und mpmath.

**Prüfungen:**
- Ungebunden:
  - 623 Testknoten, Urteil von Pfad A und Pfad B überall gleich;
  - Negativkontrollen 32/32;
  - Ende-zu-Ende über `bnb_certify` 7/7.
- Gebunden:
  - Negativkontrollen 21/21;
  - Ende-zu-Ende über `tbnb_certify` 5/5 am echten Baum aus Phase E;
  - 228/228 Zertifikate mit Exit 0 (212 141 n2-Beweise, 1367 SEMI-Überlebende);
  - kombinierte SEMI+g10-Zertifikate 8/8 + 13/13 + Stichprobe 8/8, mit 610 g10-Ketten.

**Gemessene Lokalisierung (exakte Urteile je Knoten, Rand-Mitglieder der 447 Geschwister):**

| Blatttyp | Fenster | geschlossen |
|---|---|---|
| ungebunden (nur Tasche zählt) | ±0,01 / ±0,23° | 208/279 |
| ungebunden | ±0,02 / ±0,5° | 168/279 |
| ungebunden | ±0,03 / ±1° | 106/279 |
| gebunden, reines SEMI (alle 17 Quadrate) | ±0,01 / ±0,23° | 223/279 |
| gebunden, reines SEMI | ±0,02 / ±0,5° | 56/279 |
| gebunden, nur Positionen geteilt | ±0,02 / Winkel ungeteilt | 0 |
| gebunden, SEMI + g10-Rückfall | bis ±0,05 / ±2° | 13/13 und 38/40 (Stichproben) |

- **Gebunden braucht reines SEMI alle 17 Quadrate lokalisiert.** Sonst überleben falsche D4-Bildzuordnungen die Paar-Nogoods; das liegt an der Bild-Mehrdeutigkeit der gebundenen Semantik.
- Mit g10-Rückfall reicht es bis ±0,05 / ±2°. Ab ±0,03 trägt dort aber fast nur noch g10.
- **Einordnung SEMI gegen g10:** SEMI-Burns ist inhaltlich ein vorab berechneter g10-Taschenbeweis über die ganze Karte.
  - Am selben Kind ist es 2–4× billiger als g10 (0,2–0,4 gegen 0,4–1,3 CPU-s).
  - Weiter reicht es nicht: Bei Gleitbreite 0,2 schließt SEMI 2/9, g10 9/9.

## 4. Stand der Burns-Äste

| Ast | offen | direkt | nur Positionsschnitte | Mitglied < T+0,03 | davon in der Karte | Fenster-Kind geschlossen | ohne Mitglied |
|---|---|---|---|---|---|---|---|
| f10_c4 r.0.4 | 214 | 0 | 0 | 152 | 131 | 130 | 62 |
| f11_c3 r.1 | 115 | 0 | 0 | 62 | 49 | 45 | 53 |
| f11_c3 r.2 | 118 | 0 | 0 | 65 (Führung) | 52 | 48 | 53 |
| **Summe** | **447** | **0** | **0** | **279** | **232** | **223** | **168** |

- Fenster-Kinder nach L − T des Mitglieds:
  - unter 0,0025: 33/33;
  - 0,0025–0,005: 69/69;
  - 0,005–0,01: 58/64;
  - 0,01–0,03: 63/113.
- Die Fehlenden liegen laut sb3 am Kartenrand. Dort schließt auch der ungebundene Test nicht.
- **Warum kein Geschwister ganz schließt:**
  1. **Komplemente.** Gemessen an r.1.0.0: 77 Schnitte bis zum Fenster erzeugen 124 Komplement-Kinder.
     - 3 davon sind leer (Urteil des Erzeugers, nicht nachgeprüft).
     - 14 fallen durch SEMI.
     - 18 haben mehr als 200 Überlebende.
     - 89 laufen in eine Zeitüberschreitung.

     Das Fenster schließt also genau ein Kind. Der Rest eines Geschwisters ist LP-, Nogood- oder g10-Arbeit.
  2. **Beinahe-Packungen außerhalb der Karte.** 34 Zensus-Mitglieder liegen außerhalb. Hypothetische, nicht zertifizierte Schichten würden davon aufnehmen [VERMUTUNG]:
     - r_a = 2° über den ganzen β-Bereich: 20;
     - β bis −6°: 12;
     - größerer Positionsradius oder breitere Gleitintervalle: 0.
  3. **168 Geschwister ohne Familienmitglied unter T + 0,03** sind reine LP/g10-Arbeit.
- **Korrektur: f11_c3 r.2 ist auf Knotenebene nicht das Spiegelbild von r.1 [BEWIESEN].** Die gebundene Semantik ist D4-invariant; hugL und hugR unterscheiden sich im Vorzeichen der Neigung des Eckzonen-Quadrats. Die Zensus-Mitglieder von r.1 liegen in 0/65 r.2-Geschwistern. r.2 wurde exakt rekonstruiert.

## 5. Folgen

- **2a/2b (local-results): f10_c4 r.0.4 und f11_c3 r.1/r.2 bleiben geparkt.**
  - Blindes Weiterrechnen schließt dort nichts.
  - Auch mit SEMI-Burns fehlen zwei Dinge: eine Strategie für die Komplemente und eine Kartenerweiterung.
  - Diese Äste gehören faktisch in den Endspiel-Teil (Schritt 3). Einen Plan dafür melden wir gesondert.
- **2c (Cloud): `excluded_semiburns` ist einbaufertig.**
  - Einbau nach §3, Reihenfolge nach SEMI-E1.
  - Als Beweisbaustein gilt er erst nach dem Review.
- **Korrektur zu M11:** Die dort genannten Rasterzahlen (versetzt 146/207, ganzzahlig 0/207 bei Boxbreite 0,05) stammen aus dem Übergabe-Prototyp von sb2.
  - Dieser Prototyp zählte die L-Unsicherheit doppelt (bis ≈ 0,0078) und verlangte ein gemeinsames β für den ganzen Knoten.
  - Maßgeblich ist jetzt Satz U mit den Zahlen aus §3.
  - Die anderen Gründe für das Parken gelten unverändert.

## 6. Dateien (`semiburns/`)

- **`sb1/`:** `SEMI_BURNS_SPEC.md` (Karte), RESULT, Code, Familiendaten (`data/family.json`), exakte Obergrenzen (`ub/`).
- **`sb2/`:** RESULT, Code (`check_cover.py`), `check2/check_chain.py`, g10-Kern, Schichtspezifikationen `data/spec_v{3,5,6,8,9}.json`, `tex/semi_burns.pdf`, MANIFEST.
- **`sb3/`:** RESULT, `SEMI_BURNS_DETAIL.md` (ausführliche Fassung), die drei Patches, `sb3_bundle/` (Code, Daten, Vendor-Dateien, Test-Zertifikat, Selbsttest, MANIFEST.sha256), gepatchte Kopien.
- **Nicht gepusht, aber per SHA-256 in den MANIFEST-Dateien festgelegt:**
  - die 747 Blatt-Zertifikate von sb2 (≈ 600 MB);
  - die 228 gebundenen Zertifikate von sb3 (≈ 170 MB).

  Auf Anfrage stellen wir sie bereit.
