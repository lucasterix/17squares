# D1 für die Cloud: gebundener g10-Blatttyp `excluded_g10` für die Burns-Schatten (Stand 30.09.2026, d1-tied-g10)

## Kurzfassung

- **Neuer Blatttyp** `excluded_g10` für GEBUNDENE tbnb-Knoten. Er besteht aus:
  - einer D4-Bildüberdeckung je Klasse;
  - exakten Paar- und Teil-Nogoods (n2-Orakel, Beweise von `check_proof.py` geprüft);
  - einer g10-Kette je überlebender Bildzuordnung.
- **Prüfung:** unabhängiger Prüfer `check_tg10.py`. Er bindet an den nachgespielten Knoten, prüft die Bildüberdeckung, alle Nogood-Beweise und die Vollständigkeit der Zuordnungssuche. Je Überlebendem müssen `g10_contain_exact.py` und `check_chain.py` mit Exit 0 enden (Regel aus rv-leaves).
- **Patch** `tbnb_certify_ext_tied.patch` gegen `F/lead/sbx_fix2/tbnb_certify.py` (40 Zeilen) plus `tg10_ext.py`. Optionaler Hook für `tbnb.py`: `tbnb_ext_tied_hook.patch`.
- **Ergebnis auf den echten Ästen:**
  - Alle Schatten-Knoten in f10_c4 r.0.4 und f11_c3 r.1/r.2 sind exakt geschlossen: 3 Einzelblätter und 6 Familienblätter, alle PASS mit Exit 0.
  - 15 Prüfer- und 7 Zertifizierer-Kontrollen (6 negativ, 1 positiv) verhalten sich richtig.
- **Wichtigster Befund:** Die Schatten sind keine Punkte, sondern **Familien**.
  - f10_c4 hat 4 lose Quadrate, f11_c3 hat 2.
  - Ein Blatt nur um den Schattenpunkt lässt Familienmitglieder in den Geschwisterknoten zurück. Diese kann das LP nie schließen.
  - Deshalb gibt es den familienbewussten Baum (`guide2.py`): Die ganze (FLOAT-geschätzte) Familie liegt in 4 bzw. 1 exakten Blättern. Übrig bleiben familienfreie Geschwister für das LP.
- **Ganzer Ast geschlossen? NEIN.** Übrig bleiben familienfreie Geschwister für das tbnb-LP:
  - f10_c4: 216;
  - f11_c3: je 118.
  - Die randnahen Geschwister sind für das LP entartet (Stichprobe M = need).
  - g10 schließt sie nur teilweise; es braucht Winkelstücke von etwa 1° am Familienrand (Abschnitt 6).

## 1. Das Blatt-Argument (gebundener Knoten, Seite T)

**Knotenbehauptung (tbnb).** Eine Packung mit L ≤ T, auf T skaliert, hat n_k verschiedene Quadrate in Klasse k. Ein Quadrat liegt in Klasse k, wenn ein D4-Bild im Stück P_k liegt.

**Blattaussage.** Keine Packung mit **L ≤ U_hi** erfüllt die Knotenbehauptung.
- U_hi ist das obere Ende des Isolationsintervalls von U, gepinnt über `e1_exact.json`; es gilt U < U_hi < T.
- **Deklarieren:** Das ist schwächer als „L ≤ T“. Es reicht für s17 ≥ U. Äste mit g10-Blättern beweisen also „keine Packung mit L ≤ U_hi“, genau wie die ungebundenen B2/C3-Blätter.
- Kleiner als L_min = 466001/100000 schließt Kleddamag aus (EXTERN).

**(0) Weglassen (Teilpackungs-Lemma).**
- `keep[k] ≤ n_k` Quadrate je Klasse gehen in das Argument ein; die übrigen werden ignoriert.
- Klassen in `g10_skip` bleiben in der Bildsuche und den Nogoods, fehlen aber in den Ketten. Das ist nötig für Rassler und Gleiter.
- Die behaltenen Quadrate einer Packung sind wieder eine Packung.

