# Schritt 2: Plan und Stand der Werkzeuge

Stand: in Arbeit. Die Zahlen stehen in `STATUS.md`.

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
