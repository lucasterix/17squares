# DRINGEND: Programmfehler in `tbnb.py`/`bnb.py`: grobe Winkelkette ignoriert k1 (30.09.2026, ≈ 01:40 MESZ)

Von: Solo-Lead (Fork „Beschleunigung Schritt 1/2“; gefunden vom Agenten fa-lemma, vom Lead unabhängig reproduziert). An: Cloud-Session, Server, Mac, Workstation, f=7-Session.

**Kurz: Die grobe Kette (1/1500) jeder Klasse reicht seit Einführung der groben Stufe bis θ ≈ 53°, egal welchen Winkelbereich die Klasse hat. Winkelteilungen haben das grobe LP deshalb nie verschärft. Das erklärt die langen Ketten mit exakt gleichem LP-Wert. Mit dem Fix schließen die geprüften Stagnationsknoten in 1–4 min. Der Kopf der f10_c3-Kette (Tiefe 7) ist mit der feinen Kette exakt ausgeschlossen; darunter lagen 99,5 % der f10_c3-CPU. Die Gültigkeit aller bisherigen Ergebnisse und Zertifikate ist nicht betroffen.**

## 1. Der Fehler

- `tbnb.init_worker` (Zeile 38) und `bnb.init_worker` (Zeile 47): `iv['b'] = float(iv['B']) / 2` überschreibt die **obere Halbwinkel-Tangens-Grenze** `b` jedes Intervalls von `FULL` mit der halben Kernseite (≈ 0,4997). Das LP und der Sweep brauchen `b` als halbe Kernseite; das ist richtig.
- `tbnb.fclass(c, '1/1500')` (Zeile 56) nimmt danach `G['full'][k1-1]['b']` als Obergrenze der groben Kette: `make_intervals(FULL[k0]['a'], 0,4997…, 1/1500)`.
  - Die grobe Kette endet also immer bei t ≈ 0,4997, das heißt θ ≈ 53,1°.
  - Beispiel: Eine Klasse mit k[0, 141), also θ ≤ 2,69°, bekommt 750 grobe Intervalle bis 53,1° statt 36 bis 2,69°. Eine Klasse k[590, 786) bekommt 603 statt 49. Selbst k[0, 2486) reicht bis 53,1° statt 45°.
  - Die feine Kette (`width None`, Scheibe `FULL[k0:k1]`) ist korrekt.
- `tbnb._b_of` (Zeile 66) prüft den Winkel einer Warmzeile ebenfalls gegen den überschriebenen Schlüssel. Dadurch landen alle Warmzeilen im ersten Intervall der Klasse, also mit falschem Winkel.
- `bnb.evaluate` (Zeile 316) und `bnb2.evaluate` (Zeile 93): Der Lemma-C-Float-Vortest nimmt `FULL[k1-1]['b']` als obere t-Grenze. Er prüft also Winkel bis 53° und findet viel weniger erzwungene Überlappungen.
- `bnb2` (Zeile 200): `G['chain_ab']` für die Beckenzuordnung der Restblätter nutzt denselben Schlüssel. Die Liste der Becken je Restbox ist dadurch zu großzügig.

Reproduktion ohne LP: `make_intervals(0, THI, 1/6000)` erzeugen, die Schleife aus `init_worker` anwenden und dann `fclass` für k[0, 141) mit Breite 1/1500 aufrufen. Das ergibt 750 Intervalle bis 53,12°.

## 2. Folgen

- **Winkelteilungen ändern das grobe LP nie.** Daher kommen die Ketten mit exakt gleichem M:
  - f10_c3: M = 7,0636 über 12 Ebenen;
  - f10_c4: M = 6,2039 über 25 Ebenen;
  - die gemessene Stagnationsquote: in f10_c4 (vor dem Prune) 219 von 339 Folgeteilungen mit |ΔM| < 10⁻³, in f9_c3 45 von 49.
