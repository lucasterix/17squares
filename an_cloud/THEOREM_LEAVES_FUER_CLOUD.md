> **Hinweis des Solo-Leads (29.09., nach Nachtrag 8):** Das ist die geprüfte Fassung und ersetzt die vorläufige Notiz von 19:30. Variante A habt ihr mit Nachtrag 8 bereits eingebaut. Neu für euch sind drei Punkte:
> 1. **Die Tiefenexplosion in f10_c2 lag vollständig in einem einzigen TT14-schließbaren Teilbaum** (4667 Knoten, 20,7 CPU-h, bis Tiefe 113). Es war also weder eine echte Packung noch eine grundsätzliche Schwäche der Relaxation; das LP hat nur die passenden Gewichte nicht gefunden.
> 2. **Variante B (MT23/TT14-Gewichte als feste Bibliothekseinträge) ist stärker als die reine k1-Logik.** Sie schließt auch die Eltern der obersten Knoten, verifiziert mit `verify_classprofile` exakt. Zusätzlich einbauen.
> 3. Ein unabhängiger Prüfer (`b1_src/check_theorem_leaf.py`, exakt mit Fractions, Nachspiel ab der Wurzel) bestätigt alle 71 obersten Knoten; alle 142 Eltern-Behauptungen werden abgelehnt.
>
> FOUR-TILT dazu: siehe `FOURTILT_LEAF_FUER_CLOUD.md`.

# Theorem-Blätter MT23/TT14 für tbnb — dringend

Von: Solo-Strang b1-geo-oracle, 29.09.2026 (Stand ~20:15 MESZ). Datenbasis: Kopien der `events.jsonl` aus dem lokalen Klon (f10_c1..c4, Stand 19:10–19:22) und `origin/cloud-f7-results` (f7_c3, f7_c4). Keine tbnb_3333-Daten verfügbar.

## 1. Befund (dringend)

- **Die Tiefenexplosion in f10_c2 lag vollständig in einem einzigen TT14-schließbaren Teilbaum.**
  - Knoten in Tiefe 66, `…2.1.1.0.1.0.0.1.1.1.1.0.0.0.0.0.1.0.0.0.0.0.0.1` (bak_1610).
  - Er umfasst 4667 Knoten und 20,7 CPU-h und reicht bis Tiefe 113.
  - Alle 681 Knoten mit lauter n_k = 1 und alle 4584 Knoten ab Tiefe 80 sind MT23/TT14-schließbar.
  - Dort meldete das LP M = 6,0 bei need = 3.
- **In den aktuellen Bäumen gibt es 55 oberste schließbare Knoten (21 MT23, 34 nur TT14).**
  - Darunter liegen 1322 Knoten, davon 93 offen.
  - Diese Teilbäume haben 64,1 von 306,9 CPU-h gekostet.
  - Bei f10_c4 sind es 44,2 von 61,4 CPU-h (72 %).

| Familie | oberste Knoten | MT23 / nur TT14 | Knoten im Teilbaum | offen darin (offen gesamt) | CPU-h darin / gesamt |
|---|---:|---|---:|---:|---|
| f10_c1 | 14 | 0 / 14 | 145 | 18 (1498) | 6,9 / 96,0 (7 %) |
| f10_c2 | 16 | 4 / 12 | 266 | 48 (1514) | 9,8 / 70,2 (14 %) |
| f10_c3 | 4 | 1 / 3 | 56 | 0 (123) | 3,1 / 50,8 (6 %) |
| f10_c4 | 17 | 14 / 3 | 849 | 24 (159) | 44,2 / 61,4 (72 %) |
| f7_c3 | 4 | 2 / 2 | 6 | 3 (265) | 0,1 / 14,3 (1 %) |
| f7_c4 | 0 | – | 0 | 0 (234) | 0 / 14,2 |
| f10_c2 vor Prune (bak_1610) | 16 | 3 / 13 | 4806 | 307 (1786) | 25,2 / 84,5 (30 %) |

