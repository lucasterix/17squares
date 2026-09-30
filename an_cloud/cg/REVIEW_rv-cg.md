# rv-cg: unabhängiges Gültigkeits-Review der knotenweisen Spaltengenerierung (CG)

Reviewer `rv-cg`, 30.09.2026. Gegenstand: Patch `F/cg/patch/cg.diff` (SHA-256 4d25c6ee…) gegen `F/code_live2/`,
gepatchter Stand `F/cg/code/`, Übergabe `F/cg/UEBERNAHME.md`, Tests `F/cg/RESULT.md`. Eigene Kopie und alle eigenen
Rechnungen unter `F/rv-cg/` (Code-Kopie `code/` byteidentisch zu `F/cg/code/`; Läufe `runs/`). Alles `nice -n 19`,
ein Prozess, ≈ 0,7 CPU-h; Live-Klon nur gelesen, nichts nach /tmp, keine git-Befehle.

## 0. Urteil

**accept mit Auflagen.** Kein Pfad gefunden, auf dem ein CG-Zertifikat als PASS akzeptiert wird, ohne dass
Σ n_k Γ_k > M für die nachgespielten Klassen des Knotens exakt nachgerechnet wurde. Die Zertifikatsemantik mit
Zusatz-Punktorbits ist korrekt (BEWIESEN, §2); die Prüfer (Python) erzwingen Basis-Präfix, vollständige D4-Bahnen,
Container, Site-Eindeutigkeit und die exakte Budget-Neuberechnung, Kleddamags `expand` prüft Duplikate/Container/Budget
ein zweites Mal, `verify_box.js` ein drittes Mal unabhängig. 48 + 6 + 6 + 6 eigene Kontrollen (§5) verhalten sich
sämtlich wie erwartet. Keine fatalen, keine ernsten Befunde; sechs kleine Befunde/Hinweise (§3), drei davon als Auflagen.

## 1. Geprüfter Stand

- `diff -rq code_live2 cg/code`: genau die 10 Dateien des Patches (`cg_cert.py`, `tbnb_cg.py` neu; `tbnb.py`,
  `run_classprofile.py`, `tbnb_certify.py`, `verify_classprofile.py`, `verify_classprofile_batch.py`, drei Shell-Skripte).
  `verify_box.js` byteidentisch zu `code_live2` (`cmp`).
- `runs/tbnb_cg_v1.py` (SHA 200e5cd4…, Stand der Tests (b)/(d)-N1) vs. `code/tbnb_cg.py` (SHA 1f693a4e…): nur `CG_GAP_MIN`
  (Standard 0 = identisches Verhalten) – wie in RESULT §3 angegeben.
- Basis-Zertifikat: SHA 280af3d4… nachgerechnet; 2620 Punktorbits (2594 der Größe 8, 26 der Größe 4; alle Basis-Punkt-
  gewichte 0), 889 Schwellenorbits, 20 856 paarweise verschiedene Sites, Schwellen referenzieren nur Site-Indizes
  ≤ 20 855 (Basis-Sites); LD = 46 130 000 000, D = 10¹⁰.

## 2. Semantik: warum Zusatz-Punktorbits gültig sind (BEWIESEN)

- Budget (FRAMEWORK §2/§7, Kleddamag METHOD): Der Kern ist abgeschlossen und liegt **strikt** im Elternquadrat; Eltern-
  quadrate haben disjunktes Inneres ⇒ die abgeschlossenen Kerne verschiedener Quadrate sind disjunkt ⇒ jede physische
  Site liegt in höchstens einem Kern ⇒ Punktladung ≤ Σ_Sites Gewicht = Σ_Orbits w·|Bahn|. Das gilt für **jede** Lage
  der Sites, auch auf dem Containerrand (dort nie eingefangen, kostet nur Budget) und auf Symmetrieachsen (Bahn kleiner
  als 8; Budget zählt die verschiedenen Bilder).
