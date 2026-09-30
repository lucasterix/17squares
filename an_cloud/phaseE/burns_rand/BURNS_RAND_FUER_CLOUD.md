# Burns-Rand für die Cloud (e3-burns-rim, 30.09.2026)

Verzeichnis: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e3-burns-rim`.
- Kein ALERT: Jede gefundene Konfiguration hat L > T. Die kleinste ist der Schatten selbst (T + 0,00212).
- CPU: rund 3,3 CPU-h, alles mit nice 15.

## 0. Gate

`E3: delta-family extent = min L = Schatten (T+0,0021182 f10_c4 / T+0,0023413 f11_c3); Rotationsband des gekippten Blocks
L−T ≈ 0,0021+0,0008·|φ| (f10_c4, φ<0, bis −4° exakt: T+0,0052) bzw. 0,0023+0,002·|φ| (f11_c3, bis −3°: T+0,0082), φ>0
steil (~0,01/°); Gleiten {1,2,13} (+0,08; −0,065), 12 (−0,071…+0,032), 16 (dy −0,14), Rassler 6 (dy −0,09; −1…+4,6°) schon
nahe L des Schattens; bis 2^4 = 16 Vorzeichen-Zwillinge je Ast + gespiegelte Kopien in den Blatt-Überlebenden,
f10_c4 r.0.4 complete? NEIN — nodes/CPU: 216 LP-Geschwister, 2 neu geschlossen, 214 offen; ≈ 0,5 CPU-h in diesem Ast,
f11_c3 r.1/r.2 complete? NEIN — r.1: 118 LP-Geschwister, 3 geschlossen, 115 offen, ≈ 2,6 CPU-h (inkl. LP-Probe und
abgebrochener Tiefentests); r.2 nicht gerechnet (Spiegelbild, 118 LP-Geschwister),
leaves exact = 5 neue Geschwister-Blätter (check_tg10 v1.1 exit 0); Zertifizierer-Replay f11_c3 4/4, f10_c4 6/6 True,
NCs = 80/80 Konfigurationsprüfer, 't'-Stücke 1 POS + 6/6 NEG, Zertifizierer-Pfad 4/4,
remaining = 447 LP-Geschwister (115 r.1 + 118 r.2 + 214 f10_c4; davon mindestens 26 mit dem Schatten selbst); mit dem
heutigen Schnittmuster konvergiert die Verfeinerung nicht (§6).`

## 1. Hauptbefund: Die Geschwister von d1 sind NICHT familienfrei (Korrektur)

**Zensus** (`code/e3_minL.py`). Für jedes LP-Geschwister wird ein möglichst kleines L gesucht: nearpack mit dem Schatten als
Start, L-Leiter, Abstieg, Basin-Hopping, 4 s je Knoten, zusammen 673 CPU-s.
- Jede Konfiguration mit `exact_ok` ist eine exakte obere Schranke für das Minimum des Knotens.
- „Nichts darunter“ ist nur FLOAT.

| L* − T | < 0,0025 | < 0,005 | < 0,01 | < 0,03 | < 0,1 | ≥ 0,1 | keine |
|---|---:|---:|---:|---:|---:|---:|---:|
| f11_c3 r.1 (118) | **7** | 12 | 19 | 27 | 30 | 21 | 2 |
| f10_c4 r.0.4 (216) | **19** | 50 | 26 | 59 | 45 | 17 | 0 |

- 7 bzw. 19 Geschwister enthalten den Schatten selbst (bis auf Gleiter), auch in Tiefe 2 und 3:
  r.1.0.0/1/3/4, r.0.4.0.0, r.0.4.0.2, r.0.4.0.1.{0,1,3,4}.
- **Unabhängig exakt geprüft** mit `code/e3_verify_conf.py` (eigener D4-Code, Trennachsen, perfekte Zuordnung auf die
  Klassenplätze, nur Fraction; kein Import von nearpack, tbnb oder tg10):
  - 65/65 bzw. 154/154 Konfigurationen mit L* − T < 0,03 liegen im jeweiligen gebundenen Knoten und sind Packungen, exit 0;
  - dazu 24/24 Bandkonfigurationen und 1 Spiegelkopie (§3);
  - Negativkontrollen 80/80 abgelehnt: L verkleinert, Quadrat verschoben, falscher Knoten, falsche Klassenzahlen.

**Ursachen.**
1. **Vorzeichen-Zwillinge.**
   - Ein achsenparalleles Wandquadrat hat in der Mid-Klasse zwei kanonische Bilder: x (für θ ≥ 0) und T − x (für θ ≤ 0).
   - Ein x-Schnitt dazwischen teilt die Familie nach dem Vorzeichen von θ. Beide Hälften enthalten θ = 0, also den Schatten.
   - Betroffen sind f11_c3 {9, 11, 14, 15} und f10_c4 {11, 12, 15, 16}: bis zu 16 Familienkopien je Ast.
   - Eine Halbierung des Streifens ist ungültig, weil die Spiegelung das Vorzeichen der kanonischen Neigung umkehrt.
2. **Gleiten mehrerer Quadrate.** In f10_c4 verschieben sich {1, 2, 13} um (+0,08; −0,065) ohne L-Anstieg; d1s
   Einzelquadrat-Irrfahrt hat das nicht gesehen.
3. **Rotationsband** (§2). Die ±1°-Winkelfenster von d1 schneiden das Band. In den 't'-Randgeschwistern liegt das Mitglied
   an der **Ecke**: alle gekippten Quadrate stehen an der Fensterkante.

## 2. δ-Familie: Lage und Ausdehnung (FLOAT; alle Konfigurationen exakt geprüft)

**Minimum.** Der Schatten selbst (fa-nearpack, exakt): T + 0,0021182 (f10_c4) bzw. T + 0,0023413 (f11_c3).
Die Randminima der Geschwister verteilen sich stetig von T + 0,0024 bis T + 0,03 (§1).

**Rotationsband** (`code/e3_band.py`). Quadrat 5 wird um φ gedreht (Kettenstufe genau), der Rest ist frei (±0,25; ±10°).
Die Tabelle zeigt L(φ) − T. Werte in Klammern sind nicht exakt bestätigt; der Stern markiert ein Nebenminimum.

| φ [°] | −8 | −6 | −4 | −3 | −2 | −1 | −0,5 | 0 | +0,5 | +1 | +2 | +3 | +4 | +6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f11_c3 | – | – | 0,0159* | 0,0082 | 0,0095 | 0,0054 | 0,0034 | 0,0023 | 0,0053 | 0,0103 | 0,0199 | 0,0300 | 0,0402 | 0,0605 |
| f10_c4 | (0,0085) | (0,0072) | 0,0052 | 0,0042 | 0,0034 | 0,0027 | 0,0028 | 0,0021 | 0,0070 | 0,0118 | 0,0219 | 0,0316 | 0,0418 | 0,0621 |

**Ausdehnung im Zensus** (Abweichung vom Schatten, alle Mitglieder mit L − T ≤ δ):

| δ | f11_c3 r.1 | f10_c4 r.0.4 |
|---|---|---|
| ≤ 0,0025 | nur der Schatten (7×) | 1, 2: dx ≤ +0,079, dy ≥ −0,065; 13: dx +0,081, dy ±0,055, dθ −3,5…+0,7; 12: −0,071…+0,032; 9: ±0,035; 6: dy −0,092, dθ −1…+4,6 |
| ≤ 0,005 | Block dθ −1,01…0; 8, 10: ±0,02 | Block dθ −1,1…+1,0 |
| ≤ 0,01 | Block dθ −3,5…+1,0; 16: dy −0,14; 10/11: ±0,05 | Block dθ −3,5…+1,0; 14: dθ bis +5,8 |
| ≤ 0,03 | Block dθ −5,2…+2,4; 13: ±5° | Block dθ −5,4…+2,3; 13: bis −10° |

## 3. Blätter: was d1s Randgeschwister blockierte, und was jetzt schließt

**Gate-Fehler bei d1**, behoben:
- `max_surv = 64` im Klassifikator führte zum Überlauf. Neu: 3000.
- `maxfree = 2` warf das lokalisierte Mid-Paar aus der Kette.

**Gleiter nicht aus der Kette werfen** (`E3_NOSKIP=1`).
- Ohne hugR passen die 16 übrigen Quadrate relaxiert bei Seite T, die Kette kann dann nicht schließen.
- Mit allen Klassen in der Kette lokalisiert der Stückbaum im Blatt die große Klasse. Er teilt jetzt auch Winkel
  (`code/e3tg.py`: 't', ganzzahliger Kettenindex).
- Der Prüfer `code/check_tg10.py` v1.1 ändert nur `walk()`: 't' wird angenommen. Jedes Stück braucht weiterhin
  contain + chain mit exit 0.

**Produzentenfehler, vom Prüfer gefunden.**
- Das sym0-Fenster einer k0 = 0-Klasse mit breiter Kette war > 3/2 rad; check_chain meldete „B0 angle range too long“.
- Behoben in `code/tg10.py`: sym0 ist dann unzulässig, es folgt plain bzw. ein Stück (`deliver/tg10_sym0_fix.patch`).

**Neu geschlossen und exakt geprüft** (check_tg10 v1.1 exit 0 je Blatt):

| Ast | Geschwister | Überlebende | Stücke | CPU Produzent + Prüfer |
|---|---|---:|---:|---|
| f11_c3 r.1 | d86 (Mitglied T+0,00302), mit skip | 120 | 120 | 41 + 106 s |
| f11_c3 r.1 | d85 (Mitglied T+0,00396, Ecke), NOSKIP | 120 | 128 | 119 + 103 s |
| f11_c3 r.1 | …1.0.0.0.0.0.0, NOSKIP | 300 | 325 | 355 + 293 s |
| f10_c4 r.0.4 | Rand (12 Überlebende), mit skip | 12 | 12 | 4 + 9 s |
| f10_c4 r.0.4 | Rand (70 Überlebende), NOSKIP | 70 | 257 Ketten | 229 + 89 s |

**Nicht geschlossen.**
- f11_c3: 5 von 8 gate-fähigen Randgeschwistern und 1 Zwischenknoten.
- f10_c4: 1 NOSKIP-Versuch (Budget 60 Stücke); 26 gate-fähige nur mit skip und depth 0 versucht.

**Korrektur zur eigenen Zwischenmeldung: Die „Schein-Überlebenden“ sind echt.** Der Überlebende, an dem die Kette bei
4,641229975999 stehen bleibt, ist eine **gespiegelte Kopie der Familie**.
- Seine Ecken liegen bei BL/TR/TL statt BL/BR/TL.
- Richtig vorzeichenbehaftet gerechnet enthält er eine Konfiguration mit L = T + 0,00393 (nearpack exakt; unabhängiger
  Prüfer PASS gegen den gebundenen Knoten; `runs/conf_mirror_surv5.jsonl`).
- Die frühere FLOAT-Aussage „nichts unter 5,15“ ist WIDERLEGT: Sie ignorierte die Vorzeichenmenge.
- Auf ±0,05 / ±0,5° um dieses Mitglied beschnitten schließt **eine** Kette, in allen 8 D4-Bildern (Schranken 4,6756 … 4,6944).
- Die mitgliedsgeführte Beschneidung im Stückbaum (`E3_AUTO`) war nach 28,5 CPU-min und ≥ 135 geschlossenen Stücken
  noch nicht fertig und wurde abgebrochen.
- Jede Familienkopie unter den Überlebenden kostet so ≳ 30 CPU-min.

**Kapazität** (FLOAT, `code/e3_cap.py`). Boxen zentriert auf ein Mitglied, ±0,05 in der Lage, ±a im Winkel für alle Quadrate:
- a = 0,5°: 8/8 geschlossen;
- a = 1°: 5/8;
- a = 2°: 4/8.

## 4. LP-Probe (FLOAT)

- Knoten: tiefstes FERNES Geschwister von f11_c3 r.1 (Tiefe 47, L* − T = 0,235), mit tbnb.evaluate (chainfix v2).
- Ergebnis: split, M = 2,9999999985 bei need = 3.
- Aufwand: 1407 CPU-s für eine einzige Auswertung.

## 5. Zertifizierer und Negativkontrollen (VERIFIZIERT-EXAKT)

**Zertifizierer.** Aufbau mit `code/mkrun3.py` (d1s mkrun2 plus Geschwister-Blätter), Prüfung mit
`tbnb_certify.py --verify --partial` (sbx = chainfix v2 + d1-Patch, TG10_HOME = code/ mit v1.1):
- `e2e/e3_f11c3r1`: 86 Schnitte exakt nachgespielt; g10-Blätter 4/4 True (Familie + 3 Geschwister);
  offen: 128 Geschwister + r.0 + r.2; exit 0; 565 CPU-s.
- `e2e/e3_f10c4`: 174 Schnitte; g10-Blätter 6/6 True (4 Familie + 2 Geschwister); 255 offen; exit 0; 334 CPU-s.

**Negativkontrollen.**
- Prüfer für 't'-Stücke (`code/e3_nc_tsplit.py`, an einem echten 't'-Zertifikat): POS PASS; 6/6 abgelehnt
  (Schnitt = k0, Schnitt = k1, Schnitt als Text, unbekannte Dimension, nur ein Kind, fremde Kette).
- Zertifizierer-Pfad `tg10_ext.verify_leaf` (`code/e3_nc_cert.py`): 4/4 abgelehnt (Hash, Bindung, target ≠ U_hi, Ketten-SHA).
- Konfigurationsprüfer: 80/80 abgelehnt.

## 6. Kosten und Projektion

**Nicht-Konvergenz des heutigen Schnittmusters (gemessen, FLOAT).**
- Der CDR-Baum im Zwilling r.1.0.0 (d1-Parameter, zentriert auf sein Mitglied; 79 Schnitte, 1 Blatt) hat 128 Untergeschwister.
- Verteilung: leer 13; < 0,0025: 2; < 0,005: 12; < 0,01: 16; < 0,03: 29; < 0,1: 32; ≥ 0,1: 21; keine 3.
- Das ist praktisch die Verteilung der ersten Ebene. Jeder nahe Knoten erzeugt rund 60 neue nahe oder mittlere Knoten,
  darunter wieder 2 Zwillinge.
- Das LP schließt keinen davon (§4 und d1).

**Hüllenbaum** (`code/e3_hulltree.py`). Die Familienfenster umfassen die beobachtete δ ≤ 0,01-Hülle.
- Nahe Geschwister ohne Zwillinge: 31 → 14.
- Mittlere (0,01–0,03): 27 → 45.
- Zwillinge unverändert: 7.
- Die Ränder wandern also nur nach oben.

**Projektion** (VERMUTUNG, grob):
- Heutiges Muster (d1-Baum, Einzelschnitte, gebundene Zwillinge): konvergiert nicht; keine endliche Schätzung.
- Umbau auf Kachelung der δ ≤ 0,03-Hülle mit Blättern, vorzeichenfreien Zwillingen und Spiegelkopien im Blatt:
  - f11_c3: etwa 20 Kacheln × 16 Zwillinge × 0,5–1 CPU-h ≈ 160–320 CPU-h je Ast;
  - f10_c4: etwa 100 Kacheln × 16 × 0,5–1 ≈ 800–1600 CPU-h;
  - mit Vorzeichenmengen ÷ 16, also 10–100 CPU-h je Ast;
  - dazu die Ränder ≥ T + 0,03, deren Kosten unbekannt sind (LP entartet in der Probe).

## 7. Empfehlungen

1. **Blatt-Gate.** Keine lokalisierte Klasse aus der Kette werfen; `E3_NOSKIP` + x/y/t-Stücke; `max_surv ≥ 3000`.
   Dazu check_tg10 v1.1 und die sym0-Korrektur (`deliver/*.patch`, `deliver/e3_bundle/`).
2. **Vorzeichen-Zwillinge vor dem Lokalisieren beseitigen.** Gebundene Klassen bekommen eine Vorzeichenmenge
   (signierte kanonische Neigung) für k0 = 0. Alternativ geht der Burns-Bereich wie E1 früh an den ungebundenen B&B
   (bnb2 + g10); dort werden Zwillinge zu Vorzeichenmengen [−1, 1].
3. **Familie kacheln statt Mitglieder herauszuschneiden.**
   - Blätter über der δ-Hülle: Band f11_c3 −3,5…+1°, f10_c4 −8…+0,5°; Gleiten wie in §2.
   - Die Ränder an Stellen legen, an denen L − T ≥ 0,01 ist.
4. **Gespiegelte Kopien im Blatt.** Die Überlebenden eines Burns-Blatts enthalten die Familie mehrfach, z. B. gespiegelt.
   Jede Kopie braucht zentrierte Stücke (±0,05; ±0,5°). Die Beschneidung sollte **alle** Koordinaten auf einmal auf das
   Mitglied setzen: Die voll beschnittene Box schließt in einer Kette; die sequentielle Beschneidung ist zu teuer.
5. Das LP im Burns-Ast nicht einplanen.

## 8. Dateien

- **Code** (`code/`):
  - Zensus und Prüfung: `e3_minL.py`, `e3_verify_conf.py`, `e3_conf_export.py`;
  - Familie: `e3_band.py`, `e3_cap.py`, `e3_cdr.py`, `e3_hulltree.py`;
  - Blätter: `e3tg.py` (Stücke, geführte Stücke, Mitgliedssuche), `e3_leaf.py`, `e3_batch.py`, `e3_refute.py` (Versuch);
  - Prüfer und Zertifizierung: `check_tg10.py` (v1.1), `tg10.py` (sym0-Korrektur), `mkrun3.py`;
  - Negativkontrollen: `e3_nc_tsplit.py`, `e3_nc_cert.py`.
- **Läufe** (`runs/`):
  - Zensus und Prüfung: `minL_*.jsonl`, `conf_*.jsonl`, `verify_*.log`;
  - Band und Kapazität: `band_*.jsonl`, `cap_*.jsonl`;
  - Blätter: `leaf_r1_d86/`, `leaves/` (`noskip_d85`, `ns_f11c3r1_*`, `ns_f10c4_*`, `f10c4_*`), `batch*_*.jsonl`;
  - LP und Bäume: `lp_far.log`, `cdr_r100.json`, `hulltree_f11c3r1_d01.json`;
  - Negativkontrollen: `nc_tsplit.log`, `nc_cert.log`.
- **e2e:** `e2e/e3_f11c3r1`, `e2e/e3_f10c4` (Zertifizierer-Läufe mit Protokollen).
- **deliver:** diese Notiz, `check_tg10_v1.1.patch`, `tg10_sym0_fix.patch`, `e3_bundle/` (16 Dateien + MANIFEST.sha256).