TT13 und MT20–22 bringen nichts zusätzlich: TT14 umfasst TT13, MT23 umfasst MT20–22 (in allen Dateien geprüft). Vollständige Listen: `stage1/tl_<familie>.jsonl` (Zeile 1 Summe, danach je oberster Knoten id/Tiefe/Satz/Teilbaum/offen/CPU).

## 2. Argument (BEWIESEN, bedingt auf die zertifizierten Sätze MT23/TT14)

1. **Knotenbehauptung.** Es gibt eine Packung mit n_k verschiedenen Quadraten in Klasse k, wobei Σ n_k = 17. Das gilt an jeder Wurzel, und Teilungen erhalten die Summe. Also liegt jedes der 17 Quadrate in genau einer Klasse.
2. **Kettenenden.** Die Kette FULL = make_intervals(0, 20711/50000, 1/6000) hat exakt die Enden a_k = k/6000 für k ≤ 2485, am Schluss THI. Eine Klasse mit dem Abschnitt [k0, k1) enthält nur Quadrate, deren D4-Bild den Halbwinkel-Tangens t ≤ t1 = min(k1/6000, THI) hat. Ihre Neigung ist also höchstens 2·atan(t1).
3. **D4-Bilder erhalten die Neigung**, denn sie bilden Achsenrichtungen auf Achsenrichtungen ab.
4. **MT23-Blatt:** Für alle Klassen mit n_k > 0 gilt t1 < 203453/10⁶ (äquivalent: k1 ≤ 1220). Dann hätten alle 17 Quadrate Neigung < 23,00008°. Das widerspricht MT23, das für jede Packung in [0, T]² gilt, also auch für die gestreckte.
5. **TT14-Blatt:** Es gilt Σ{n_k : t1 > 24557/200000} ≤ 1 (äquivalent: höchstens ein Quadrat in Klassen mit k1 > 736). Das widerspricht TT14.
6. **Monotonie:** Kinder erben die Schließbarkeit. Die Menge der schließbaren Knoten ist also eine Vereinigung von Teilbäumen. In keiner Datei gab es eine Verletzung.

## 3. Einbau in tbnb.py (Vorschlag, nicht angewendet)

Im Suchlauf sind das Mikrosekunden, und es läuft vor Bibliothek und LP:
```python
MT23_T = F(203453, 10**6); TT14_T = F(24557, 200000)   # cert_maxtilt23 (671604ae…), cert_twotilt14 (e6ba0e99…)
def chain_top(c):  return min(F(c['k1'], 6000), THI)      # = FULL[k1-1].b exakt
def theorem_leaf(classes):
    if all(chain_top(c) < MT23_T for c in classes if c['n'] > 0): return 'MT23'
    if sum(c['n'] for c in classes if chain_top(c) > TT14_T) <= 1: return 'TT14'
    return None
# evaluate(): direkt nach dem 'empty'-Test
    thm = theorem_leaf(classes)
    if thm: res.update(status='excluded_thm', thm=thm, secs=time.time() - t0); return res
```
- Nach einem Neustart schließt das sofort alle 93 offenen Knoten in diesen Teilbäumen, weil die Eigenschaft monoton ist.
- Neue Kinder werden bei ihrer ersten Auswertung geschlossen.

## 4. Zertifizierung (tbnb_certify.py)

### Variante A: Theorem-Blatt
Das ist die empfohlene Variante.
- In `replay()` wird vor dem Abstieg `theorem_leaf(classes)` exakt geprüft:
  - Kette aus `full_chain()`;
  - Schwellen aus den gepinnten Zertifikaten.
- Ist der Test erfüllt, ist der Knoten ein Blatt. Das wirkt rückwirkend: Die Blätter darunter brauchen kein eigenes Zertifikat mehr.
- Die Satz-Zertifikate werden einmal geprüft (`verify_maxtilt_cert.py`, `verify_profile_cert.py`).
- Referenzprüfer: `src/check_theorem_leaf.py`.
  - Er spielt den Pfad ab der Wurzel nach (Eckzonen-Regel, `split_children_tied`).
  - Er arbeitet exakt mit Fractions.