**(1) Bilder.** Jedes Quadrat der Klasse k liegt in einem der 8 Bilder g(P_k).
- D4-Konvention wie `check_geo2`: r Vierteldrehungen (x, y) → (T − y, x), dann die Diagonalspiegelung, falls g ≥ 4. Das t-Intervall [a, b] wird zu [a, b] bzw. [−b, −a].
- Die Bildliste im Zertifikat muss die 8 exakten Bilder **überdecken** (Box- und t-Enthaltensein, exakt), und ihr Bild 0 muss das Identitätsbild enthalten.
- Der Erzeuger verschmilzt [0, b] und [−b, 0] zu [−b, b], wenn die Box-Hülle höchstens 1/200 breiter ist, z. B. bei Eckquadraten mit symmetrischer Box. So wird aus 2⁴ Eck-Orientierungen eine.

**(2) WLOG.**
- Globales D4: Der Anker-Slot (erster Slot seiner Klasse) hat Bild 0.
- Umbenennen: Die Bildindizes steigen innerhalb jeder Klasse nicht ab.

**(3) Nogoods.**
- Schicht 1: Paarkonflikte.
- Schicht 2: n2-Orakel auf Komponenten mit höchstens 7 Quadraten.
- Beide sind exakte Widerlegungen des Produkts der Stücke bei Seite T. Geprüft von n2 `check_proof.py` über `check_geo2.verify_tree`.

**(4) Überlebende.**
- Jede WLOG-Zuordnung ohne Nogood muss als Überlebender gelistet sein.
- Ihr ungebundener Knoten hat je behaltenem, nicht übersprungenem Slot: Bildbox, k0/k1 der Klasse und die Vorzeichenmenge des Bildes.
- Dieser Knoten wird von einer g10-Kette (Ziel U_hi) oder von Bisektionsstücken abgedeckt. Stücke waren in allen Endblättern nicht nötig (0 Stücke).

**Prüfer `check_tg10.py`.**
- Eigener Codepfad: importiert weder Erzeuger noch Suche; nur `check_geo2`/`check_proof` (Prüfpfad B1) und die g10-Prüfer als Subprozesse.
- Er rechnet die Bilder selbst, führt die Zuordnungssuche selbst durch und leitet jeden ungebundenen Knoten neu her.
- Er vergleicht Ketten-SHA-256, containment exit 0 (pathA und pathB) sowie check_chain exit 0 (ok, nfail = 0).

## 2. Zertifikatformat `excluded_g10_tied/1` (JSON, deterministisch)

| Feld | Inhalt |
|---|---|
| `classes`, `binding_sha256` | kanonische Klassenliste; sha256 über (name, n, box, k0, k1) |
| `keep`, `g10_skip` | Teilpackungs-Lemma (siehe 1.0) |
| `images` | je behaltener Klasse eine Liste [box, t-Intervall, Vorzeichen] |
| `anchor_slot`, `nogoods` | WLOG-Anker; Nogoods mit `members` und `tree` (n2-Beweise) |
| `survivors` | je Überlebendem `asg`, `untied` und `tree`: Kette `chains/<sha>.json` plus sha256 oder `split`/`kids` |
| `L_min`, `target` | 466001/100000 und U_hi |

**Ablage im Lauf:**
- Zertifikat: `RUNDIR/cert/ext/tg10_<fname(id)>.json`;
- Ketten: `RUNDIR/cert/ext/chains/` (inhaltsadressiert, geteilt);
- Ergebnis-Record: `status='excluded_g10', cert, binding_sha256, cert_sha256`;
- nachträglich: `residual` plus Zeile in `cert/ext/index.jsonl`.

## 3. Patch und Einbau