- Vollständige D4-Bahnen mit einem Gewicht sind bei gebundenen Gewichten **notwendig**: Die Klassenaussage „irgendein
  D4-Bild liegt im Repräsentantenstück“ überträgt Γ_k = min über das Stück nur dann auf jedes Quadrat der Klasse, wenn
  die Ladungsfunktion D4-invariant ist. Ein unvollständiger Orbit (oder verschiedene Gewichte auf Bildern derselben Bahn)
  bräche die Invarianz. Das Format lässt beides nicht zu: Das Zertifikat trägt je Orbit nur einen Repräsentanten
  [X, Y, w], beide Prüfer erzeugen die volle Bahn selbst (`_d4`/`expand` bzw. JS-Map), und dieselbe Bahn zweimal
  (mit anderem Gewicht) scheitert an der Site-Eindeutigkeit (`expand`: „duplicate point“, JS: „distinct physical sites“).
- Kernrand: Die Sweeps (Python `geometry_box`, JS) minimieren über offene Zellen des Arrangements; auf Zellrändern ist
  die abgeschlossene Einfangmenge eine Obermenge, die Regeln sind monoton ⇒ die Zellminima sind untere Schranken auch
  auf den Rändern (Kleddamag PROOF). Ein Site exakt auf dem Kernrand wird gezählt (abgeschlossener Kern) – konsistent
  mit dem Budgetargument (abgeschlossene Kerne disjunkt). Beide Implementierungen zeigen genau dieses Verhalten (§5.2).
- Skalierung: Sites nativ (ganzzahlig auf 1/D), Klassenboxen T-Einheiten × A = LNAT/T exakt rational; das Budget hängt
  nicht von Positionen ab. Die einzige Rundung (Kandidaten → Gitter 1/D, Gewichte → ⌊w·10⁹⌋) liegt vor dem Export;
  Zertifikat und exakte Prüfung rechnen mit genau diesen ganzen Zahlen.

## 3. Befunde nach Schwere

**Fatal:** keine. **Ernst:** keine.

**Klein (K1–K3 = Auflagen, K4–K6 Hinweise):**

- **K1 – `tbnb_certify.py --verify` vertraut vorhandenen `cert/*_verify.json`** (nur SHA-Abgleich des Zertifikats,
  keine Neuberechnung; ebenso `_js_out.json`). Beleg P3: `status` in der Datei auf FAIL editiert → Report INCOMPLETE
  in 3 s; `surplus` auf 1 editiert → Report „PASS, surplus 1“. Nicht CG-spezifisch (Cache-Design seit S1), aber für
  jede Abnahme relevant. *Auflage:* Abnahme-Zertifizierung nur in frischem `cert/` (oder `*_verify.json`/`*_js_out.json`
  vorher löschen) bzw. `--fresh`-Schalter nachrüsten.
- **K2 – der alte `tbnb_certify.py` (code_live2) lehnt CG-Läufe nicht ab, sondern exportiert stillschweigend ein
  Basis-Zertifikat** aus `w[:3509]` (Zusatz-Orbits verworfen). Beleg P2: 2620 Punktorbits, kein `extra_point_orbits`,
  Budget 10 955 582 856, exakt FAIL (−4 732 608 882) → INCOMPLETE. Kein falsches PASS (das Basis-Zertifikat wäre, falls
  es je bestünde, ein gültiger Beweis), aber UEBERNAHME §4 „alte Prüfer lehnen ab“ gilt nur für
  `verify_classprofile(.py/_batch)` (AssertionError, rc 1), nicht für `tbnb_certify.py`. *Auflage:* Zertifizierung
  ausschließlich mit gepatchtem Code (steht in UEBERNAHME), und Server/JS-Offload entsprechend umstellen; gemischte
  Versionen erzeugen Fehl-FAILs, keine Fehl-PASSes.
