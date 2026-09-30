# README_ADAPTER: zwei neue Blatttypen für `bnb_certify.py` (Schritt 2c)

Solo-Programm, Aufgabe c3-adapter, 30.09.2026. Für die Cloud-Session des Rahmenprogramms
(Branch `claude/epic-wozniak-59y8ab`, `research/claude-global-20260928/steps/code`).

Evidenzstufen wie im Programm: BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN.
Nichts hier ist gepusht oder veröffentlicht. Alle Dateien liegen in
`/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/C/c3-adapter/`.

## 0. Kurzfassung

- **Zwei neue Blattstatus** für den ungebundenen Klassen-B&B `bnb2.py`:
  - `excluded_semi`: SEMI-E1-Übergabe. Geprüft mit dem a3a-Prüfer, **beide** Pfade A (python-flint/arb) und B (nur
    Fractions).
  - `excluded_g10`: g10-Kettentest. Geprüft mit `check_chain.py` (unabhängiger g10-Prüfer) und `g10_contain_exact.py`
    (exaktes Enthaltensein, Pfade arb und mpmath.iv).
- **Einbau:** `leaf_ext.py` plus `bnb_certify_ext.patch`.
  - Der Patch hat 69 Zeilen und ändert nur `build()` und `verify()`.
  - Er wendet sich mit `patch -p1` sauber auf den Cloud-Stand 0c45776 an (SHA-256 3098d0a2… → 389b0a93…).
  - Optional: `bnb2_ext.patch`, ein Hook in `bnb2.evaluate` in der Reihenfolge von B2, aktiv nur mit `C3_LEAVES=1`.
- **Bindung wie Nachtrag 11 (S1):**
  - Jedes Blattzertifikat wird aus dem **nachgespielten** Knoten und den gespeicherten Parametern neu exportiert und
    byteweise mit der Datei verglichen.
  - Der Bindungs-Hash sha256(kanonische Klassenliste) muss mit dem Datensatz und der Datei übereinstimmen.
  - Jede Abweichung führt zur Ablehnung. Das Blatt gilt dann als nicht abgedeckt oder bleibt Restblatt.
- **Rattler-Bereich (Aufgabe 3):** `g10_leaf_producer.py` geht automatisch vor:
  1. Klassen mit Winkelfenster > 3/2 rad werden zuerst **weggelassen** (Teilpackungs-Lemma TP, BEWIESEN).
  2. Schließt die Kette ohne sie nicht, werden sie **nach Vorzeichen geteilt**: je Stück ≤ 45,0006°, eine Kette pro
     Stück, Überdeckung ganzzahlig exakt geprüft.
  - Burns mit freiem Rattler (±0,15, beliebiger Winkel): Weglassen schließt mit 1 Kette; die erzwungene Teilung
    schließt mit 2 Stücken. Beides ist exakt zertifiziert.
- **Neu, nicht verlangt:** Wiederverwendung von Vorfahren-Ketten.
  - Schließt die eigene Kette eines Restblatts nicht, wird die Kette eines Vorfahren probiert, Wurzel zuerst.
  - Die Zuordnung liefert ein bipartites Matching; es schlägt nur vor, über die Gültigkeit entscheidet der exakte
    Enthaltenseinstest.
  - Damit schließt B2s kompletter Burns-Baum (46 Blätter), Einzelheiten in §7a.
- **Tests** (Gesamtlauf mit dem Endstand, §7/§7a):
  - positive Knoten 14/14: SEMI 6, g10 8;
  - Negativkontrollen 24/24 abgelehnt;
  - darunter der ganze Burns-Baum (PG6); dazu Hook 4/4.
  - CPU zusammen etwa 0,63 CPU-h, einschließlich Vorläufen und etwa 4–5 CPU-min verlorener LP-Zeit (§7a).

## 1. Dateien

| Datei | Inhalt |
|---|---|
| `leaf_ext.py` | Adaptermodul. Prüferseite: Bindung, Re-Export, Prüferaufrufe, Bericht. Erzeugerseite: SEMI-Suche, g10-Kette, Vorfahren-Wiederverwendung. Dazu Index und bnb2-Hook. |
| `bnb_certify_ext.patch` | Patch für `steps/code/bnb_certify.py` |
| `bnb2_ext.patch` | optional: Hook in `bnb2.evaluate` (`C3_LEAVES=1`) |
| `vendor/a3a/` | a3a-Prüfer `check_semi_handover.py` (Pfade A+B), `e1a.py`, `e1b.py`; `check_handover.mjs` (dritter Pfad, JS, optional) |
| `vendor/g10check/` | unabhängiger g10-Prüfer `check_chain.py` + `check_node.py` (Kopien aus `G/g10-local-tables/check2`) |
| `vendor/g10contain/g10_contain_exact.py` | exaktes Enthaltensein (Kopie aus `B/b2-crossover/scripts`) |
| `vendor/g10engine/` | g10-Maschine `assemble.py`, `tighten.py`, `ratgeom.py` (unverändert) und `g10_leaf_producer.py` (neu) |
| `vendor/data/e1_exact.json` | E1-Daten, SHA-256 `c83fd451bd23447f7990a1cb3b46c9cd14bf6b2d12665e214d81aed84c773f7b` (festgeschrieben) |
| `vendor/PATH_PATCHES.diff`, `vendor/SHA256SUMS.orig` | Einzige Änderung an den Kopien: fest verdrahteter Pfad zu `e1_exact.json` → `E1_EXACT_JSON` oder `vendor/data/`. Die Prüflogik ist unverändert. |
| `tests/run_tests.py`, `tests/test_bnb2_hook.py` | Testsuite; Ergebnisse in `tests/results_*.json`, Protokolle in `tests/log_*.txt`, Läufe in `tests/runs/` |
| `work/code/` | Kopie von `C/cloudcode_latest/.../steps/code` mit beiden Patches; `leaf_ext.py` und `vendor` als Symlinks. Nur für die Tests. |
| `install_c3.sh` | Installation in `steps/code` mit Hash-Prüfung vor und nach dem Patch |
| `MANIFEST.sha256` | SHA-256 aller gelieferten Dateien |