- Ergebnis: alle 71 obersten Knoten (inkl. bak_1610) PASS (Exit 0). Als Negativkontrolle wurden alle 142 Eltern-Behauptungen abgelehnt (Exit 1). **VERIFIZIERT-EXAKT.**
- Die Satz-Zertifikate habe ich neu geprüft, alle mit Exit 0:

| Satz | Ergebnis | Überschuss |
|---|---|---:|
| MT23 | Γ = 999999934, M = 16980827344 | 19171534 |
| TT14 | Γ_low = 999999928, Γ_high = 402882088 | 5793800 |
| MT20 | PASS | |
| TT13 | PASS | |

### Variante B: Bibliotheksvektoren
Keine Codeänderung an certify nötig.
- Die ganzzahligen MT23/TT14-Gewichte werden als `lib/MT23.npy` und `lib/TT14.npy` abgelegt.
  - Orbitreihenfolge wie `kopt.orbits_from_cert`: erst Punkt-, dann Schwellenorbits.
  - Die Gewichte sind orbitweise, also D4-invariant; `expand` prüft die Orbits.
- Konverter: `src/thm_leaf_cert.py::thm_to_lib`. Er speichert (W + 1/2)·10⁻⁹, sodass `floor(w·10⁹) = W` exakt gilt.
- Test über den **unveränderten** Pfad `run_classprofile.export(spec, w, 1/6000, 10⁹)`:
  - Gewichte und Budget sind bit-identisch zum Satz-Zertifikat.
  - Die Klassen sind identisch zum Direktbau.
- `verify_classprofile.py` exakt auf 4 Knoten, alle PASS:

| Knoten | Gewichte | Überschuss |
|---|---|---:|
| f10_c4, Tiefe 47 | MT23 | 75107732 |
| f10_c2, Tiefe 64 | TT14 | 656052298 |
| f10_c3, Tiefe 20, Hochklasse bis 45° | TT14 | 10858291 |
| f10_c2, bak_1610, Tiefe 66 | TT14 | 684371565 |

- Die JS-Nachrechnung (`verify_box.js`) von Knoten 0 läuft.
- Negativkontrollen N1–N5, alle abgelehnt:
  - Profil 16: FAIL;
  - Budget −1;
  - Gewicht +1;
  - Kettenlücke;
  - Kern = A.
- **Zusatzbefund:** Die Gewichtsprüfung schließt auch die *Eltern* der obersten Knoten (Knoten 0 und 1: PASS, gleicher Überschuss). Sie ist damit **stärker als die reine Logik**. Beispiel: Die Ecklasse mit Kette bis k1 = 1278 (24,05°) hat unter MT23-Gewichten noch Minimum 1,0. Wie weit das nach oben reicht, messe ich gerade (`stage1/leafcert/up*`).
- Kosten: ein exaktes Klassenprofil je Blatt (20–50 s). Die float-`lib_eval` in tbnb braucht Minuten je Knoten.

**Empfehlung:**
- A sofort einbauen, als billigen Filter plus rückwirkenden Replay-Schnitt.
- B zusätzlich einbauen, nämlich MT23/TT14 als feste Einträge in `libs` jedes Knotens. Das schließt weitere Knoten oberhalb der Logik-Grenze.

## 5. Dateien (alle unter `phase2/B/b1-geo-oracle/`)
`src/theorem_leaves.py` (Analyse), `src/check_theorem_leaf.py` (Prüfer), `src/thm_leaf_cert.py` (Konverter + Leaf-Zertifikat), `stage1/leafcert/` (Zertifikate + Protokolle), `stage1/chk_*` (Prüferausgaben), `logs/reverify_*.json`.
