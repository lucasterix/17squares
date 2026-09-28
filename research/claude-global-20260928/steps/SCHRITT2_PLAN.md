# Schritt 2: Plan und Stand der Werkzeuge

Stand: in Arbeit (aktualisiert 28.09., 17 Uhr). Die Zahlen stehen in `STATUS.md`.

## Ziel

Schritt 2 hat drei Teile:
- **2a:** Kein Muster mit f ≤ 10 ist realisierbar.
- **2b:** Kein Muster mit f = 11 außer dem E1-Muster ist realisierbar.
- **2c:** Jede Packung mit dem E1-Muster liegt entweder in der SEMI-E1-Umgebung (unter Beachtung der Skalierung, FRAMEWORK §8) oder in einer explizit gelisteten Restbox um ein bekanntes Atlasbecken.

## Werkzeuge

1. **Ungebundene Muster-LPs** (`run_untied_cert6.py`, `cover_driver4.py`).
   - Gedeckeltes LP mit Innere-Punkte-Löser und Warmstart aus aktiven Zeilen bereits gelöster Muster, samt D4-Bildern.
   - Nach einer Float-Ausschlussprüfung folgen der exakte Pool und die Musterabdeckung.
   - Pools decken oft viele weitere Muster ab. Die f=12-Zertifikate schließen bereits 15 Muster mit f = 11, 11 mit f = 10, 7 mit f = 9 und 3 mit f = 8 aus.
2. **Gebundene Profilzertifikate** (`run_classprofile2.py`) für ganze Profile.
   - f ≤ 4 ist erledigt.
   - Das f=5-Aggregat scheitert knapp (LP 12,0028 > 12). Die Ecken-Aufteilung für f = 5 läuft.
3. **Klassen-B&B mit Domänenreduktion** (`bnb2.py`) für Muster, deren Wurzel-LP nicht ausschließt.
   - Reduktion: Eine Klasse k wird auf den Bereich mit Ladung ≤ Γ_k + Lücke eingeschränkt.
   - Blätter werden exakt zertifiziert (`bnb_certify.py`).
   - Knoten, die in einer Restbox ein bekanntes Becken enthalten, erkennt `basin_match.py`.
4. **Strukturlemmata als Einzel-LPs** (in Prüfung).
   - „Keine Ecke leer“ bzw. „jede Wand hat ≥ 3 Quadrate nahe“, jeweils per Klassen über den ganzen Container.
   - Gelingen beide, bleiben für 2a/2b nur Muster mit allen vier Ecken: s_W ∈ {1, 2} und f ≤ 10. Das sind wenige Muster.

## Bekannte Schwierigkeiten

- **Wurzel-LPs vieler Muster liegen knapp über dem Bedarf.** Beispiel: das f=12-Muster (3,3,3,3) ohne Ecke hat den Wurzelwert 5,02727 > 5. Einschränken der Innenbox senkt ihn nicht; die Lockerheit liegt im Rahmen.
- **E1-artige Konfigurationen an der Schwelle D = 0,8.** Das Becken bei L = 4,69455 hat ein geneigtes Seitenquadrat bei d = 0,809. Es macht das f=10-Muster (4 Ecken; 1,1,2,2) schwer. Restboxen um bekannte Becken werden daher als Übergabe an Schritt 3 zugelassen.
- **Aufwand.** Ein Wurzel-LP braucht auf 4 Kernen 20–90 Minuten, die exakte Poolprüfung 20–60 Minuten.

## Aktualisierter Plan (28.09.)

### 2a/2b über gebundene B&B-Familien
- Je Profilfamilie (f, c) gibt es einen gebundenen Klassen-B&B (`tbnb.py`) mit Eckzonen-Wurzelfällen.
- Er deckt alle Muster mit Rahmenzahl f und c Ecken zugleich ab.
- **Cloud:**
  - f = 6, 7, 9 (c = 0 … 4);
  - f = 11 (c = 0 … 3; c = 4 ist nur das E1-Muster);
  - c = 0 für f = 10 und f = 8.
- **Lokal:** f = 10 und f = 8 mit c ≥ 1 als ungebundene Einzel-LPs. Was dort scheitert, übernimmt die Cloud.
- **f ≤ 5: erledigt.** Die Aggregate für f ≤ 4 und die Ecken-Aufteilung für f = 5 (c = 0 … 4) sind alle exakt PASS.
- **Schwere Familien:**
  - f = 11, c = 3 enthält die Becken (3 Ecken; 1,2,3,2) bei 4,70711 und (3 Ecken; 2,1,3,2) bei 4,74615.
  - f = 10, c = 4 enthält das Becken (4 Ecken; 1,1,2,2) bei 4,69455.
  - Hier muss der B&B bis in die Nähe dieser Konfigurationen lokalisieren. Der Detektionstest (`ANALYSE_3333.md` §6) zeigt, dass gestauchte Becken bei exakter Lage erkannt werden.

### 2c: E1-Klassifikation
- **Grenze des gebundenen Rahmens:** Er kanonisiert jedes Quadrat einzeln und kann deshalb keine Nähe zu E1 nachweisen. Nötig ist der ungebundene B&B (`bnb2.py`, Wurzel `bnb2_e1p`).
  - Die Normierung nutzt die Symmetrie x → T−x des Musters.
  - Nach dem Eckzonen-Lemma liegen die Seitenquadrate in [D+W, T−D−W]; bei vier besetzten Ecken gibt es keine Zonenquadrate.
- **Restblätter:** Alle Stücke sind klein und liegen um E1 oder um ein Atlasbecken mit E1-Muster.
- **Skalierung (FRAMEWORK §8):**
  - Es gilt δ(P) ≤ δ(P_T) + (1 − L/T)·2,3378.
  - Mit der unteren Schranke L ≥ 4,66001 (Kleddamag) ist 1 − L/T ≤ 0,003319. Restboxen mit δ(P_T) ≤ 0,0222 genügen dann für δ(P) ≤ 3/100.
  - Diese Schranke soll mit den eigenen exakten Werkzeugen nachgerechnet werden: gebundenes Profil mit einer Klasse (ganzer Container, alle Winkel, 17 Quadrate) bei Zielseite 4,66001. Ohne diese Nachrechnung gilt nur die akzeptierte Schranke 4,6198. Mit ihr wären Restboxen von δ(P_T) ≤ 0,0021 nötig, was nicht praktikabel ist.
- **Tempo:** Es hängt an der Domänenreduktion, die alle Klassen je LP gleichzeitig verkleinert, und an schnelleren Knoten-LPs. Dazu läuft ein Vergleich Simplex gegen Innere-Punkte-Löser.