Der vendored a3a-Prüfer liefert auf `pass_e1_box.json` dasselbe Urteil und dieselben Details wie das Original (Exit 0).
Der vendored `check_chain.py` nimmt B2s `chain_dyn_burns_root.json` an. Die g10-Kopien sind bytegleich mit den Originalen
in `G/g10-local-tables` (SHA-256 in `vendor/SHA256SUMS.orig`).

## 2. Übernahme in der Cloud

1. **Dateien kopieren:** `leaf_ext.py` nach `steps/code/`, `vendor/` nach `steps/code/vendor/`. Ein anderer Ort geht
   über `C3_VENDOR=/pfad/zu/vendor`.
2. **Patch anwenden:** `cd steps/code && patch -p1 < bnb_certify_ext.patch`. Erwartet wird die Basis
   SHA-256 `3098d0a274a53a94…`; das Ergebnis ist `389b0a932a2aa3d9…`.
3. **Optional den Hook einbauen:** `patch -p1 < bnb2_ext.patch`, Basis `1a15bc0c3c4f…`, Ergebnis `285809230afe…`.
   - Aktiv ist er nur mit `C3_LEAVES=1`.
   - Er läuft nach den Prüfungen „leer“ und „Überlappung“, vor Bibliothek und LP.
   - Schwellen (nur Kostensteuerung, volle Breiten): `C3_SEMI_MAXPOS=0.07`, `C3_SEMI_MAXDEG=4.0` (≥ 13 Einzelklassen so
     klein); `C3_G10_MAXPOS=0.25`, `C3_G10_MAXDEG=5.0`, `C3_G10_FREE=1` (höchstens eine größere Klasse, z. B. ein
     Rattler).
   - Die Schwellen sind absichtlich locker. Kettenabschnitte liegen auf dem 1/6000-Raster von tan(θ/2), daher hat eine
     achsenparallele ±1°-Klasse ein Fenster von 2,02°. Mit der ersten Schwelle von 2,0° feuerte der Hook deshalb nicht,
     siehe §7.
   - Ein fehlschlagender SEMI-Versuch kostet etwa 1–2 s, ein fehlschlagender Kettenversuch 1–30 s. Ein Knoten-LP kostet
     100–186 s.
   - `C3_HOOK_VERIFY=1` (Standard): Der Hook prüft das frische Zertifikat mit denselben Prüfern wie der Zertifizierer,
     bevor er das Blatt meldet. Ein Blatt, das später abgelehnt würde, bleibt so offen und wird normal weiter geteilt.
4. **Python für die Prüfer:** `C3_CHECK_PY=/pfad/python`.
   - Benötigt: python-flint ≥ 0.9, mpmath, sympy.
   - Für das Erzeugen von g10-Ketten zusätzlich numpy und highspy.
   - Der Zertifizierer selbst läuft weiter im bisherigen Python ohne flint. Die Prüfer laufen als Unterprozesse. Getestet
     ist genau diese Aufteilung: `bnb_certify.py` im Rahmen-venv (Python 3.12, ohne flint), Prüfer im phase1-venv
     (Python 3.14, flint 0.9.0).
   - Weitere Variablen: `C3_NICE` (nice-Stufe der Unterprozesse), `C3_TIMEOUT` (Standard 900 s),
     `C3_SEMI_JS=1` + `C3_NODE` (dritter Pfad).
5. **Aufrufe:**
   ```bash
   # nachträglich: Restblätter eines bnb2-Laufs mit den neuen Typen schließen (Index cert/ext/index.jsonl)
   python leaf_ext.py produce RUNDIR [--kinds semi,g10] [--ancestors] [--ids ID ...]
   # zertifizieren wie bisher; die neuen Blätter laufen automatisch mit
   KLEDDAMAG_SRC=... python bnb_certify.py RUNDIR --build
   KLEDDAMAG_SRC=... python bnb_certify.py RUNDIR
   # im Suchlauf (optionaler Hook)
   C3_LEAVES=1 KEEP=... python bnb2.py RUNDIR NPAR
   # Prüfung der E1-Festschreibung (U < U_hi exakt)
   python leaf_ext.py pin
   ```
6. **Ausgaben:**
   - `cert/verify_report.json` hat neue Felder:
     - `ext`: `semi_pass`, `g10_pass`, `refused`, `upgraded`;
     - `ext_refused`: Liste [id, Status, Grund];
     - `ext_report_sha256`;
     - `residual`: jetzt ohne die hochgestuften Blätter.
   - `cert/ext_report.json` enthält:
     - je Blatt Zertifikats-SHA-256, Bindung, Prüfer-Exitcodes, Ergebnis-SHA-256 und Stücke;
     - die SHA-256 aller Prüferdateien und von `e1_exact.json`;
     - die Festschreibung U < U_hi;
     - die SHA-256 von `events.jsonl`, `root.json` und `index.jsonl`.
   - `cert/summary.json` (`--build`): `ext`, `ext_stale` (Re-Export-Vergleich ohne Prüfer).