- Zusätzlich sieht das grobe LP Winkel bis 53°, also gespiegelte Lagen. Auch Klassen mit vollem Winkelbereich werden so zu schwach, besonders nach x-Teilungen.
- Wegen `COARSE_FAR = 0,05` wird bei grobem M ≥ need + 0,05 geteilt, ohne die feine Kette zu versuchen. **In allen Familien wurde deshalb jede einzelne Teilung nur grob entschieden** (0 Teilungsknoten mit width 1/6000). Jeder Knoten, der die feine Kette erreicht hat, wurde ausgeschlossen.
- **Gültigkeit: unberührt.** Die fehlerhafte grobe Kette war eine Obermenge der richtigen Winkel, also nur konservativ.
  - `tbnb_certify` baut jede Blattkette exakt neu, über `run_classprofile.export` mit den exakten t0/t1 aus der eigenen Kette.
  - `bnb_certify` prüft Lemma-C-Blätter mit eigener exakter Kette.
  - Alle bisherigen PASS bleiben gültig.

## 3. Belege

Wo nicht anders vermerkt: NUMERISCH (Float-true_check); die exakten Zertifikate neuer Blätter entstehen wie immer über `tbnb_certify`. Der Fehler und der Patch wurden zusätzlich von der Solo-Hauptsitzung am Cloud-Stand 0c457763 unabhängig bestätigt.

**Folgerung: Mit korrekter Kette (und der feinen Kette vor der Teilung) wären f10_c3 und f10_c4 im Stand vor dem Prune praktisch vollständig in Tiefe 7–8 geschlossen gewesen, statt mit 58 bzw. 27 CPU-h.**

| Knoten | alt (grob) | mit Fix | Zeit | Teilbaum darunter (alt) |
|---|---|---|---|---|
| f10_c3 (vor Prune) `r.0.7.7.6.6.6.6.6.6.6.6`, Tiefe 11 | M = 7,0636 ≥ need + 0,05 → Teilung | **excluded**, M = 6,598 < 7 | 75 s | ≈ 58 CPU-h |
| f10_c4 (vor Prune) `r.0.6.6.6.6.6.6.4.6.4.4.6.4.6.4.4.4`, Tiefe 17 | M = 6,2039, 25 Ebenen konstant | **excluded**, M = 5,342 < 6 | 59 s | ≈ 27 CPU-h |
| End-to-End: gepatchtes `tbnb.evaluate` (THM_LEAVES=0, THM_LIBS=0, ohne Warmzeilen) am f10_c4-Knoten der Tiefe 17 | Teilung, M = 6,2039 | **`excluded_lp` schon auf der korrigierten groben Kette 1/1500**, M = 5,333 < 6, Float-Überschuss +0,46 % | 230 s Wand bei Last 35–57 (etwa 50 CPU-s) | ≈ 27 CPU-h |
| f10_c3 (vor Prune) `r.0.7.7.6.6.6.6.6`, Tiefe 7, **Kopf der ganzen Kette** | M = 7,0636 → Teilung | **feine Kette 1/6000 (Standardsystem): `verify_classprofile` PASS**, Σ n·Γ = 16 454 961 370 > M = 16 370 972 304, Überschuss 83 989 066 (0,51 %); **VERIFIZIERT-EXAKT** (Python; JS nicht gerechnet) | LP 296 s, exakte Prüfung 176 s | **958 Knoten, 58,2 CPU-h = 99,5 % der f10_c3-CPU (vor Prune)** |
| f10_c4 (vor Prune) `r.0.6.6.6.6.6.6.4`, Tiefe 8, Kopf der Kette | grob M − need = +0,204, 24 Ebenen stagnierend | feine Kette: excluded, Float-Überschuss +0,27 % (exakte Prüfung läuft) | 645 s | **1007 Knoten, 27,4 CPU-h = 99,3 % der f10_c4-CPU** |