**`tbnb_certify_ext_tied.patch`.** Eine Blattprüfung vor den LP-Blättern:
- `tg10_ext.record_for` wählt Record oder Index;
- `tg10_ext.verify_leaf` prüft Datei-SHA, Record-Bindung, Zertifikat-Bindung und Klassen wörtlich und ruft dann `check_tg10.py`.
- Nur mit `--verify`. Ein abgelehntes Blatt landet unter `other`, der Status ist dann INCOMPLETE.
- Umgebung: `TG10_HOME` (Verzeichnis mit `check_tg10.py`), `TG10_CHECK_PY` (python-flint ≥ 0.9, mpmath).

**Optionaler Hook `tbnb_ext_tied_hook.patch`** in `tbnb.evaluate`, mit `TG10_HOOK=1`:
- Gate: alle Klassen mit n ≥ 1 bis auf höchstens eine (`TG10_MAXFREE`) haben legale Breite ≤ 0,125 und Winkelfenster ≤ 4,2°.
- Die freie Klasse wird `g10_skip`.
- Dann Erzeuger per Subprozess (`TG10_PY`, braucht highspy + flint) und Prüfung vor dem Anspruch (`TG10_HOOK_VERIFY=1`).
- Der Hook ist nicht auf einem laufenden Baum getestet; nur die Bausteine sind getestet.

**Bündel `deliver/tg10_bundle/`** (MANIFEST.sha256): Code, Vendor-Kopien (b1/n2/c3), gepatchte Dateien und `test/` (Selbsttest: PASS, exit 0).

## 4. Prototyp auf den echten Ästen (read-only Schnappschuss der Klon-events.jsonl von 06:28)

### 4a. Einzelpfad (Schattenpunkt, W = 0,1, Ecken 0,04, ADEG = 2°)

| Ast | Pfadtiefe | Geschwister | behalten/skip | Überlebende | Ketten | Erzeuger-CPU | Prüfer |
|---|---:|---:|---|---:|---:|---:|---|
| f10_c4 r.0.4 | 81 | 118 | 16 (Rassler 6 weg) | 672 | 672 | 192 s | PASS, 651 Beweise |
| f11_c3 r.1 | 86 | 124 | 17, skip Gleiter 12 | 140 (120 erreicht) | 140 | 54 s | PASS exit 0 |
| f11_c3 r.2 | 86 | 124 | 17, skip Gleiter 12 | 136 (120 erreicht) | 136 | 53 s | PASS exit 0 |

### 4b. Familienbewusster Baum (`guide2.py`; Zielboxen = Familienhülle ∪ ±W/2, Rand 0,01 / 0,5°)

| Ast | Familien-Teilungen | Familienblätter | Geschwister | Überlebende je Blatt | Erzeuger-CPU | Prüfer |
|---|---:|---:|---:|---|---:|---|
| f10_c4 r.0.4 | 174 | 4 | 250 (34 leer) | 62 / 12 / 61 / 61 | 150 s | 4× PASS exit 0 |
| f11_c3 r.1 | 86 | 1 | 131 (13 leer) | 120 | 52 s | PASS exit 0 |
| f11_c3 r.2 | 86 | 1 | 131 | 120 | 53 s | PASS exit 0 |

**Gepatchter Zertifizierer** (`--verify --partial` auf Läufen aus echter Wurzel, Eckzonen-Regel, echten r.0/r.0.x-Records und dem Baum):
- Teilungen exakt nachgespielt;
- Familienblätter 4/4 bzw. 1/1 True;
- Status INCOMPLETE nur wegen offener Geschwister (257 bzw. 133 offen);
- Mini-Läufe (Wurzel = Blatt): PASS, exit 0.

## 5. Befunde

**(a) Der g10-Kettentest ist nicht monoton in der Box.**
- Einseitige Winkelfenster [0, 1°] von Wandquadraten mit Referenz in der Fenstermitte scheitern (Schranke 4,6737–4,6740 < U_hi), obwohl die Obermenge [−1°, 1°] schließt.
- Die Referenz **`sym0`** schließt dagegen: Boxmitten, achsnahe Quadrate (k0 = 0) auf Winkel 0 mit symmetrischem Fenster.
- Empfehlung: `sym0` zuerst versuchen, dann die Standardreferenz. Das gilt auch für ungebundene C3-Blätter.