## 3. Datensätze und Zertifikatsformate

**Im Baum (Hook).** Der Ergebnisdatensatz in `events.jsonl` lautet

`{"id", "status": "excluded_semi" | "excluded_g10", "cert": "cert/ext/<typ>_<fname(id)>.json", "binding_sha256", "cert_sha256", …}`.

- `binding_sha256` ist Pflicht; ohne sie wird das Blatt abgelehnt (Test NT2).
- `cert_sha256` wird geprüft, wenn es vorhanden ist.

**Nachträglich (Index).** `cert/ext/index.jsonl` hat dieselben Felder plus `id`.

- Es gilt die letzte Zeile je id.
- Hochgestuft werden nur Blätter mit Status `residual`.
- Scheitert die Prüfung, bleibt das Blatt Restblatt.

**Zertifikat `excluded_semi`** (`cert/ext/semi_<fname(id)>.json`). Es ist zugleich eine gültige a3a-Anfrage und wird dem
a3a-Prüfer unverändert übergeben:

```json
{"format": "a3a-semi-handover/1", "c3_leaf": "excluded_semi/1", "node_id": "...", "binding_sha256": "...",
 "node": {"id": "...", "side_T": "4675530093604551/1000000000000000",
          "chain": {"t_lo": "0", "t_hi": "20711/50000", "width": "1/6000", "n": 2486},
          "classes": [{"name", "n", "box": [x0,x1,y0,y1], "k0", "k1", "signs"}, ...]},
 "labels": {"0": "#5", "1": "#12", ...}, "g": "id", "r": "3/100", "L_min": "466001/100000"}
```

- Die Klassen stehen wörtlich in der Reihenfolge des protokollierten Knotens, mit kanonischen Bruch-Strings.
- `labels` bildet Kernlabel auf Klassenindizes `#j` ab. Namen werden nicht verwendet, weil `split_children` sie nicht
  eindeutig hält.

**Zertifikat `excluded_g10`** (`cert/ext/g10_<fname(id)>.json`):

```json
{"c3_leaf": "excluded_g10/1", "node_id": "...", "binding_sha256": "...", "classes": [...wörtlich...],
 "L_min": "466001/100000", "target": "<U_hi>",
 "splits": {"7": [[0, 2486, [1]], [0, 2486, [-1]]]},
 "pieces": [{"choice": [0], "assign": [0,1,...,16], "chain": "chains/<sha256[:32]>.json", "chain_sha256": "..."}, ...]}
```

- `splits`: je geteilter Klasse die Alternativen (k0', k1', Vorzeichen).
- `pieces`: das kartesische Produkt der Alternativen in fester Reihenfolge.
- `assign[j]`: der Klassenindex des Box-Quadrats j der Kette. Nicht zugeordnete Klassen sind weggelassen.
- Ketten liegen inhaltsadressiert in `cert/ext/chains/` und können von mehreren Blättern genutzt werden.

## 4. Prüfablauf im gepatchten Zertifizierer

1. **Baum-Replay** wie bisher (`replay()`, unverändert). Für jedes Blatt ist damit die Multimenge der Klassen des
   protokollierten Knotens gleich der des exakt nachgespielten Knotens (`norm()`).
2. **Bindung** (je Blatt mit neuem Status und je hochgestuftem Restblatt):
   - Der Datensatz enthält `binding_sha256 = sha256(kanonische Klassenliste des Knotens)`, nachgerechnet aus dem Knoten.
     Kanonisch heißt: Boxeinträge als exakte Brüche wie in `norm()` (`F(v)`), n, k0, k1 als ganze Zahlen,
     Vorzeichenmenge sortiert, Name als Text. Die Reihenfolge ist die des protokollierten Knotens.
   - Falls angegeben, gilt `cert_sha256` = SHA-256 der Datei.
   - Das Feld `binding_sha256` in der Datei stimmt ebenfalls.
   - Der **Re-Export** aus Knoten und gespeicherten Parametern ist **byteweise gleich** der Datei.
   - Jede Abweichung heißt „refused“.
3. **Prüfer bei `excluded_semi`:**
   - `check_semi_handover.py CERT --out OUT` endet mit Exit 0.
   - OUT enthält `verdict = PASS`, `paths_agree`, die Detailpfade genau A und B, und alle 13 Kernquadrate in beiden
     Pfaden mit pos_ok und ang_ok.
   - `structural_fails` ist leer; node_id, r und g stimmen.
   - Die Provenienz `e1_exact.json` ist der festgeschriebene Hash.
   - Optional läuft der JS-Pfad mit (PASS verlangt).
4. **Prüfer bei `excluded_g10`:**
   - Die E1-Festschreibung gilt: SHA-256 stimmt, U_hi ist das obere Ende von Us Isolationsintervall, und
     P_L(lo)·P_L(hi) < 0 exakt.
   - L_min ≤ 466001/100000 und target = U_hi.
   - Überdeckung (Lemma ZS): jede Alternative liegt in ihrer Klasse; die Zellen {(s, k)} der Klasse werden von denen
     der Alternativen überdeckt (ganzzahlig); die Stücke sind genau das Produkt.
   - Je Stück:
     - `assign` ist injektiv, und jede zugeordnete Klasse hat n = 1.
     - Der Ketten-Hash stimmt.
     - Die Kette ist vom Typ `chain`, n = |assign|, ohne `choices`, target ≥ U_hi und enthält **keinen**
       `localised`-Schlüssel, also keine Lokalisierungsaussage.
     - `g10_contain_exact.py SUBNODE CHAIN L_min` endet mit Exit 0, pathA und pathB sind true.
     - `check_chain.py CHAIN U_hi` endet mit Exit 0, ok, nfail = 0 und ohne `localised` im Info-Feld. Das Ergebnis wird
       je Ketten-Hash einmal gecacht.