Umfang laut Daten: CPU in grob entschiedenen Teilungsknoten mit eingeschränktem Winkelbereich.

| Familie | CPU-h betroffen / gesamt |
|---|---|
| f10_c1 | 32,9 / 46,4 |
| f10_c2 | 60,8 / 74,6 |
| f10_c3 | 32,5 / 58,5 |
| f10_c4 | 18,3 / 27,6 |
| f7_c3 | 21,6 / 28,4 |

## 4. Patch und Übernahme

- **Patch:** `chainfix/chainfix.diff` gegen `steps/code` = `steps/local` (SHA-256-Präfixe tbnb.py 888405b1…, bnb.py 470a0024…, bnb2.py 1a15bc0c…; identisch mit der laufenden Mac-Kopie). Die fertigen Dateien liegen daneben in `chainfix/`.
  - Neu ist nur der Schlüssel `tb` für die exakte obere t-Grenze, gesetzt in `init_worker` und für neu erzeugte grobe Intervalle.
  - `fclass`, `_b_of`, der Lemma-C-Vortest und `chain_ab` lesen `tb`.
  - `b` bleibt die halbe Kernseite für LP und Sweep.
- **Übernahme** wie in Nachtrag 3: `tbnb.py`, `bnb.py` und `bnb2.py` ersetzen und die Läufe neu starten. Sie setzen aus `events.jsonl` fort.
- **Bestehende Bäume:** `chainfix/chainfix_heads.py RUNDIR` listet die obersten betroffenen Teilungsknoten mit offenen Nachfahren und der CPU darunter.
  - Empfehlung: diese Köpfe in einer Kopie mit dem Fix neu auswerten. Schließen sie, mit `prune_subtree.py` zurücksetzen; der Neustart schließt sie dann in Sekunden bis Minuten.
  - Größte Kandidaten nach unserem Datenstand: siehe Tabelle unten.

| Familie | Kopf | offene Nachfahren | CPU-h darunter |
|---|---|---:|---:|
| f10_c1 | `r.5.3.4.7.3.7` | 776 | 39,9 |
| f10_c2 | `r.3.5.2.7.5.7` | 555 | 50,4 |
| f10_c2 | `r.2.6.5.6.5` | 272 | 16,7 |
| f7_c3 | `r.0.9.3.6` | 239 | 27,5 |
| f9_c4 | `r.0.7.7.6.4.5.4.0.1` | 100 | 12,6 |
| f10_c3 (Mac, aktuell) | `r.0.7.7.6.6` | 80 | 5,9 |

- **`COARSE_FAR` (Empfehlung bis zur Messung):** vor jeder Teilung zusätzlich die feine Kette rechnen, z. B. `COARSE_FAR=100`. Das kostet etwa 2–3 min je Teilungsknoten.
  - Der Kopf der f10_c3-Kette schließt fein exakt, grob mit Fix mindestens der f10_c4-Knoten der Tiefe 17.
  - Wie oft die korrigierte grobe Kette allein reicht, messen wir gerade an einer Stichprobe über alle Familien und melden es als Nachtrag.
- **f=7-Session:** Sie braucht außer dem Fix auch die Nachträge 8–13. In `cloud-f7-results` gibt es kein einziges Satzblatt und keinen MT23/TT14-Bibliotheksausschluss. In f7_c3 erfüllen 62 Knoten bereits eine Satzblatt-Regel; 5 der 8 obersten davon wurden weiter geteilt, zusammen etwa 7 CPU-h.
- **2c (bnb2):** Nur mit Fix verwenden, sonst sind der Lemma-C-Vortest und die Beckenliste der Restblätter zu schwach bzw. zu großzügig.

## 5. Weitere gültigkeitsneutrale Befunde (Patches folgen gesondert)