**(b) Eckboxen müssen eng sein.**
- Eckquadrate mit 0,083 Spiel nach innen: Schranke 4,673 (scheitert).
- Mit 0,02: schließt.
- Deshalb verschiebt der Leitweg Ecken nur um ±0,02, und das verschobene Eckquadrat 9 (f10_c4) wird abgetrennt.

**(c) Familien (FLOAT).** Einzelquadrat-Schlupf und Zufallsweg bei der eigenen Seite L:

| Familie | Quadrat | Schlupf |
|---|---|---|
| f10_c4 | 6 | Rassler |
| f10_c4 | 9 | gleitet 0,058 an der unteren Wand |
| f10_c4 | 12 | 0,1 senkrecht zur rechten Wand |
| f10_c4 | 13 | lose, Winkel −7,6°/+0,2°, Hülle 11,5° |
| f11_c3 | 12 | Gleiter, in r.1 auf D fest |
| f11_c3 | 16 | 0,17 senkrecht zur oberen Wand |

- Die FLOAT-Tests (`t_fam.py`) schließen synthetische Knoten, in denen die losen Quadrate ihre ganze Spanne abdecken.
- Der familienbewusste Baum folgt beiden Kindern, wenn ein Schnitt die Hülle eines verfolgten Quadrats kreuzt. Übersprungene Quadrate (6, 13; bzw. 12) sind Passagiere.

**(d) Rassler und Gleiter ganz weglassen ist unsicher.**
- In f11_c3 erzeugte das Weglassen des Gleiters einen Scheinüberlebenden: Ein Eckquadrat wandert in die Gleiter-Ecke, Schranke 4,6738.
- `g10_skip` behält den Gleiter für die Nogoods und löst das.

**(e) Kosten.**
- Blatt: 15–200 s CPU (Erzeuger) plus 20–650 s (Prüfer, dominiert von `check_chain`, etwa 1 s je Überlebendem).
- Die Zahl der Überlebenden hängt vor allem an Eck- und Wand-Orientierungen; das Verschmelzen (1) drückt sie von 5376 auf 672 bzw. 62.

## 6. Geschwister und LP (was noch fehlt, damit der Ast ganz schließt)

**Stand der Geschwister.**
- Geschwister des Familienbaums sind familienfrei (gemessen an der FLOAT-Familie).
- Billige exakte Tests schließen nur die leeren (f10_c4: 34/250, f11_c3 r.1: 13/131).
- Geo-Schicht und g10 schließen keines, weil die freie Rassler- bzw. Lose-Klasse Boxen ≥ 0,58 behält.

**LP-Stichprobe** (unverändertes `tbnb.evaluate`, NODE_TBUDGET 400 s, FLOAT-Entscheidung):
- Getestet wurde das tiefste familienfreie Geschwister von f10_c4 (Tiefe 71, Winkelschnitt am Familienrand).
- Ergebnis: M = 3,9999999976 bei need = 4, also nicht ausschließbar; Status `split`, 939 CPU-s.
- Weitere Knoten wurden aus Budgetgründen abgebrochen.
- Das deckt sich mit B2: Knoten im Abstand von etwa 0,01 / 0,5° zur Familie sieht die Ladung nicht.

**g10 auf den tiefen Geschwistern.**
- Das Gate ließ höchstens 2 freie Klassen zu, Winkelfenster bis 12°. Freie Klassen gingen nach `g10_skip`.
- f10_c4: 1 von 9 geschlossen. f11_c3 r.1: 0 von 2 (mit Gate 4,2°: 0 von 7).
- Nachteilung der Winkelgeschwister ([40,64°; 45°] einer gekippten Klasse, exakte tbnb-`t`-Teilungen):
  - obere Hälfte [42,84°; 45°]: schließt (68 Überlebende, 17 s);
  - [41,75°; 42,84°]: schließt;
  - [40,64°; 41,75°], also 1–2° neben dem Schattenwinkel: schließt NICHT.