5. **Bewertung:**
   - Erfolgreiche Blätter kommen zu `covered`.
   - Abgelehnte Blätter mit Baumstatus bleiben ungedeckt, also `STATUS INCOMPLETE`.
   - Abgelehnte Index-Hochstufungen bleiben `residual`.
   - `--build` macht nur den Re-Export-Vergleich (`ext_stale`) und ruft keine Prüfer auf.

## 5. Exakte Aussagen

### 5.0 Knotensemantik (FRAMEWORK §0, §5; unverändert übernommen)

- **Packung:** Eine Packung P der Seite L besteht aus 17 abgeschlossenen Einheitsquadraten in [0, L]² mit paarweise
  disjunktem Inneren.
- **Skalierung:** P_T entsteht mit Zentren c ↦ (T/L)·c um den Ursprung; die Winkel bleiben. T = 4675530093604551/10¹⁵.
- **Klasse k:** abgeschlossene Zentrumsbox B_k bei Seite T, Kettenabschnitt [k0, k1) der festen Halbwinkelkette,
  Vorzeichenmenge σ_k, Anzahl n_k.
  - Sie enthält die Quadrate mit Zentrum in B_k und θ ∈ (−45°, 45°] mit tan(|θ|/2) ∈ [k0/6000, min(k1/6000, 20711/50000)]
    und Vorzeichen in σ_k.
  - θ = 0 gehört zu beiden Vorzeichen.
- **P realisiert den Knoten N,** wenn P_T für jede Klasse k genau n_k Quadrate der Klasse k enthält, alle paarweise
  verschieden.

### 5.1 Satz S (Blatt `excluded_semi`). Status: BEWIESEN modulo (S1)–(S4); Instanzen VERIFIZIERT-EXAKT (zwei Pfade)

**Voraussetzung.** Für einen Knoten N und das gebundene Zertifikat (κ, g, r, L_min) gilt Folgendes:

- κ ist injektiv von den 13 Kernlabels C = {0,1,3,5,6,7,8,10,11,12,14,15,16} auf Klassen mit n = 1.
- g ∈ D4, r ∈ {3/100, 17/500}, L_min ≤ 466001/100000.
- Beide a3a-Pfade bestätigen für jedes i ∈ C die Bedingungen (P) und (A) (a3a README §1):
  - **(P):** |X·L/T + (U − L)/2 − a_i| ≤ r für beide Ecken X der g-Box und L ∈ {L_min, U}, ebenso für y.
  - **(A):** Die g-Winkelmenge liegt innerhalb r von θ_i^E1 mod π/2; exakt über Halbwinkeltangenten und die
    Vorzeichenbedingung.

**Aussage.** Keine Packung von 17 Einheitsquadraten der Seite L < U realisiert N.

**Beweis.** a3a `tex/handover_semi.tex`, Satz 6. Die Schritte sind Wandberührungs-Lemma, Translations-Lemma, zentrierte
Lage t_L = ((U−L)/2, (U−L)/2), Eckentest (affin in X und L) und für L < L_min Kleddamag. Der Adapter fügt nur die Bindung
hinzu (Lemma B).

**Voraussetzungen.**

- **(S1)** SEMI-E1 Satz C(i) für r = 3/100 bzw. Satz x(i) für r = 17/500 (`S1/s13-semi/tex/semi_e1.tex`).
  - Status: BEWIESEN modulo VERIFIZIERT-EXAKT. SLIDE-4 ist entlastet; STRUT-4 ist Eingabe. Satz x ist reviewt (rv-semi-e1).
  - Der Erzeuger probiert zuerst r = 3/100 (schwächere Annahme) und dann 17/500. Welcher Satz verwendet wurde, steht im
    Bericht (`theorem`).
- **(S2)** E1-Daten `e1_exact.json`, LOCAL-E1 Prop. 3.3, VERIFIZIERT-EXAKT, per SHA-256 festgeschrieben.
- **(S3)** Kleddamag: keine Packung für L ≤ 4,66001 (EXTERN; exakt nachgerechnet von der Cloud und von Astra).
- **(S4)** Knotensemantik §5.0. Die Korrektheit des a3a-Prüfers ist durch zwei unabhängige Pfade abgesichert
  (a3a: 513/513 Tests, JS-Pfad 495/495).

### 5.2 Satz G (Blatt `excluded_g10`). Status: BEWIESEN modulo (G1)–(G5); Instanzen VERIFIZIERT-EXAKT

**Voraussetzung.** Für einen Knoten N und das gebundene Zertifikat gilt:

- Die Aufteilung überdeckt (Lemma ZS).
- Für jedes Stück p ist C_p eine Kette, die `check_chain.py` mit Ziel U_hi annimmt.
- Die Teilknoten (zugeordnete Klassen in der Reihenfolge von `assign`) liegen nach `g10_contain_exact.py` für alle
  L ∈ [L_min, T] in der Box B0 von C_p. Genauer: (L/T)·Box ⊂ [X ± rx] × [Y ± ry], und die Winkelmenge liegt mod π/2 im
  Fenster.