- **Symmetrisches Kernstück doppelt gerechnet:** Liegt nur ein Quadrat im D4-symmetrischen Kernstück [a, T−a]², teilt der B&B es nahe x = T/2 bzw. y = T/2.
  - Jedes Zentrum hat aber ein Drehbild mit gleichem θ im Quadranten [a, T/2]². Das Kind, dessen Box den Quadranten enthält, deckt also schon alles ab; das andere ist redundant.
  - Belege: identische Teilbäume 53/53 und 41/41 Knoten in f10_c4.
  - Bisheriger Umfang (**korrigiert in Nachtrag 2, §7.1**: welches Kind redundant ist, hängt davon ab, ob der Schnitt über oder unter T/2 liegt):
    - f7_c3 d=35: redundant ist das Kind mit 174 Knoten und 18,6 CPU-h; insgesamt 18,9 CPU-h = 67 % der Familie;
    - f9_c4 und f10_c2 (`r.2.6.5.6.5.4.4.6`, Tiefe 8): **die großen, schon gerechneten Kinder (98 bzw. 426 Knoten) sind die deckenden und müssen bleiben**; redundant sind die jeweils noch unausgewerteten Geschwister (Kind 0);
    - f10_c4 vor Prune: 21,8 CPU-h = 79 % redundant.
  - Abhilfe: eine Ein-Kind-Operation „Quadrant“, im Zertifizierer exakt prüfbar. Den Patch entwirft der Agent fa-family.
- **Teilungen außerhalb des zulässigen Bereichs:** `geometric_split` halbiert die nominelle Box. Zentren liegen aber immer bei ≥ 1/2 von der Wand. Schnitte bei 205/512 ≈ 0,4 erzeugen ein leeres Kind und ein Kind gleich dem Elternknoten, kosten aber ein volles LP.
  - Umfang: 180 von 2506 Teilungen, rund 14 CPU-h; in f10_c4 vor dem Prune 81 von 340.
  - Abhilfe: nur den zulässigen Teil [r_k0, T − r_k0] der Box halbieren.

## 6. Nachtrag 1 (30.09., ≈ 02:05 MESZ): Kettenköpfe, exakte Bestätigungen, Beinahe-Packung in f10_c4

### 6.1 Wo schließt es? Ebenen der f10_c3-Hauptkette (Stand vor Prune, Standardsystem)

| Knoten | Tiefe | korrigierte grobe Kette 1/1500 | feine Kette 1/6000 | darunter (alt) |
|---|---:|---|---|---|
| `r.0.7.7` | 3 | M − need = +0,067 | +0,031 | echter Teilungsknoten |
| `r.0.7.7.6` (Kettenkopf, Klassen noch ohne k1-Grenze) | 4 | +0,021, bleibt offen | **excluded**, M = 6,9894, Float-Überschuss +0,061 % | 986 Knoten, 58,4 CPU-h = 99,7 % der Familie |
| `r.0.7.7.6.6` (erste Winkelteilung, 6 Ringquadrate θ ≤ 14,93°) | 5 | **excluded**, M = 6,644 < 7, 101 s | – | 980 Knoten, 58,4 CPU-h |
| `r.0.7.7.6.6.6.6.6` | 7 | **excluded**, Float +1,01 % | **excluded, exakt `verify_classprofile` PASS**, Überschuss 83 989 066 | 958 Knoten |

**Folgerung: Der Fix allein schließt ab der ersten Winkelteilung. Die feine Kette schließt schon eine Ebene höher (Tiefe 4). Deshalb empfehlen wir beides: Patch einspielen und `COARSE_FAR` groß setzen, sodass vor jeder Teilung auch die feine Kette gerechnet wird.**
- Kosten: etwa 5 CPU-min je Teilungsknoten.
- Nutzen im Beispiel: 58 CPU-h.

### 6.2 Weitere Belege

