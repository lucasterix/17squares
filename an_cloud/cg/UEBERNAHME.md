# Übernahme: knotenweise Spaltengenerierung (CG) mit Punkt-Sites im gebundenen B&B

Stand 30.09.2026, Subagent cg-impl. Patch `F/cg/patch/cg.diff` gegen `F/code_live2/` (chainfix_v2_perf + bugfix1),
gepatchte Dateien in `F/cg/code/`. Testergebnisse: `F/cg/RESULT.md`.

## 1. Was der Patch ändert

| Datei | Änderung |
|---|---|
| `tbnb_cg.py` (neu) | CG-Treiber: Pricing (Überdeckung der fraktionalen Lösung), Rundung auf Kleddamags Gitter 1/D, exakte D4-Bahnen, erweitertes Orbitsystem, LP-Neuaufbau mit allen Zeilen, Runden, `lib/<id>.cg.json` schreiben/lesen, erweitertes System für `lib_eval` |
| `cg_cert.py` (neu) | exaktes Format + Prüfung der CG-Datei (Bindungs-Hashes an die Gewichte, vollständige sortierte D4-Bahnen, Container, keine gemeinsamen Sites) |
| `tbnb.py` | Hook nach der Kettenschleife (nur bei `CG_ROUNDS` ≠ 0); `lib_eval` wertet CG-Bibliotheken mit ihrem erweiterten System aus; Ergebnisfelder `cg`, `cg_M0`, `cg_rounds`, `cg_hist`, `cg_secs`, `cg_cpu`; beim Speichern einer Basis-Bibliothek wird eine veraltete `.cg.json` derselben Id gelöscht |
| `run_classprofile.py` | `export(..., extra=None)`: Zusatz-Punktorbits hinter den Basis-Punktorbits, Feld `extra_point_orbits` |
| `tbnb_certify.py` | `cg_extra`: `.cg.json` exakt gegen die Gewichte prüfen, Blattzertifikat aus nachgespieltem Knoten + Gewichten + Zusatz-Orbits neu exportieren (S1-Vergleich wie bisher) |
| `verify_classprofile.py`, `verify_classprofile_batch.py` | `check_orbits`: Basis = exaktes Präfix (Koordinaten, Reihenfolge), Schwellenorbits = Basis, danach `extra_point_orbits` = K Punktorbits (ganzzahlig, im Container, vollständige D4-Bahn, keine Site doppelt), Budget exakt neu berechnet und mit `budget_units` verglichen; Ausgabe zusätzlich `extra_point_orbits`, `extra_budget_units` (nur bei K > 0; für alte Zertifikate ist die Ausgabe unverändert) |
| `tbnb_mac.sh`, `ws_run.sh`, `tbnb_queue_local.sh` | `lib/*.cg.json` wird mit eingecheckt (Kommentar/Push-Muster); `sync_server.sh` nimmt `lib/` schon ganz |
| `verify_box.js` | **unverändert** (liest Punktorbits selbstbeschreibend) |

## 2. Schalter (Umgebungsvariablen, alle für `tbnb.py`)

| Variable | Standard | Bedeutung |
|---|---|---|
| `CG_ROUNDS` | `0` | Zahl der CG-Runden je Knoten; 0 = aus, `tbnb.evaluate` bitgleich zum Basiscode (Test a) |
| `CG_POINTS` | `300` | neue Punkt-Orbits je Runde (die größten lokalen Überdeckungsmaxima > 1) |
| `CG_GAP` | `0.15` | CG nur bei CG_GAP_MIN ≤ M − need ≤ CG_GAP (M = LP-Wert am Ende der Kettenschleife bzw. nach Nachkonvergenz) |
| `CG_GAP_MIN` | `0` | untere Grenze des Fensters (Auftrag: 0); negativ = auch Knoten mit M knapp unter need, deren Gewichte die float-Prüfung nicht bestehen (`not_excluded`) |
| `CG_TBUDGET` | `1800` | Wandzeit-Grenze (s) je CG-LP-Lauf (auch für die Nachkonvergenz nach frühem Abbruch) |
| `CG_MINDIST` | `0.03` | Fenster der lokalen Maxima im Pricing (T-Einheiten) |
| `CG_LAST_WIDTH_ONLY` | `0` | 1 = CG nur, wenn die Schleife auf der letzten Kette von `TB_WIDTHS` endet (sonst auch nach COARSE_FAR-Ausstieg auf 1/1500) |