- **K3 – Bindung der `.cg.json` nur an die Gewichte, nicht an den Knoten.** Beleg B11 (Meta `node`/`M`/`width`
  beliebig änderbar, akzeptiert), P1 (konsistentes Paar `lib/r.npy`+`r.cg.json` von f10c3 `r.0.7.7` in den f11c3-Lauf
  kopiert: Export läuft, exakt **PASS**, Überschuss 13 513 006), P6 (f11c3-Bibliothek als `excluded_lib` des
  f10c3-Knotens: exakt FAIL −666 600 149). Das PASS in P1 ist **kein** Fehl-PASS: Das Zertifikat enthält die nachge-
  spielten Klassen des f11c3-Knotens, und der exakte Sweep beweist Σ n_k Γ_k > M für genau diese Klassen – ein Knoten
  ist leer, sobald irgendein gültiges Gewichtssystem ihn ausschließt. *Auflage (Buchhaltung, nicht Gültigkeit):*
  Knoten-Id in den Bindungs-Hash aufnehmen oder im Report vermerken, welche Bibliothek ein Blatt beweist (`lib` steht
  bereits im Report).
- K4 – `verify_box.js` ist selbstbeschreibend: Es akzeptiert strukturell andere, mathematisch gültige Systeme
  (S1/C9: Zusatz-Orbit als 1-aus-1-Schwellenregel getarnt → PASS mit identischem Überschuss 23 600 342; C11c: 2-aus-3
  zu 1-aus-3 mit konsistentem Budget → sweept, FAIL). Die Bindung an Kleddamags Basis ist eine Policy, keine Gültig-
  keitsbedingung; Python erzwingt sie. JS prüft nicht: Basis-Präfix, Knoten-Bindung, T (wie bisher).
- K5 – `cg_cert.check_doc` akzeptiert NaN-Gewichte (nur Hash-Bindung, B13). Unschädlich: der Export bricht mit
  `int(nan)` ab (kein Zertifikat), `lib_eval` liefert „nicht ausgeschlossen“. Kosmetik: `np.isfinite(w).all()`.
- K6 – Paar `.cg.json`/`.npy` wird nacheinander (jeweils atomar) geschrieben; ein Absturz dazwischen hinterlässt ein
  inkonsistentes Paar, das `lib_eval` überspringt und `tbnb_certify` hart ablehnt (Hash). Kein Gültigkeitsrisiko.
- Hinweis (vorbestehend): Die Standalone-Prüfer akzeptieren jedes `target` T (mit A = LNAT/T konsistent); die Pipeline
  fixiert T beim Re-Export. Für CG unverändert.

## 4. Antworten auf die sieben Prüfpunkte

1. **Präfix.** `check_orbits`: `len(point_orbits) == nb + K`, für j < nb Koordinaten und Reihenfolge gleich Basis,
   Gewichte `int ≥ 0`; Schwellenorbits: gleiche Anzahl, dict-Gleichheit bis auf `weight` (Sets, Koeffizienten, Schwelle,
   Masken), Gewicht `int ≥ 0`. Zusatz-Einträge müssen 3-elementige int-Listen sein (A2 Masken-Feld, A5/A6 float,
   A3/A4 K als bool/str, A22 K fehlt → abgelehnt). Schwellenregeln (A1, A15), Masken (A13), Schwellen (A14) lassen
   sich nicht einschleusen; Budget 0/kleiner (A8, A9, A20), negativ (A7) → abgelehnt. `expand` prüft unabhängig noch
   einmal Container, Ganzzahligkeit, Duplikate, Budget (S2b: Überlauf-Wache 2⁵⁰ greift, `budget/overflow`).
2. **Zusatz-Punkte.** Volle Bahn wird vom Prüfer erzeugt (Notwendigkeit §2); Container `0 ≤ X, Y ≤ LD` (A17/A18/C7
   außerhalb → abgelehnt; A16/S3 Ecke (0,0) gültig, Budget +4·5, Überschuss −20, PASS in Python **und** JS); Site-
   Eindeutigkeit gegen Basis und Zusatz auch über nicht-kanonische Bilder (A10/C4 Spiegelbild, A11/C5 vertauschtes
   Basis-Bild, B4 andere Repräsentation in der `.cg.json` → abgelehnt); Rand/Symmetrie: Bahnen der Größe 1 und 4
   werden im Budget je verschiedenes Bild gezählt und im Sweep einmal (A19/S4 Zentrum +9, C_centre, E_diag, D_corner,
   §5.2), falsche Bildzahl im Budget (A20/C8) → abgelehnt. Skalierung nativ ↔ T konsistent (P4: Repräsentanten,
   ⌊w·10⁹⌋, Basisgewichte aus `w[:3509]`; `scaled_system` und `ext_system` skalieren identisch x_T = X·T/(D·LNAT)).