**Aussage.** Keine Packung der Seite L ≤ U_hi realisiert N, insbesondere keine mit L < U.
U_hi = 6516737830346070288263373431971037812025159 / 1393796574908163946345982392040522594123776 ist das obere Ende des
exakten Isolationsintervalls von U; U < U_hi < T (U_hi = T − 4,8·10⁻¹⁷).

**Beweis.**

1. Sei P eine Packung der Seite L ≤ U_hi, die N realisiert. Nach (G3) ist L > 4,66001 ≥ L_min, also L ∈ [L_min, T].
2. Für jede geteilte Klasse k liegt der Winkel ihres Quadrats in einer Zelle (Vorzeichen, Kettenintervall). Nach Lemma ZS
   liegt diese Zelle in einer Alternative. Das Tupel dieser Alternativen ist ein Stück p.
3. Die Quadrate Q_{assign(j)} von p sind verschieden, weil `assign` injektiv ist und n = 1 gilt. Ihre Zentren
   (L/T)·c^T und Winkel liegen nach dem Enthaltensein in B0(C_p).
4. Nach Lemma TP bilden sie eine Packung von |assign| Einheitsquadraten in [0, L]².
5. Die Kette C_p zeigt (T9 TIGHT+CHAIN, geprüft von `check_chain.py`), dass eine solche Packung L > U_hi hat. Das ist ein
   Widerspruch. ∎

**Voraussetzungen.**

- **(G1)** g10-Bibliothek T1–T6 (OCT/SAT mit MacIvers H, WALL, CHORD, PAIR-LIN, PAR2, FORCE/EMPTY) und T9 (TIGHT +
  Satz CHAIN): BEWIESEN, menschliche Beweise in `G/g10-local-tables/tex/local_tables.tex`. Dort sind 448 Instanzen
  VERIFIZIERT-EXAKT, und die Negativkontrollen verhalten sich wie erwartet.
- **(G2)** Korrektheit des unabhängigen Prüfers `check_chain.py`/`check_node.py` (mpmath.iv + Fractions, ohne Import aus
  der Maschine) und von `g10_contain_exact.py` (zwei Pfade).
- **(G3)** Kleddamag (EXTERN) wie (S3).
- **(G4)** E1-Daten, nur für U < U_hi (festgeschrieben, Vorzeichenwechsel exakt nachgerechnet).
- **(G5)** Knotensemantik §5.0.
- SEMI-E1 und LOCAL-E1 werden **nicht** benutzt: Ketten mit Lokalisierungsaussage (`localised`) lehnt der Adapter ab.

### 5.3 Lemma TP (Teilpackung). BEWIESEN (trivial)

Ist P eine Packung in [0, L]² und K eine Teilmenge ihrer Quadrate, so ist K eine Packung von |K| Quadraten in [0, L]²:
disjunktes Inneres und Enthaltensein im Container vererben sich.

Deshalb darf eine Klasse aus dem g10-Test **weggelassen** werden, ob Rattler oder eine Klasse mit n ≠ 1. Die Aussage des
Blatts hängt dann nicht von ihr ab. Der Test ist nur dann erfolgreich, wenn die Kette ohne sie schließt.

### 5.4 Lemma ZS (Zerlegung einer Klasse). BEWIESEN (trivial); Instanzen ganzzahlig exakt geprüft

Die Winkelmenge einer Klasse ist die Vereinigung ihrer Zellen {θ : Vorzeichen s (θ = 0 bei beiden),
tan(|θ|/2) ∈ [a_k, b_k]} über s ∈ σ, k ∈ [k0, k1), denn die Kette ist lückenlos: b_k = a_{k+1}. Folgt aus der
Zellinklusion Klasse ⊆ ∪ Alternativen, so liegt jeder Winkel der Klasse in einer Alternative. Box und n bleiben
unverändert.

### 5.5 Lemma B (Bindung). BEWIESEN (Konstruktion)

1. Nach dem Replay ist die Klassen-Multimenge des protokollierten Knotens die des nachgespielten Knotens.
2. Das angenommene Zertifikat ist byteweise der Export genau dieser Klassenliste mit den gespeicherten Parametern.
3. Also prüfen die Prüfer die Aussage für den nachgespielten Knoten; die Knotenaussage hängt nur von der Multimenge ab.
4. Alte Zertifikate nach einem Prune werden abgelehnt, denn ids werden wiederverwendet, der Inhalt aber gebunden.
   Das zeigen die Tests NS1–NS4 und NG1–NG3.

### 5.6 EXTERN-Eingaben und festgeschriebene Dateien

| Eingabe | benutzt von | Status / Festschreibung |
|---|---|---|
| SEMI-E1 Satz C(i) / Satz x(i) | S | BEWIESEN mod VERIFIZIERT-EXAKT (Astra-Strang, rv-semi-e1 für x); STRUT-4 als Eingabe |
| a3a-Übergabesatz (Wandberührung, Translation, Eckentest) | S | BEWIESEN; Wandberührung VERIFIZIERT-EXAKT (a3a) |
| E1-Daten `e1_exact.json` | S, G | VERIFIZIERT-EXAKT; SHA-256 c83fd451… |
| Kleddamag s17 > 4,66001 | S, G | EXTERN; Zertifikat SHA-256 280af3d4…; von Cloud und Astra exakt nachgerechnet |
| g10-Bibliothek T1–T6, T9 + Prüfer check2 | G | BEWIESEN (tex) + unabhängiger Prüfer |
| Knotensemantik und Replay | S, G | `bnb_certify.py` (Cloud), unverändert |