Ablauf je Knoten (nur wenn ausgelöst): frühe Teilung (EARLY_SPLIT) → dasselbe LP erst bis zur Konvergenz weiterrechnen; Pricing am konvergierten Dual; LP mit Basis- + allen Zusatz-Orbits neu aufbauen (alle bisherigen Zeilen), `run_capped` mit den Produktionsparametern; Zwischenrunden brechen bei M ≥ need + CG_GAP ab, die letzte Runde bei M ≥ need + EARLY_SPLIT. Ausschluss → `excluded_lp` mit `cg` = K; sonst Teilung mit dem Dual des letzten **konvergierten** LP (Basis oder erweitert); ein nicht konvergiertes CG-LP wird verworfen.

### 2b. Empfehlung (aus den Tests, `F/cg/RESULT.md`)

- **`CG_ROUNDS=1`**. Die erste Runde bringt ΔM ≈ 0,12 (grobe Kette) bzw. ≈ 0,15 (feine Kette), an einem entarteten Knoten 0,05; die zweite Runde brachte an f7_c3 `r.0.9.3` nur noch 0,044 bei 1,5-fachen Kosten (580 statt 383 CPU-s) – `CG_ROUNDS=2` lohnt nicht.
- **`CG_GAP=0.12`** für den Betrieb (Code-Standard bleibt 0,15 wie beauftragt): Lücken bis 0,07 wurden in allen Tests mit einer Runde geschlossen, 0,187 nicht; oberhalb ≈ 0,12 (grob) läuft die Runde meist bis zur Konvergenz und die Knoten teilen trotzdem (verlorene 0,3–0,7 Knotenkosten).
- **`CG_GAP_MIN=-0.01`**: nimmt die entarteten Knoten mit M = need − ε mit (in den f10-Familien 113 der aktuell fein geteilten Knoten, z. B. f10_c4 53 von 314); Test S5 zeigt, dass solche Knoten mit einer Runde schließen. (Abweichung vom Auftragsfenster 0 ≤ M − need, daher nur als Empfehlung, Standard 0.)
- `CG_POINTS=300`, `CG_TBUDGET=1800`, `CG_LAST_WIDTH_ONLY=0` lassen.
- Erwartung (VERMUTUNG, nicht an einem ganzen Baum gemessen): In den f10-Familien liegen fast alle aktuellen feinen Teilungen bei 0 ≤ M − need < 0,05 (f10_c1 1140/1181) – sie sollten mit einer Runde (+0,3–0,7 Knotenkosten) schließen und ihre Kinder samt Teilbäumen entfallen lassen (Beispiel S3: 76 Nachfahren, 2,0 CPU-h im Live-Lauf). Pilot: zuerst eine Familie mit CG fahren, `cg`-Felder in events.jsonl beobachten und früh eine Stichprobe CG-Blätter exakt (Python + JS) zertifizieren.

## 3. Neustart / Übernahme in die Produktion

1. Laufende Familien wie gewohnt sicher stoppen (`restart_mac_families.sh`-Reihenfolge; Server analog).
2. Code übernehmen: in `steps/local` (bzw. `/root/s17/local`) `patch -p1 < F/cg/patch/cg.diff` (Präfixe a/ b/, Selbsttest `tools/make_patch.sh`: auf eine frische Kopie von `code_live2` angewandt ergibt der Patch genau `F/cg/code/`), oder die 10 Dateien aus `F/cg/code/` kopieren. **Alle** Worker einer Familie müssen den gepatchten Code fahren (alter `lib_eval` stürzt an einer CG-Bibliothek mit Formfehler ab → Ergebnis `error`, Knoten wird nach Neustart neu gerechnet; kein Gültigkeitsrisiko, aber Rechenzeit).
3. CG einschalten: `export CG_ROUNDS=1` (optional `CG_GAP`, `CG_POINTS`, `CG_TBUDGET`) in der Umgebung, aus der `tbnb.py` startet, z. B. `CG_ROUNDS=1 NP=3 ./restart_mac_families.sh` (die Variable wird über `tbnb_mac.sh` → `tbnb_queue_local.sh` → `python3 tbnb.py` vererbt) bzw. `export CG_ROUNDS=1` in `server_run.sh` / `ws_run.sh`. Ohne die Variable bleibt alles bitgleich wie bisher.
4. Bestehende `events.jsonl` bleiben gültig; neue Ergebnisse tragen ggf. `cg`, `cg_M0`, `cg_rounds`, `cg_hist`, `cg_secs`, `cg_cpu`. Bereits geteilte Knoten werden nicht neu bewertet (CG wirkt nur auf neu ausgewertete Knoten; wer alte flache Teilungsknoten nachholen will, braucht einen gezielten Prune wie bisher).
5. Push: `lib/*.cg.json` muss mit den Ergebnissen transportiert werden (in `tbnb_mac.sh`/`ws_run.sh` ergänzt; `sync_server.sh` kopiert `lib/` vollständig). Ohne die Datei verweigert `tbnb_certify.py` das Blatt (Negativkontrolle L1h), es entsteht kein falsches Zertifikat.