3. **Budget.** Dreifach neu berechnet (`check_orbits`, `expand`, JS) und mit `budget_units` verglichen; ein zu kleines
   M ist unmöglich (A8/A9/A20, C2/C3/C8/C11b). Ein zu großes M (S2: Gewicht 10¹⁴) führt zu FAIL in beiden Prüfern mit
   identischem Überschuss −799 999 255 907 922.
4. **Minima.** Zusatz-Sites laufen durch dieselbe Punktliste wie Basis-Sites (`geometry_box`/`_fast`, JS `pts`);
   Kernkonvention identisch. Synthetische Einzelintervall-Zertifikate (§5.2): Site exakt auf dem abgeschlossenen
   Kernrand → Γ = w (Python, Python `EXACT_FAST=0` = Kleddamags Originalgeometrie, JS), eine Gittereinheit 1/(2·10¹⁰)
   darüber hinaus → Γ = 0 (alle drei). Realzertifikate: Python-/JS-Minima identisch (S2, S3; RESULT: drei js_match).
5. **Bindung.** S1: `tbnb_certify` exportiert jedes Blatt neu aus nachgespielten Klassen (Replay-Assertions) +
   `lib/<lib>.npy` + `lib/<lib>.cg.json` und vergleicht byteweise (P4 konsistent; P5: `cg`-Feld entbehrlich, K kommt
   aus der Datei). `.cg.json` ↔ Gewichte über `weights_sha256` und `binding_sha256` (RESULT L1a–L1j; eigene B1–B12:
   rotierte/duplizierte/float-Bilder, n_extra, nbase, Vektorlänge, Nenner, Format → abgelehnt). Knotenaustausch: K3 –
   möglich, aber gültig, weil das Zertifikat die Klassen des geprüften Knotens trägt. Regression: gepatchte Prüfer auf
   altem Zertifikat `X_f10_c4_d63…` byteidentische Ausgabe bis auf `seconds` (eigener diff; cg-impl: zwei Zertifikate);
   alter `verify_classprofile.py` → AssertionError rc 1; alter `tbnb_certify.py` → K2.
6. **JS.** Unverändert; prüft selbst: Container/Ganzzahl (`orbit`), Site-Eindeutigkeit, Budget-Neuberechnung inkl.
   Regelbudgets, Vollständigkeit der D4-Regelorbits, paarweise schneidende Masken (C10 → `valid intersecting rule`),
   sortierte positive Koeffizienten, k ≤ Σa, Überlaufschranke 2⁵⁰, Kette/strikter Kern/Hülle, exakten BigInt-Sweep.
   Prüft nicht: Basis-Präfix, Knotenbindung, T (K4). Kombination ausreichend: JS allein beweist die Gültigkeit der
   Zertifikatsaussage, Python allein ebenfalls und zusätzlich Policy + S1-Bindung an den Knoten.
7. **Eigene Negativkontrollen:** §5, 66 Kontrollen, alle wie erwartet (C11 mit Gewicht-0-Regel war als Kontrolle schwach und wurde als C11b/C11c wiederholt).

## 5. Eigene Kontrollen (alle Ergebnisse in `runs/*.json`, Skripte `rv_*.py`)

### 5.1 Format (`rv_fuzz.py`, `runs/fuzz.json`; 48 Kontrollen, keine Sweeps außer C9/C11/C11c)