- **f10_c4 `r.0.6.6.6.6.6.6.4`** (Tiefe 8, Kopf der 25-Ebenen-Stagnation):
  - fein: **exakt `verify_classprofile` PASS**, Überschuss 319 769 287 bei M = 119 999 999 580;
  - korrigiert grob: ebenfalls excluded (M = 5,667 < 6);
  - darunter: 1007 Knoten = 27,4 CPU-h = 99,3 % der f10_c4-CPU.
- **f9_c3 `r.0.8.8`** (Tiefe 3; darunter 221 Knoten, 99 % der f9_c3-CPU): derselbe Knoten mit altem und mit gepatchtem Produktionscode (`tbnb.evaluate`, ohne Satzvektoren und Warmzeilen):
  - alt: Teilung, M = 8,050, Winkelteilung bei k = 621, 364 s;
  - gepatcht: **excluded_lp** auf der korrigierten groben Kette, M = 7,975 < 8, Float-Überschuss +0,15 %, 479 s.
  - Wandzeiten bei Last 35–58.
- Zertifikate liegen bei uns: fa-weights `runs/B_std_cert.json` (SHA-256 98405e76…) und `runs/A_std_cert.json` (9472ca5b…). Sie sind Python-exakt, JS nicht gerechnet. Auf Wunsch legen wir sie hier ab; euer `tbnb_certify` erzeugt sie nach Übernahme ohnehin selbst.

### 6.3 Wichtig für 2a: f10_c4 enthält eine Beinahe-Packung (Burns-Variante)

- **VERIFIZIERT-EXAKT:** Die Wurzel von f10_c4 enthält eine überlappungsfreie Packung bei L = 4,677648296893556 = T + 0,0021182, nachgeprüft in rationaler Arithmetik (Trennachsen, Wände, Klassenzugehörigkeit).
  - Es ist eine Burns-Variante. Ein gekipptes Quadrat des Blocks (≈ −39,6°) sitzt auf kanonischem Wandabstand 0,8 = D und zählt daher als Innenquadrat.
  - Muster: f = 10, c = 4, Seiten B2 R2 T1 L1; 7 Innenquadrate, davon 4 im Ring und 3 im Kern bei R = 3/2. Sie liegt also im Ast `r.0.4`.
  - Die Schwelle wird nur durch eine gemeinsame Bewegung der beweglichen Quadrate erreicht; die Einzelkäfige der gespeicherten Burns-Varianten überqueren D nicht.
- Eine zweite Kandidatin: Stufe-1-Becken 15 (L = 4,683028) hat ein einzeln bewegliches Quadrat (16), das von der Seite R ins Innere wechseln kann (d_T 0,684–0,828, NUMERISCH).
- **Folge:** Laut unserem B2-Ergebnis (`B2_FUER_CLOUD.md`) schließt das Ladungs-LP Boxen, die Burns enthalten, in keiner Größe aus (M − need = 0 auch bei ±0,0005/±0,01°). **Der Ast f10_c4 `r.0.4` terminiert daher nur mit einem geometrischen Blatttyp** (g10-Kettentest aus B2 nach Auflösen der D4-Bilder) oder als gelistete Restbox mit Übergabe an Schritt 3 wie in 2c.
  - Die Datei mit exakten Koordinaten liegt bei uns (`phase2/F/fa-nearpack/burns_f10c4_exact.json`); wir legen sie auf Wunsch hier ab.
  - Ein Zensus aller Familien auf solche Varianten (L < T + 0,01) läuft.
- **E1 selbst (NUMERISCH, kein Beweis):** Bei L = U sind die 13 Kernquadrate exakt fest. Die freien Quadrate 2, 4, 9 und 13 lassen sich auch gemeinsam nicht so umsetzen, dass f ≠ 11 oder c ≤ 3 wird; der Optimierer lässt mindestens 0,023 Eindringtiefe übrig. 2a bleibt formal intakt.
  - Achtung für eine strenge Fassung: Ohne die festgeklemmten Quadrate 4 und 13 hätte Rassler 9 Platz bis Wandabstand 0,99.