## 4. Zertifizierung

- Unverändert `python3 tbnb_certify.py RUNDIR --verify [--js]` aus dem Codeverzeichnis, aber mit den **gepatchten** `tbnb_certify.py`, `run_classprofile.py`, `verify_classprofile.py`, `verify_classprofile_batch.py`, `cg_cert.py`. Die alten `verify_classprofile(.py/_batch)` lehnen CG-Zertifikate ab (AssertionError, rc 1). Der alte `tbnb_certify.py` lehnt dagegen **nicht** ab, sondern exportiert stillschweigend ein Basis-Zertifikat aus `w[:3509]` → exakt FAIL, Report INCOMPLETE (Review rv-cg K2, Beleg P2). Kein falsches PASS, aber Fehl-FAILs; deshalb alle Zertifizierungs- und JS-Offload-Pfade (Mac, Server, Workstation, Cloud-Abnahme) auf den gepatchten Stand. Für alte Zertifikate liefern die neuen Prüfer byteweise dieselbe Ausgabe (bis auf `seconds`).
- **Abnahme nur frisch (Review rv-cg K1):** `--verify` übernimmt vorhandene `cert/*_verify.json` und `*_js_out.json` nach bloßem SHA-Abgleich des Zertifikats, ohne Neuberechnung. Das ist Cache-Design seit S1 und nicht CG-spezifisch. Die Abnahme-Zertifizierung deshalb in einem frischen `cert/` fahren, oder diese Dateien vorher löschen, und die SHA-256 der Zertifikate und Prüfausgaben im Abnahmeprotokoll festhalten.
- Buchhaltung (Review rv-cg K3): Eine `.cg.json` ist über die Hashes an die Gewichte gebunden, nicht an die Knoten-Id. Das ist gültig, denn das Zertifikat trägt die nachgespielten Klassen des geprüften Knotens. Der Report nennt je Blatt die beweisende Bibliothek (`lib`).
- Blätter mit CG (`excluded_lp` mit `cg`, oder `excluded_lib` mit einer CG-Bibliothek): `cg_cert.check_doc` prüft die `.cg.json` exakt gegen die Gewichte (Bindungs-Hashes, vollständige sortierte D4-Bahnen, Container, keine gemeinsame Site mit Basis oder anderen Zusatz-Orbits), das Zertifikat wird aus nachgespieltem Knoten + Gewichten + Zusatz-Orbits neu exportiert (S1-Vergleich wie bisher): Basis-Punktorbits unverändert und in gleicher Reihenfolge, dann die K Zusatz-Punktorbits als `[X, Y, w]` (native ganze Zahlen auf 1/D), `extra_point_orbits` = K.
- Prüfer: Basis = exaktes Präfix, Schwellenorbits = Basis, Zusatz-Orbits gültig (ganzzahlig, im Container, D4-Bahn vom Prüfer erzeugt, keine doppelte Site), Budget exakt neu berechnet (= `budget_units`), dann wie bisher Klassenminima und Σ n_k Γ_k > M. `verify_box.js` unverändert (liest alle Punktorbits selbstbeschreibend; prüft Container, doppelte Sites, Budget; die Basis-Bindung prüft nur Python).
- Server-JS-Offload: unverändert (Zertifikate sind selbstbeschreibend).