| Ebene | Kontrollen | Ergebnis |
|---|---|---|
| A `check_orbits` (Zertifikat) | A1–A22: Schwellen-Tarnung, Masken-Feld, K als bool/str, float-Koordinate/-Gewicht, Gewicht −5, Budget −1 / je Orbit statt je Bild / 8 statt 1 Bild, Duplikat über Spiegelbild / vertauschtes Basis-Bild, Basis-Orbit verschoben, Masken gekürzt, Schwelle gesenkt, Sets umgebogen, Site außerhalb (−1,0)/(LD+1,LD), Längen | 19 abgelehnt; A16 Ecke (0,0), A19 Zentrum (Bahn 1) korrekt akzeptiert |
| B `check_doc` (`.cg.json`) | B1–B13: rotiert, Bild doppelt, floats, andere Repräsentation, n_extra, nbase, Vektorlänge, Nenner, außerhalb, Format | 10 abgelehnt; B9 Ecke akzeptiert (gültig), B11 Meta unbunden (K3), B13 NaN (K5) |
| C `verify_box.js` strukturell | C1–C8, C10, C11b (Gewicht −5, Budget −1, Budget je Orbit, Duplikate, Masken gekürzt, (−1,0), Zentrum 8 Bilder, disjunkte Masken, 2-aus-3→1-aus-3 ohne Budgetanpassung) | alle `Error` vor dem Sweep (0,4–1,3 s) |
| C mit Sweep | C9 (Basis-1-aus-1-Orbit mit Gewicht 0 umgebogen), C11 (Regel mit Gewicht 0), C11c (1-aus-3 mit Budget) | PASS/PASS identischer Überschuss (Ladung unverändert), FAIL −865 077 286 – alle mathematisch korrekt, Python lehnt strukturell ab |

### 5.2 Kernrand/Symmetrie/Rand, synthetisch (`rv_boundary.py`, `runs/boundary.json`; Python + JS, je < 10 s)

Ein Intervall [0, 1/6000] (t = 1/12000, C = 143 999 999, S = 24 000, R = 144 000 001, scale = 2·10¹⁰,
half = 1 420 504 855 848 616 986), Basisgewichte 0, ein Zusatz-Orbit w = 10⁹, Profil [1], Box 10⁻⁴ nativ.

| Fall | Site (nativ) | erwartet Γ / Budget | Python | Python EXACT_FAST=0 | JS |
|---|---|---|---|---|---|
| A_edge: rechte obere Boxecke exakt auf u_s + half (C·xs1 + S·ys1 = u_s + half) | (0,46; 1,60) | 10⁹ / 8·10⁹ | 10⁹ / 8·10⁹ | 10⁹ | 10⁹ / 8·10⁹ |
| A_inside: Box um 1 Einheit verkleinert | dito | 10⁹ | 10⁹ | – | 10⁹ |
| B_beyond: Box um 1 Einheit (5·10⁻¹¹ nativ) über den Rand | dito | 0 | 0 | 0 | 0 |
| C_centre: Containermitte, Bahn 1 | (LD/2, LD/2) | 10⁹ / 10⁹ | ✓ | – | ✓ |
| D_corner: Ecke (0,0), Bahn 4, Box in der Mitte | (0, 0) | 0 / 4·10⁹ | ✓ | – | ✓ |
| E_diag: Diagonale X = Y, Bahn 4 | (0,46; 0,46) | 10⁹ / 4·10⁹ | ✓ | – | ✓ |

→ Abgeschlossener Kern in beiden Implementierungen, Budget = Gewicht × Zahl der verschiedenen Bilder, Sweep zählt jede
Site einmal (VERIFIZIERT-EXAKT, zwei Implementierungen + Kleddamags Originalpfad).

### 5.3 Semantik am Realzertifikat f11c3 `r.0.6.8` (`rv_semantic.py`, `runs/semantic.json`; PASS-Basis Überschuss 23 600 342)

| # | Manipulation | Python | JS |
|---|---|---|---|
| S1 | schwerster Zusatz-Orbit als 1-aus-1-Schwellenorbit getarnt (Ladung/Budget identisch) | abgelehnt (Struktur) | PASS, 23 600 342 (K4) |
| S2 | Gewicht 10¹⁴, Budget konsistent | FAIL −799 999 255 907 922 | FAIL, identisch |
| S2b | Gewicht 2·10¹⁴ (Σ|Atome| ≥ 2⁵⁰) | abgelehnt `budget/overflow` | abgelehnt `safe integer bound` |
| S3 | Site Ecke (0,0), w = 5, Budget +20 | PASS 23 600 322 | PASS 23 600 322 |
| S4 | Site Zentrum, w = 9, Budget +9 | PASS 23 600 333 | – |
| S5 | Zusatzgewicht +1, schwerstes Basis-Schwellengewicht −1, Budget gleich (gültige Umgewichtung) | PASS 23 600 344 (Γ₂ −1, Γ₃ +1) | – |