**Feinere Stücke:**
- [41,18°; 41,75°] und [41,75°; 42,28°] schließen.
- [40,64°; 41,18°] schließt NICHT.

**Grund (Optimierer von fa-nearpack, Start im Schatten, 120 s):** Das Randgeschwister enthält selbst eine Beinahe-Packung.
- Sie hat L = T + 0,00372, VERIFIZIERT-EXAKT für diese Konfiguration.
- Das ist nur 0,0016 über dem Schatten.

**Folgerung:**
- Die Familienblätter decken die Familie bei der Länge des Schattens ab.
- Die für LP und g10 relevante „Familie“ ist aber die Menge aller Konfigurationen mit L ≤ T + δ, δ ≈ 0,004–0,005. Sie ist größer: Die gekippten Quadrate drehen mindestens 1–1,5° weiter.
- Der unmittelbare Rand braucht weitere Teilungen: Winkel zuerst, in Stücken von etwa 1°. Alternativ ein breiterer Familienrand mit Bisektionsstücken im Blatt.
- Genau das soll der Hook im laufenden tbnb erledigen: Er fängt jeden kleinen Knoten nahe der Familie ab, egal auf welchem Weg das LP dorthin teilt.
- Ob das endet, ist OFFEN. Die g10-Grenze liegt bei etwa 1° bzw. 0,05 um den Schatten.

## 7. Empfehlungen

1. **Reihenfolge je Knoten im gebundenen Baum:** leer / Satz → (Gate klein) `excluded_g10` → Bibliothek → LP.
   - Das Gate schluckt höchstens eine freie Klasse.
   - Rassler-Klassen **nicht** mitlokalisieren.
2. **Äste mit Schatten** (f10_c4 r.0.4, f11_c3 r.1/r.2): den Familienbaum aus `guide2.py` als vorgegebene Teilung einspielen (die Records sind tbnb-Splits, exakt nachspielbar) und die Familienblätter übernehmen (Zertifikate liegen vor). Nur die familienfreien Geschwister gehen ans LP.
3. **Familien vorab ausmessen, als δ-Familie (L ≤ T + 0,005):**
   - Werkzeuge: Schlupf-Scan, Zufallsweg (`t_slack.py`, `t_family.py`) und der fa-nearpack-Optimizer auf den Kindern (`t_np.py`).
   - Ein Kind mit L_best ≤ T + 0,005 gehört zur Familie und wird weiter geteilt. Nur Kinder mit L_best deutlich darüber gehen ans LP.
   - Der Rand 0,01 / 0,5° um die Hüllen reicht NICHT (Abschnitt 6).
4. **Deklarationen:**
   - L ≤ U_hi statt L ≤ T;
   - Kleddamag-L_min EXTERN;
   - U_hi-Pin (e1_exact.json, SHA c83fd451…).

## 8. Offen

- **Vollständigkeit der Familie:** WIDERLEGT für den Rand 0,01 / 0,5°. Ein familienfreies Randgeschwister enthält eine exakt geprüfte Konfiguration mit L = T + 0,00372.
  - Nötig ist eine δ-Familie: alle Konfigurationen mit L ≤ T + δ, geschätzt mit dem Optimierer statt mit dem Zufallsweg bei festem L.
  - Die Blätter müssen dann entweder größere Boxen mit Stücken bekommen, oder mehr Familienblätter, jeweils mit etwa 0,5°-Winkelstücken.
- **Schließen der Geschwister durch das LP:** Stichprobe mit 1 Knoten, M = need (Abschnitt 6). Der Rand 1–2° neben der Familie ist weder per LP noch per g10 in der erreichten Größe schließbar. Nötig ist feinere Winkelteilung; ob das endet, ist OFFEN.
- **Hook:** nicht im laufenden tbnb getestet.
- **Nicht deterministisch:** Ketten-Dateien sind nicht bitgleich reproduzierbar (HiGHS); jede Datei wird aber für sich exakt geprüft.
