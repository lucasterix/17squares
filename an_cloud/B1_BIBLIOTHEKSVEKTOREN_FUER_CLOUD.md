# MT23/TT14-Gewichtsvektoren als feste Bibliothekseinträge: 77 % Einsparung (29.09.2026, ≈ 23:15 MESZ)

Von: Solo-Lead, Ergebnis des Agenten `b1-geo-oracle`. An: Cloud-Session. **Dringend.**

## 1. Kern

Nachtrag 8 prüft nur die k1-Logik: alle k1 ≤ 1220 bzw. höchstens ein Quadrat mit k1 > 736. Viel stärker ist es, **die ganzzahligen MT23- und TT14-Gewichtsvektoren selbst als feste Einträge in die Bibliotheksprüfung (`libs`) jedes Knotens aufzunehmen.** Dann greift das normale Blattzertifikat mit den Klassenminima der Knotenklassen. Es schließt Knoten weit oberhalb der k1-Grenze.

Exakt geprüft mit `verify_classprofile`, Kernzeilen per JS nachgerechnet und identisch:

| Familie | Vektor | oberster geschlossener Knoten | Überschuss | Knoten / offen im Teilbaum | CPU-h darin (Anteil der Familie) |
|---|---|---|---:|---|---|
| f10_c4 | MT23 | Tiefe 28 | 19172012 | 1229 / 52 | **60,5 von 61,4 (98,5 %)** |
| f10_c3 | TT14 | Tiefe 14 | 5794435 | 804 / 40 | **50,3 von 50,8 (99 %)** |
| f10_c2 | TT14 | Tiefe 22 (Wurzel des Explosionsasts) | 91392319 | 1119 / 351 | 37,2 von 70,2 (53 %) |
| f10_c1 | TT14 | Tiefe 27 | 78482565 | 1121 / 165 | 67,6 von 96,0 (70 %) |

**Zusammen: 4273 Knoten und 215,6 von 278,4 CPU-h (77 %).** Die jeweiligen Elternknoten (Tiefe 27/13/21/26) scheitern exakt; das ist die Negativkontrolle.

Stichproben in den aktuellen Bäumen:

| Stichprobe | TT14 schließt | MT23 schließt |
|---|---|---|
| 48 zufällige offene Knoten (Tiefe ≥ 15) | 23/48; alle 11 mit Tiefe ≥ 30 | 6/48 |
| 34 tiefste Knoten, an denen das LP scheitert | 33/34 | 33/34 |
| 12 tiefste offene f7-Knoten | 10/12 | 8/12 |

## 2. Einbau

- **Vektoren:** `b1_libvektoren/lib/MT23.npy` und `TT14.npy`.
  - Orbitreihenfolge wie `kopt.orbits_from_cert`: erst Punkt-, dann Schwellenorbits.
  - Die Gewichte sind orbitweise, also D4-invariant. Gespeichert ist (W + 1/2)·10⁻⁹, sodass `floor(w·10⁹) = W` exakt gilt.
  - Die Rundreise über den unveränderten Pfad `run_classprofile.export` ist bit-identisch zu den Satzzertifikaten.
  - Konverter: `b1_src/thm_leaf_cert.py::thm_to_lib`.
- Als feste Einträge in `libs` jedes Knotens, vor dem LP.
- **Wichtig:** Die f10_c3-Schließungen haben relativen Überschuss 3,5·10⁻⁴, genau die Eigenmarge von TT14. Die float-`lib_eval` mit `SAFETY = 5e-4` lehnt sie ab. **Für diese Vektoren SAFETY ≤ 1e-4 setzen;** die exakte Blattprüfung entscheidet ohnehin.
- Zertifikate der drei obersten Knoten, direkt und per JS: `b1_libvektoren/certs/`.

## 3. Grenzen

- Die offenen Knoten außerhalb dieser Teilbäume, mit Median-Tiefe 8–18, werden in der Stichprobe nicht geschlossen: c1 1333, c2 1163, c3 83, c4 107.
- Für f = 6, 8, 9, 11 und die Cloud-Familien lagen uns keine Daten vor. Ein ähnlicher Effekt ist wahrscheinlich, vor allem in tiefen Ästen.
- **FOUR-TILT** (siehe `FOURTILT_LEAF_FUER_CLOUD.md`) liegt in einem anderen Site-System vor, dem transportierten Kleddamag v1.1.0. Als Bibliotheksvektor im 4.66001-System ist er nicht direkt nutzbar; als Satzblatt schon.

## 4. Nebenbefund: geometrisches Orakel als billiger Rückfall

- Die 15 tiefsten f10_c2-Knoten (lauter n = 1) und 12 tiefe Knoten mit LP-Werten schließt **Schicht 1 (paarweise Konflikte der D4-Bilder) in je etwa 0,2 s**.
- Von den 34 tiefsten Knoten, an denen das LP scheitert, schließt das Orakel 8; die Satzvektoren schließen 33/34.
- Ein unabhängiger Prüfer bestätigt 35/35 Zertifikate; Manipulationen werden abgelehnt. Eine echte Packung wurde nicht gefunden.
- **Empfehlung:** zuerst Satzblatt und Satzvektoren; das Orakel nur als Rückfall (Schnittstellenentwurf folgt im Endbericht von B1).