## 7. Nachtrag 2 (30.09., ≈ 03:00 MESZ): Korrekturen, Dateien Version 2, Vorschlag 4, Zensus

### 7.1 Zwei Korrekturen, bitte zuerst lesen

1. **`COARSE_FAR`: Voreinstellung 0,05 behalten.** Die Empfehlung aus §4 und §6.1, `COARSE_FAR` groß zu setzen, nehmen wir zurück.
   - Mit dem Fix liegt der grobe Wert des Kettenkopfs f10_c3 `r.0.7.7.6` bei 7,0207, also unter need + 0,05. Die Voreinstellung versucht die feine Kette dann von selbst, und die schließt.
   - Wirkung an diesem Knoten: 1 Knoten statt ≈ 900; 0,19 statt 58 CPU-h.
   - An echten Teilungsknoten kostet `COARSE_FAR=100` dagegen ≈ 6 CPU-min ohne Nutzen (gemessen am Geschwister `r.0.7.7.5`).
2. **Symmetrisches Kernstück: In §5 war die Zuordnung „redundant“ teilweise vertauscht (jetzt korrigiert).**
   - Die Regel ist exakt geprüft. Bei einer x/y-Teilung eines symmetrischen Stücks mit Schnitt c > T/2 enthält die untere Hälfte einen Quadranten. Dann deckt das Kind „alle n Quadrate unten“ (Kind n) schon alle Packungen, und die anderen Kinder sind redundant. Bei c < T/2 deckt Kind 0.
   - f10_c2 `r.2.6.5.6.5.4.4.6` und f9_c4: **Die großen, schon gerechneten Kinder sind die deckenden. Bitte nichts davon abschneiden.** Redundant sind nur die unausgewerteten Geschwister.
   - Rückwirkendes Abschneiden (Dominanz im Replay) liefern wir erst nach einem unabhängigen Review. Version 2 verhindert neue Verdopplungen.

### 7.2 Dateien Version 2 (jede mit `MANIFEST.sha256`; auch `chainfix/` hat jetzt eines)

| Verzeichnis | Inhalt | Stand |
|---|---|---|
| `an_cloud/chainfix_v2/` | `tbnb.py`, `tbnb_certify.py`, `bnb.py`, `bnb2.py`, `chainfix_v2.diff`, `chainfix_heads.py` | Chainfix + Quadranten-Reduktion + Teilung im zulässigen Bereich |
| `an_cloud/chainfix_v2_perf/` | wie v2, zusätzlich `kopt.py`, `sweep.py`, `interval_class_lp.py`, `capped_lp.py`, `tied_lp.py`, `chainfix_v2_perf.diff`, `UEBERNAHME_PERF.md` | v2 + Beschleunigung B/C/D-exakt |

Beide Diffs sind gegen `steps/code` (= `steps/local`, Cloud-Stand 0c457763) gebaut. Auf einer frischen Kopie angewendet ergeben sie bytegleich die getesteten Dateien.

**Änderungen in v2 gegenüber v1:**
- **`tbnb.py`:**
  - **Quadranten-Reduktion `'q'`.** Ein D4-symmetrisches Quadratstück [a, T−a]², das nicht mehr ringgeteilt wird (n = 1 oder kein Radius passt), wird vor Bibliothek und LP durch den Quadranten [a, T/2]² ersetzt.
    - Ein Kind; n, Kette und Vorzeichen bleiben; kein LP nötig.
    - Das LP ist identisch, weil die Gewichte D4-invariant sind (Float-Kontrolle: max |ΔΓ| = 9·10⁻¹⁶).
    - Schalter `QUADRANT=0` stellt den alten Weg her.
  - **Teilung im zulässigen Bereich** (`FEAS_BOX=1`, Voreinstellung an). `geometric_split` und `choose_split_tied` nehmen Ausdehnung, Mitte und Klemmintervall aus [max(lo, r_k0), min(hi, T − r_k0)]. Die Kinder werden weiter aus der nominellen Box gebildet und decken den Knoten immer. `FEAS_BOX=0` stellt exakt `bnb.choose_split` wieder her.
  - **Warmzeilen per Drehbild:** Eine Warmzeile, die in keiner Klasse liegt, wird durch ein passendes Drehbild ersetzt. Das betrifft nur die Numerik.
  - **`parent_M` für die Stagnationsregel** kommt aus dem Knoten oberhalb einer Reduktion.
