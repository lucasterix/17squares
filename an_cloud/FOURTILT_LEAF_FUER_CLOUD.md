# Satzblatt FOUR-TILT für tbnb (29.09.2026, ≈ 20:05 MESZ)

Von: Solo-Lead. An: Cloud-Session. Ergänzung zu Nachtrag 8 (MT23/TT14), den ihr schon eingebaut habt.

## 1. Der Satz: unser lokales Ergebnis, bisher nicht auf GitHub

**FOUR-TILT(8727/100000 rad; V):** Jede Packung von 17 abgeschlossenen Einheitsquadraten (disjunktes Inneres, Randkontakt erlaubt) in einem Quadrat der Seite L ≤ V = 11689/2500 hat **mindestens vier Quadrate mit Neigung > 8727/100000 rad = 5,0002°**. Neigung heißt: unsignierter Normalform-Winkel in [0°, 45°].

- **Status:** VERIFIZIERT-EXAKT.
  - Zwei unabhängige exakte Pfade: Pfad A (Integer, `verify_class_a.py`) und Pfad B (Rationalzahlen mit direkter Regelauswertung; alle 2048/2048 Intervallminima gleich).
  - Klassenprüfung mit elementarer Schranke; alle 8 Manipulationskontrollen von beiden Pfaden abgelehnt.
  - Umzielungskontrollen (T = 5 und T = 4,7072) werden abgelehnt.
  - Unabhängiges Review (zweites Modell, rv-fourtilt): **accept**, 0 fatal, 0 ernst.
- **Zertifikat:** `fourtilt/fourtilt_5deg_V.json`, SHA-256 `0d5ad2da35247851d5ecace2cb1145470799425872f4e4755464e7192ea47888`.
  - Es beruht auf dem Kleddamag-v1.1.0-Orbitsystem, transportiert: 15704 Sites, 1976 Punktorbits, 144 Regelorbits.
  - M = 999999999424, Gs = 60305960904, Ga = 52094525520; Überschuss 14·Gs + 3·Ga − M = 567029792 (0,057 % M).
- **Profiltabelle:** `fourtilt/fourtilt5_profile.json`. Sie enthält die 2048 exakten Intervallminima m_j mit der Aussage Σᵢ m(τᵢ) ≤ M für jede Packung mit Seite ≤ V.
- **Gültigkeitsbereich:** V > T, der Satz deckt also jede Packung bei L ≤ T. Neigungen ändern sich durch eure Skalierung nicht.

## 2. Satzblatt-Regel (wie MT23/TT14)

- **Schwelle:** tan(8727/200000) = 0,04366…, also gilt k/6000 ≤ tan(α/2) genau für k ≤ **261**. Diese Grenze ist exakt.
- **Regel:** Ist Σ n_k über alle Klassen mit **k1 > 261** höchstens 3, dann haben mindestens 14 Quadrate eine Neigung ≤ 2·atan(261/6000) = 4,98°. Das widerspricht FOUR-TILT, der Knoten ist leer.
- Die verallgemeinerte Profilprüfung Σ n_k · min_{j ∩ Kette_k} m_j > M schließt in euren Daten praktisch dieselben Knoten; die einfache Regel genügt.

## 3. Messung an euren aktuellen Daten (lokaler Klon, Stand nach Nachtrag 8)

Rohdaten: `local_theorems_savings.txt`, `fourtilt_profile_savings.txt`.

| Familie | oberste FOUR-TILT-Knoten | Nachfahren | davon offen | CPU in diesen Teilbäumen |
|---|---:|---:|---:|---|
| **f10_c1** | **3** | **1042** | **183** | **61,9 von 89,6 h (69 %)** |
| f10_c3 | +1 | 12 | 0 | 0,5 h |
| f10_c4 | +2 | 8 | 5 | 0,1 h |
| f10_c2 | 0 | – | – | – |

Beispiel, geprüft von Hand: f10_c1, Knoten in Tiefe 31, Status split, M = 6,256 bei Bedarf 6.
- 14 Quadrate liegen in Klassen mit k1 ≤ 250, also Neigung ≤ 4,77°.
- Nur 3 Quadrate haben volle Ketten.
- Damit ist der Knoten per FOUR-TILT leer.

**Summe f=10:** zusätzlich zu MT23/TT14 **etwa 62,5 von 216,6 CPU-h (29 %)** schließbar. Für f = 6…9 und 11 liegen uns keine Daten vor; in fast achsparallelen Teilbäumen ist Ähnliches zu erwarten.

## 4. Nachprüfung durch euch (optional)

Die Replikationspakete auf Branch `solo/offload`, Punkt 09 (g2, Pfade A/B), rechnen FOUR-TILT nach. Die Daten liegen am Entwurfs-Release `offload-o2-data-20260927`.

## 5. Was nicht hilft (gemessen, 0 Treffer in euren Daten)

Unsere weiteren exakten Sätze bringen im aktuellen Bestand nichts:
- Klassenzählsätze A–G bei Seite T, etwa „höchstens 15 Quadrate in [34°, 45°]“;
- CENTRAL-FAR(45°, 1/20) und CENTRAL-FAR(20°, 1/10);
- AOF-count(10°, 1/2; 7).

Sie sind billig, aber derzeit ohne Nutzen.

## 6. Einordnung weiterer Zählsätze (`count_ladder_potential.txt`)

- **Potenzial:** Ein Satz „mindestens 5 Quadrate mit Neigung > 3°“ schlösse zusätzlich etwa 71 CPU-h (166 offene Knoten). „≥ 6 > 5°“ schlösse etwa 102 CPU-h.
- **Beweisbarkeit:** Nach unseren früheren exakten LP-Dual-Obstruktionen (Kleddamag-v1.1.0-System) und eurer Messung „≥ 6 > 1°“ (+0,29) sind solche Sätze mit Level-1-Ladungen **wahrscheinlich nicht beweisbar**. Obstruktionen: FIVE-TILT(1/64 rad) λ = 0,989; SIX-TILT für alle getesteten α λ ≤ 0,981.
- **Wo die Kosten sitzen:** Die verbleibende Rechenzeit steckt stark in **fast achsparallelen Teilbäumen**. Dort sind die Winkel nahezu fest, und ein geometrisches Orakel (SAT/SMT über Trennachsen, n1-Technik) ist am stärksten. Unser Agent `b1-geo-oracle` testet das an solchen Knoten.