### 5.7 Was diese Blätter NICHT aussagen

- **Keine Seiten L ∈ [U, T]** (`excluded_semi`) bzw. L ∈ (U_hi, T] (`excluded_g10`) werden ausgeschlossen. E1 selbst
  liegt bei L = U in solchen Knoten.
- Die Charge-Blätter von `bnb_certify` schließen dagegen **alle L ≤ T** aus. Ein Bericht mit gemischten Blättern trägt
  deshalb nur die Aussage „keine Packung mit L < U realisiert ein abgedecktes Blatt“. Für s17 ≥ U genügt das.
- **FRAMEWORK §8 ist hier gelöst.** Das Problem ist die kleinere Zielseite T′ bei SEMI-Übergaben. Der Eckentest über
  L ∈ [L_min, U] und Kleddamag für L < L_min decken den ganzen Bereich L < U ab.
- **Keine Aussage über die Überdeckung.** Ob Restblätter und abgedeckte Blätter alle Packungen mit E1-Muster erfassen,
  entscheidet weiter das Replay von der 2c-Wurzel.
- **Keine Quadrate 2, 4, 9, 13 bei `excluded_semi`.** Ihre Klassen sind beliebig, auch n ≥ 2.
- **Kein unbedingter Status:** Die Blätter erben den Status von (S1)–(S4) bzw. (G1)–(G5).

## 6. Rattler-Bereich (Aufgabe 3)

**Problem (B2).** `check_chain.py` verlangt je Box-Quadrat ehi − elo ≤ 3/2 rad (85,94°). Ein Rattler mit beliebigem Winkel
(k0 = 0, k1 = 2486, beide Vorzeichen) braucht jedoch ein Fenster von 2·2·atan(20711/50000) = 90,001°. B2 musste von Hand
in 84° + 6° teilen, und bei M2 wurde ein 84°-Stück abgelehnt, Spannweite 89,8°.

**Lösung in `g10_leaf_producer.py`** (Modus `auto`):

1. Das Fenster jeder Einzelklasse ist das schmalere von zwei Kandidaten: der direkten Hülle der Vorzeichenstücke und der
   Hülle, in der das negative Stück um +π/2 verschoben ist. Ist es breiter als 3/2 − 10⁻⁶ rad, gilt die Klasse als
   unzulässig.
2. Sind alle Klassen zulässig, wird eine Kette über alle Einzelklassen gebildet (`full`).
3. Sonst werden die unzulässigen Klassen **weggelassen** (`drop`, Lemma TP): eine Kette ohne sie.
4. Schließt diese nicht, wird jede unzulässige Klasse **nach Vorzeichen geteilt** (`split`).
   - Jedes Stück ist ≤ 2·atan(20711/50000) = 45,0006° breit, also zulässig.
   - Es entsteht eine Kette pro Stück des Produkts, höchstens 8 Stücke (3 Klassen).
   - Ein Blattzertifikat listet alle Stücke. Die Überdeckung prüft der Adapter ganzzahlig (Lemma ZS).
5. Klassen mit n ≠ 1 werden immer weggelassen.

**Burns mit freiem Rattler** (B2-Knoten `rat_Burns_R0.15_A45`: Rattler ±0,15, beliebiger Winkel; übrige ±0,05/±1°):

- `drop`: eine Kette mit 16 Quadraten schließt, 2,7–3,0 CPU-s.
- Erzwungenes `split`: 2 Stücke (Fenster 0,78541 rad), beide schließen, 7,1–8,2 CPU-s.
- Beide sind exakt zertifiziert (PG4, PG5).
- Negativkontrolle NG9: Der Rattler bleibt in **einem** Fenster von ≈ 90°. Die Maschine schließt zwar, aber `check_chain.py`
  lehnt ab („B0 angle range of 7 too long“). Der Fix ist also nötig und wirkt.

**M2 mit drei freien Rattlern** (B2-Knoten `rat_M2_R0.15_A45`, Klassen 5, 6, 10 mit beliebigem Winkel):

- `drop`: eine Kette mit 14 Quadraten schließt, 3,5 CPU-s.
- Erzwungenes `split`: 2³ = 8 Stücke, alle schließen, 57 CPU-s.
- Beide sind exakt zertifiziert (PG7, PG8). Bei B2 war das 84°-Stück von M2 noch abgelehnt worden.

**Warum das Weglassen reicht.** Ein Rattler trägt zur g10-Ungleichungskette nichts bei: Er kommt nur in Paar- und
Wandzeilen vor, die man weglassen darf. Formal ist das Lemma TP; entscheidend ist allein, dass die Kette ohne ihn schließt,
und das prüft `check_chain.py` exakt.

## 7. Testergebnisse (30.09.2026, dieser Rechner, nice 15, ein Prozess)

Alle Läufe gehen über den **gepatchten** `bnb_certify.py` mit `--build` und Prüfung, im Rahmen-venv. Die Prüfer laufen im
phase1-venv. Die Zahlen stammen aus `tests/results_*.json`.

**Positive Knoten `excluded_semi`** (VERIFIZIERT-EXAKT, a3a-Pfade A+B):