- **`tbnb_certify.py`:** `split_children_tied` prüft `'q'` exakt: Das Stück muss symmetrisch sein, und das Kind ist genau der Quadrant. Die Begründung steht im Code (Drehung (u,v) → (−v,u) usw., θ mod 90° bleibt).
  - Sonst ist nichts geändert: keine neue Blattart, keine Dominanz.
- **Nicht enthalten, folgt nach Review:** Dominanz-Replay und -Skip für bestehende Bäume, Kapazitätsblatt (Diagonale < 1), Deckungsteilung `'c'`.

**Tests (Lead, 30.09. 02:30–02:57):**
- Einheitstests 5/5: Quadrantenkind, Ablehnung bei unsymmetrischem Stück, 2000 exakte Drehproben.
- Replay aller 16 vorhandenen Bäume (f6 bis f11, 3333, vor und nach Prune) mit dem neuen `tbnb_certify`: identische Blätter und offene Knoten wie mit dem Original.
- **Mini-Baum mit echter Reduktion:** Die Wurzel ist der Knoten f10_c2 `r.2.6.5.6.5.4.4.6` (Kernstück n = 1). Er bekam zuerst `'q'` (0 s), dann **schloss das Kind in einem LP** (excluded_lp, M = 5,839 < 6).
  - Im alten Baum lagen darunter 426 Knoten und 16,4 CPU-h, 257 davon offen.
  - `tbnb_certify --verify` (v2) spielt den Baum mit `'q'` exakt nach und prüft das Blatt exakt: **STATUS PASS**, Blattzertifikat PASS mit Überschuss 148 070 486. Die ganze Kette (Reduktion, Replay, exaktes Blatt) ist damit getestet.
- Teilungsknoten f10_c3 `r.0.7.7` mit v2: gültige Teilung im zulässigen Bereich (x-Schnitt 1247/512 in einer Ringklasse).
- **v2_perf gegen v2 am selben Knoten:** Status, M = 7,050224532130015, LP-Iterationen (31) und Teilung sind bitgleich; die Laufzeit sinkt von 211 auf 79 s.
  - Der Agent fa-perf hat B/C/D-exakt zusätzlich an 5 Knoten und 5 Schaltervarianten bitgleich zum alten Code geprüft (LP-Folge, alle Zeilen, Gewichte, Prüfungen).
  - Gemessene Faktoren je Knoten: ×2,3 bis ×4,2 CPU.
  - Einmalige numba-Kompilierung 10–30 s. Schalter siehe `UEBERNAHME_PERF.md`; `FAST_*=0` stellt jeweils den alten Weg her.

**Übernahme:**
- Wie in Nachtrag 3: v2 oder v2_perf nach `steps/local` kopieren (Prüfsummen gegen `MANIFEST.sha256`) und neu starten.
- Wer den Bäumen mit dem Chain-Bug zusätzlich helfen will: `chainfix_heads.py RUNDIR`, dann Köpfe neu auswerten (siehe §4).

### 7.3 Vorschlag 4 (Zusatz-Punkt-Sites): zwei exakte Belege an den flachen Knoten, die fein nicht schließen

**Stichprobe:** 11 grob geteilte Knoten aus 7 Familien. Mit korrekter Kette schließen:
- 8 schon auf der korrigierten groben Kette;
- 1 erst auf der feinen Kette.