## 5. Bekannte Grenzen

- Nur **Punkt-Orbits** (Budget 1 je Bild). Linien-/Kapazitätsregeln waren im Prototyp an allen geprüften Knoten nicht verletzt und sind nicht eingebaut (eigener Regeltyp in Prüfern nötig).
- Pricing nur an den Mittelpunkten eines 468²-Gitters (Abstand ≈ 0,01 T) und nur lokale Maxima (Fenster `CG_MINDIST`); die Kandidaten werden auf Kleddamags Gitter 1/D (D = 10¹⁰, nativ) gerundet, das LP rechnet mit genau diesen gerundeten Sites (keine Abweichung LP ↔ Zertifikat in der Orbitstruktur).
- Das LP wird je Runde **neu aufgebaut** (neues HiGHS-Modell, alle bisherigen Zeilen); Kosten je Runde gemessen 59–176 CPU-s (entartet 342, große Lücke 383/580), etwa 0,3–0,7 der Knotenkosten (RESULT §2 e).
- CG läuft auf der Kette, auf der die Kettenschleife endet – nach einem COARSE_FAR-Ausstieg also auf 1/1500 (so wurden die beiden Testknoten aus (b) geschlossen); `CG_LAST_WIDTH_ONLY=1` beschränkt CG auf die letzte Kette von `TB_WIDTHS`.
- Nicht konvergierte CG-LPs (früher Abbruch, Zeitbudget, LP-Timeout) werden verworfen; die Teilung nutzt dann das letzte konvergierte LP (Arbeit der Runde verloren).
- Die Zusatz-Orbits sind knotenspezifisch. Kinder/Geschwister nutzen sie nur über die Bibliothek (`lib_eval` baut das erweiterte System je Bibliothek, Cache 4 Systeme je Worker; Minima-Cache-Name enthält den Bindungs-Hash). Die Satzvektoren MT23/TT14 bleiben Basisvektoren.
- Ids werden nach einem Prune wiederverwendet: eine Basis-Bibliothek löscht eine veraltete `.cg.json` derselben Id; eine inkonsistente Paarung wird von `lib_eval` übersprungen und von `tbnb_certify.py` hart abgelehnt (Bindungs-Hash), nie still falsch exportiert.
- Knoten mit M knapp unter need (entartet, true check scheitert) liegen außerhalb des Auftragsfensters 0 ≤ M − need; dafür `CG_GAP_MIN` (Test S5 in RESULT).
- Alte `verify_classprofile(.py/_batch)` lehnen CG-Zertifikate ab; der alte `tbnb_certify.py` erzeugt Fehl-FAILs (§4). JS prüft weder Basis-Präfix noch Knotenbindung noch T (nur Python), wie bisher; beide Prüfer sind jeder für sich beweiskräftig für die Zertifikatsaussage (Review rv-cg K4).
- Zertifikate werden etwas größer (+300 Orbits, ≈ +10 KB) – die Prüfzeit hängt im Wesentlichen an Kettenlänge und Klassenzahl (fein, 14 Klassen: Python 166 s, JS 1776 s).

## 6. Getrennt: optionaler Warmzeilen-Fix (nicht Teil von cg.diff)

`patch/warm_legal_optional.diff` (auf den CG-Stand `F/cg/code`, 12 Zeilen in `tbnb.py`): mit `WARM_LEGAL=1` werden Warmzeilen verworfen, deren Zentrum für das Kettenintervall, auf das sie abgebildet werden, außerhalb des legalen Bereichs [r, T − r]² liegt (Standard aus → bitgleich). Befund (RESULT §2g, NUMERISCH): an f10_c4 G2 heben genau 2 solche Zeilen den LP-Wert um 0,0017 (2,01036 statt 2,00861); solche Versätze genügen, um Knoten knapp über need zu teilen; f10_c1 S1/S2/S4 (Live +0,003/+0,010/+0,001) wurden in Produktion geteilt, sind aber kalt ausgeschlossen und exakt PASS – dort ist der Mechanismus plausibel, aber mangels Server-Zeilen nicht direkt belegt. Nur Effizienz, keine Gültigkeitsfrage. Empfehlung: zusammen mit CG testen (erst eine Familie), vor breitem Einsatz an einem ganzen Teilbaum messen.