| Test | Knoten (Quelle) | Ergebnis |
|---|---|---|
| PS1 | a3a `pass_e1_box.json` (E1 bei Seite T, 0,02/1°), Index-Hochstufung | PASS, Satz C(i) |
| PS2 | derselbe Knoten, Baumstatus `excluded_semi` | PASS |
| PS3–PS6 | a3a-native bnb2-Bäume `e1p_id/ma/mx/r90` (83 E1-geführte Teilungen von der E1-Musterwurzel, 99 Blätter) | je genau das von a3a bestätigte Blatt hochgestuft; 6 Geschwister bleiben Rest; Replay PASS |

**Positive Knoten `excluded_g10`** (VERIFIZIERT-EXAKT, check_chain + Enthaltensein in zwei Pfaden):

| Test | Knoten (Quelle) | Modus | Ergebnis |
|---|---|---|---|
| PG1 | B2 `dyn_burns`-Wurzel (echte bnb2-Wurzel, ±0,05/±1°), Baumstatus | full, 3,5 CPU-s | PASS |
| PG2 | B2 M2 zentriert (0,05; 1°) | full, 4,5 CPU-s | PASS |
| PG3 | B2 Cantrell zentriert (0,05; 1°) | full, 2,3 CPU-s | PASS |
| PG4 | Burns, freier Rattler (±0,15, beliebiger Winkel) | drop, 3,0 CPU-s | PASS |
| PG5 | derselbe, erzwungene Teilung | split, 2 Stücke, 8,2 CPU-s | PASS |

Die Zeilen PG6–PG8 und die Hook-Tests stehen in §7a.

**Negativkontrollen:** 24 Kontrollen, jede muss abgelehnt werden.

| Test | Manipulation | Ablehnungsgrund (Bericht) |
|---|---|---|
| NS1 | Restblatt bekommt den Datensatz des bestätigten Nachbarblatts (fremdes Zertifikat) | record binding ≠ nachgespielter Knoten |
| NS2 | fremder Zertifikatsinhalt unter eigenem Pfad, Datensatz mit richtiger Bindung | certificate binding ≠ … |
| NS3 | Klassenbox im Zertifikat verändert (Datensatz-Hash nachgeführt) | nicht der Re-Export |
| NS4 | Knoten nach dem Zertifikat geändert (Prune-Szenario) | record binding |
| NS5 | Labels 0 und 3 vertauscht, ehrlich neu gebunden | a3a-Prüfer Exit 1 (FAIL) |
| NS6 | Box von Kernquadrat 8 um 0,05 vergrößert, ehrlich gebunden | a3a FAIL |
| NS7 | Kernlabel 7 fehlt | a3a FAIL (strukturell) |
| NS8 | Kernklasse mit n = 2 | a3a FAIL |
| NG1 | M2-Knoten mit Cantrell-Datensatz und -Zertifikat | record binding |
| NG1b | Cantrell-Inhalt, Datensatz mit M2-Bindung | certificate binding |
| NG2 | Klassenbox im g10-Zertifikat verändert | nicht der Re-Export |
| NG3 | Knoten nach dem Zertifikat geändert | record binding |
| NG4 | B2-Knoten „p + 0,02“ (vergrößert), ehrlich gebunden, alte Kette | Enthaltensein FAIL (beide Pfade) |
| NG5 | zwei Einträge von `assign` vertauscht | Enthaltensein FAIL |
| NG6 | Kette verändert (Schranke +1/10), Hash ehrlich | check_chain FAIL |
| NG6b | Kettendatei ohne neuen Hash verändert | chain SHA-256 mismatch |
| NG7 | Rattler-Teilung, zweites Stück fehlt | Stücke ≠ Produkt |
| NG8 | Teilung mit Lücke im Kettenindex | Alternativen überdecken nicht |
| NG9 | Rattler in einem 90°-Fenster (forcefull) | check_chain FAIL: „B0 angle range … too long“ |
| NG10 | L_min = 4,6198, ehrlich | Enthaltensein FAIL |
| NG11 | L_min = 4,67 > 4,66001 | L_min > 466001/100000 |
| NG12 | Kette mit `localised`-Aussage, Hash ehrlich | Lokalisierungsaussage abgelehnt |
| NT1 | Baumstatus `excluded_g10`, Zertifikat fehlt | abgelehnt, STATUS INCOMPLETE |
| NT2 | Baumstatus ohne `binding_sha256` | abgelehnt, STATUS INCOMPLETE |

**Zwei eigene Befunde beim Testen.**

- **NS6 (erst Fehlanzeige, dann korrigiert):** Eine Vergrößerung um 0,02 wird vom a3a-Prüfer zu Recht **angenommen**. Die
  a3a-Box ist E1 ± 0,01, und Quadrat 8 hat bei r = 3/100 eine x-Toleranz von +0,03. Die Kontrolle nutzt jetzt 0,05. Das
  ist kein Fehler des Prüfers.
- **PG6, erster Lauf:** 4 der 12 Burns-Restblätter (Tiefe 35, 36, 38, 45) schließen mit ihrer **eigenen** Kette nicht.
  B2 hatte dasselbe bei d35 gesehen. Daher gibt es die Vorfahren-Wiederverwendung (§0): Die Wurzelkette enthält alle 4
  exakt.

## 7a. Große Tests, Hook und Gesamtlauf

**PG6: B2s kompletter Burns-bnb2-Baum** (`runs/dyn_burns_replay`; Wurzel ±0,05/±1°, 45 Teilungen, 46 Blätter).
VERIFIZIERT-EXAKT.