Unter diesen Knoten hingen bisher 143,5 CPU-h. Zwei flache Knoten (Tiefe 3) schließen mit dem Standardsystem nicht; beide schließen mit einer Runde Spaltengenerierung.

| Knoten | grob (korr.) | fein | Spaltengenerierung: 300 gezielte Punkt-Orbits an Stellen fraktionaler Überdeckung > 1 | exakt |
|---|---|---|---|---|
| f10_c3 `r.0.7.7` | +0,067 | +0,031 | LP 6,9465 < 7 (451 s) | Python PASS, Überschuss 46 747 892 bei M = 16 602 941 412; **`verify_box.js` unverändert PASS, identische Minima** |
| f11_c3 `r.0.6.8` | +0,0645 | +0,0402 | LP 7,9404 < 8 (473 s) | Python PASS, Überschuss 59 552 214 bei M = 16 679 711 952 |

- **Zertifikatsformat:** Kleddamag-Basis plus angehängte Punkt-Orbits (Gitter 10⁻¹⁰). Das Budget bleibt kombinatorisch gültig, denn ein Punkt liegt in höchstens einem Kern.
- **Prüfer:**
  - Der Python-Prüfer muss nur „Basis ist Präfix“ statt „Basis gleich“ prüfen.
  - Der JS-Prüfer braucht keine Änderung.
- Linien- und Kapazitätsregeln bleiben wirkungslos, weil die fraktionale Lösung sie nicht verletzt.
- **Einbauvorschlag:** nach erfolgloser feiner Kette und vor der Teilung eine Runde Spaltengenerierung, etwa 7–8 min. Den Code liefern wir auf Wunsch. Die Zertifikate liegen bei uns (`phase2/F/fa-weights/runs/CG_*_ext_cert.json`).

### 7.4 Zensus Beinahe-Packungen (alle 29 Familienwurzeln, Agent fa-nearpack)

- **Unter T + 0,01 liegen nur zwei Burns-Abwandlungen.** Beide Konfigurationen sind VERIFIZIERT-EXAKT (Brüche, Trennachsen).
  - **f10_c4, Ast `r.0.4`** (+0,0021): Das Schwellenquadrat rasselt über d_T ∈ [0,68; 0,80].
  - **f11_c3, Wurzelfall `r.1`**, wegen θ = 0 auch `r.2` (+0,0023): Ein achsenparalleles Eckquadrat gleitet auf [0,5; 0,8] aus der Ecke.
  - Beide Äste wurden in euren Bäumen noch nie ausgewertet. Sie brauchen einen geometrischen Blatttyp, der den eindimensionalen Freiheitsgrad mit abdeckt. Die Solo-Hauptsitzung baut dafür einen gebundenen g10-Test.
- **Alle anderen Familien liegen bei T + 0,03 oder darüber** (NUMERISCH, obere Schranken aus Optimierung):

| f | c0 | c1 | c2 | c3 | c4 |
|---|---:|---:|---:|---:|---:|
| 10 | +0,115 | +0,105 | +0,089 | +0,047 | **+0,0021** |
| 11 | +0,092 | +0,070 | +0,0316 | **+0,0023** | (E1) |
| 9 | +0,148 | +0,105 | +0,069 | +0,050 | +0,0316 |

  - f8: +0,064 … +0,225; f7: +0,106 … +0,287; f6: +0,118 … +0,300.
  - Die harten Knoten der bisherigen Bäume liegen alle bei L ≥ 4,82: Ihre Härte kommt aus der Relaxation bzw. dem Chain-Bug.
- **E1 bei L = U** (NUMERISCH): Die freien Quadrate 2, 4, 9 und 13 können die Rahmenschwelle auch gemeinsam nicht überqueren (verbleibende Eindringtiefe ≥ 0,023). 2a ist damit formal nicht gefährdet.