### 5.4 Pipeline (`rv_pipeline.py`, `runs/pipeline.json`; `tbnb_certify.py RUNDIR --verify` auf Kopien)

| # | Kontrolle | Ergebnis |
|---|---|---|
| P1 | Paar `r.npy`+`r.cg.json` von f10c3 `r.0.7.7` in f11c3-Lauf | Export ok, exakt PASS 13 513 006 (gültig, K3) |
| P2 | alter `tbnb_certify.py` (code_live2) auf CG-Lauf | Basis-Zertifikat (2620 Orbits), FAIL −4 732 608 882, INCOMPLETE (K2) |
| P3 | `leaf_r_verify.json` editiert (FAIL; PASS/surplus 1) | Report übernimmt ohne Neuberechnung (K1) |
| P4 | Export-Konsistenz (Repräsentanten, ⌊w·10⁹⌋, Basisgewichte, Bindungs-Hash) | alles konsistent |
| P5 | Ergebnisfeld `cg` entfernt | PASS 23 600 342 (K aus Datei) |
| P6 | f11c3-CG-Bibliothek als `excluded_lib` des f10c3-Knotens | exakt FAIL −666 600 149, INCOMPLETE |

## 6. Bewertung der cg-impl-Tests

RESULT (a)–(g) sind plausibel und durch meine Kontrollen gestützt; die Evidenzstufen sind korrekt gesetzt (LP-Aussagen
NUMERISCH, Blätter VERIFIZIERT-EXAKT). Die 21 Negativkontrollen decken die Hash-Bindung gut ab; sie enthielten keine
Kontrollen zu Symmetrie-Bahnen, Kernrand, Schwellen-Tarnung, Überlaufwache, Knotenaustausch und alter `tbnb_certify` –
diese sind hiermit ergänzt (alle unauffällig bzw. K2/K3). Die JS-Laufzeiten lagen bei mir unter Last bei 320–420 s statt
216 s (irrelevant für die Gültigkeit).

## 7. Auflagen (für „accept“)

1. K1: Abnahme-Zertifizierung nur in frischem `cert/` (oder Cache-Dateien löschen / `--fresh`); im Abnahmeprotokoll
   die SHA-256 der Zertifikate und der `_verify.json`/`_js_out.json` festhalten (Report tut das bereits für Zertifikate).
2. K2: Alle Zertifizierungs- und JS-Offload-Pfade (Server) auf den gepatchten Code umstellen, bevor CG-Familien laufen;
   in UEBERNAHME §4 den Satz „alte Prüfer lehnen ab“ auf `verify_classprofile(.py/_batch)` einschränken.
3. K3: Knoten-Id in `binding_sha256` (oder ein `node`-Abgleich in `cg_extra`) für die Buchhaltung; keine Gültigkeitsfrage.

Empfehlungen ohne Auflagencharakter: K5 (`isfinite`), Stichprobe CG-Blätter weiterhin Python **und** JS (unabhängige
Implementierungen, beide selbstständig beweiskräftig für die Zertifikatsaussage).

## 8. Dateien und Befehle

- `code/` (Kopie von `F/cg/code`), `env.sh`, `rv_fuzz.py`, `rv_c11b.py`, `rv_boundary.py`, `rv_semantic.py`,
  `rv_pipeline.py`; Ergebnisse `runs/fuzz.json`, `runs/boundary.json` (+ `runs/boundary/*_cert.json`),
  `runs/semantic.json` (+ `runs/semantic/*`), `runs/pipeline.json` (+ `runs/pipeline/P*/`), Logs `runs/*.log`.
- Ausführen: `source env.sh; cd code; nice -n 19 $PY ../rv_<name>.py` (Reihenfolge beliebig, je ein Prozess).
- Aufwand: fuzz 499 s, boundary 35 s, pipeline ≈ 405 s, semantic ≈ 1290 s, C11b 271 s CPU ⇒ ≈ 0,7 CPU-h.