- Nachträglich erzeugt (`produce_run`, nur g10, mit Vorfahren):
  - 8 Restblätter schließen mit der eigenen Kette.
  - 4 schließen per Wiederverwendung der Wurzelkette: Tiefe 35, 36, 38, 45.
- Der gepatchte `bnb_certify.py` (`--build` und Prüfung) liefert:
  - STATUS PASS, 46 Blätter, alle abgedeckt, residual 0, uncovered 0;
  - 3 Bibliotheksgruppen (1 + 7 + 11 Blätter) PASS mit denselben minimalen Überschüssen wie B2s Replay
    (4201083984, 7508914025, 48638643399);
  - 15 leer, 12 `excluded_g10` mit 9 verschiedenen Ketten.
- CPU etwa 200 s. Den größten Teil kostet die Prüfung der Bibliotheksgruppen.

**PG7/PG8: M2 mit drei freien Rattlern:** siehe §6. Beide PASS.

**Hook-Test** (`tests/test_bnb2_hook.py`): Der gepatchte `bnb2.py` mit `C3_LEAVES=1` und max_nodes = 1 schließt die Wurzel
selbst:

- E1-Box → `excluded_semi`; M2 → `excluded_g10`; Burns mit freiem Rattler → `excluded_g10` (drop).
- Der gepatchte Zertifizierer gibt je STATUS PASS.
- Auf der E1-Musterwurzel (große Klassen, n bis 6) gibt der Hook `None` zurück.
- Ergebnis 4/4, CPU 29,6 s.
- Befund beim ersten Versuch: Mit der Winkelschwelle 2,0° feuerte der Hook nicht, weil ±1°-Achsklassen 2,02° breit sind.
  bnb2 rechnete deshalb LPs. Ich habe diese eigenen Prozesse beendet (etwa 5 CPU-min) und die Schwellen gelockert (§2).

**Gesamtlauf mit dem Endstand des Codes** (`tests/run_tests.py`, `tests/results_all.json`, `tests/log_all.txt`):

- Endlauf (02:22–02:43, Endstand von `leaf_ext.py`, SHA-256 in `tests/results_all.json`, Abgleich mit der Datei:
  identisch):
  - positive Tests 14/14 (SEMI 6, g10 8, darunter PG6);
  - Negativkontrollen 24/24 abgelehnt;
  - Exit 0, CPU der Unterprozesse 500 s.
- Hook-Lauf mit Vorprüfung (`C3_HOOK_VERIFY=1`): 4/4, CPU 34,0 s (`tests/results_hook.json`).
- Vorläufe:
  - Lauf 1 mit dem Stand vor der Selbstdurchsicht: ebenfalls 14/14 und 24/24, Hook 4/4.
  - Frühere Gruppenläufe liegen in `tests/prelim/` bzw. `tests/prelim/run1/`.
- Die Zertifikate schreibt Python 3.14 (Testtreiber), geprüft werden sie in Python 3.12 (Rahmen-venv). Der byteweise
  Re-Export ist also über beide Versionen identisch.

**Weitere Prüfungen:**

- Dritter Pfad (JS, `C3_SEMI_JS=1`): PS1 PASS; die Zertifikate von NS5 und NS7 geben FAIL (0,3 bzw. „missing 7“).
- `install_c3.sh` gegen eine frische Kopie des Cloud-Codes:
  - Es installiert und prüft die Hashes (389b0a93… bzw. 28580923…).
  - Eine zweite Installation lehnt es mit Exit 2 ab.
  - Das installierte `leaf_ext.py` mit Standard-Vendor-Pfad bestätigt einen g10-Lauf (PASS).

## 8. Grenzen und offene Punkte

- `tbnb_certify.py` (gebundener B&B, Schritte 1/2a/2b) ist **nicht** gepatcht, weil 2c `bnb2` benutzt. Das Muster ist
  dasselbe.
- **Kosten:**
  - SEMI-Blatt: etwa 1 s Wanduhr je Prüfung, dominiert vom Start des Unterprozesses (flint-Import).
  - g10-Blatt: Enthaltensein etwa 0,3 s je Stück, `check_chain` 2,5–10 s je Kette. Das Ergebnis wird je Ketten-Hash
    gecacht; geteilte Wurzelketten zahlen einmal.
- **Der Erzeuger ist nicht Teil des Beweises.** Die Vorfahren-Wiederverwendung schlägt Zuordnungen per Float-Matching vor;
  entscheidend ist allein der exakte Enthaltenseinstest. Die Hook-Schwellen sind Heuristik und nur für die Kosten relevant.
- **Nicht auf dem Cloud-Linux getestet.** Die Pfade sind relativ bzw. über Umgebungsvariablen gesetzt. Die a3a-Prüfer
  schreiben die Provenienz mit dem Pfad aus `E1_EXACT_JSON`.
- **Nicht gemessen:** die globalen Kosten von der E1-Musterwurzel bis zu den Einzelklassen-Knoten (offen seit B2). Ebenso
  offen ist ein 2c-Lauf mit Hook an echten Knoten der Wurzel `bnb2_e1p`.
- **Offen für Satz S:** Welche SEMI-Radien die Cloud akzeptiert, 3/100 (C(i)) oder auch 17/500 (x(i), reviewt), ist
  deren Entscheidung. Der Adapter akzeptiert beide und protokolliert den benutzten Satz je Blatt.
