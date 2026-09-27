# Unabhängige Prüfung der globalen diskreten Zählung und Subsumption

Stand: 2026-09-27. Geprüft: `../GLOBAL_COUNT_TASK.md`, `../global_count.py`, `../GLOBAL_D4_TASK.md`, `../global_d4.py`, `../compress_clauses.py`, deren JSON-Ausgaben und die Domänenkonstruktion `../master/pilot_quarter.py`. **Kein Fehler in Symmetrie, Scope oder Zählung gefunden.** Der unabhängige direkte Brute-Force über sämtliche 5^9=1.953.125 Eckzustände bestätigt das Ergebnis in 2,11888 CPU-Sekunden. Keine geometrischen Solverjobs wurden erneut gerechnet.

## Vollständige äußere diskrete Domäne bei exakt L=467/100

Jedes Einheitsquadrat enthält den offenen Kreis mit Radius 1/2 um sein Zentrum. Bei disjunkten Quadratinneren haben verschiedene Zentren daher Abstand mindestens 1. Die Zentren liegen in [1/2,L−1/2]^2. Die geschlossene 6×6-Unterteilung dieses Bereichs hat Tilebreite (L−1)/6=367/600 und quadrierte Diagonale 2(367/600)^2<1. Folglich kann kein geschlossenes Tile zwei Zentren einer realen Packung enthalten. Für Zentren auf Gitterrändern wähle man irgendein enthaltendes Tile; die Zuordnung bleibt injektiv. Somit gehört jede reale 17er-Packung zu mindestens einer formalen 17-von-36-Belegung.

Die Orientierungsdomäne t∈[−4143/10000,4143/10000] überdeckt den vollständigen Fundamentalbereich t∈[−(√2−1),√2−1], denn (1+4143/10000)^2>2. Vier geschlossene, gleichbreite t-Intervalle überdecken diese Domäne. Die minimale Überdeckung über den Fundamentalbereich hinaus ist unproblematisch. Die formale Fallzahl ist C(36,17)4^17=147703866897884774400. Rand- und Orientierungsduplikate bedeuten, dass dies **keine Zahl verschiedener Packungen und kein geometrisches Volumen** ist.

Eine lokale UNSAT-Klausel aus drei oder vier belegten Tiles verbietet jede globale Belegung, die genau diese räumlichen und Winkelintervalle enthält: Zusätzliche Quadrate können die unmögliche Teilpackung nicht ermöglichen. Die 967 Quellklauseln sind an den Trainingshash `8ecee1856320e873997f75dc7ae9612ef8c72c53dff7a82e0ea9dfba61c54877` gebunden. Mein Zählreplay prüft sämtliche Zeilen-/Zertifikatidentitäten und Zertifikathashes. Der vollständige Geometriereplay bleibt getrennt: Root-Receipt `../master/INDEPENDENT_REPLAY.json` bestätigt 3899 Zertifikate, 5120 Trainingszeilen und 6144 Testzeilen in 50,893206 CPU-Sekunden. Dieser Review wiederholt diese 3899 Beweisprüfungen nicht.

## D4-Transport einschließlich Winkel und Rand

Eine Vierteldrehung um den Containermittelpunkt permutiert die geschlossenen räumlichen Tiles. Die Orientierung des geometrischen Quadrats bleibt modulo 90° gleich; die t-Intervallklasse darf deshalb unverändert bleiben. Spiegelung an der Diagonalen vertauscht x und y und bildet den Quadratwinkel auf sein Negatives modulo 90° ab. In der gewählten Darstellung genügt exakt t↦−t. Die vier symmetrischen Intervalle gehen deshalb unter k↦3−k ineinander über, einschließlich ihrer geschlossenen Endpunkte. Diese Aussagen betreffen volle Einheitsquadrate, nicht lediglich einen Kern.

Die acht D4-Bilder eines 2×3-Eckstreifens liefern pro Ecke einen 2×3- und einen 3×2-Streifen. In der 3×3-Ecke teilen sie vier Tiles. Die vier Eckblöcke teilen **keine Tileindizes**; ihre räumlichen abgeschlossenen Hüllen können sich am Rand berühren, was das formale Produktmodell nicht stört. Es wird keine geometrische Unabhängigkeit der tatsächlichen Teilpackungen behauptet.

Die Implementierung konditioniert korrekt auf den gemeinsamen vier Zuständen. Sie multipliziert erst danach die beiden Erweiterungspolynome und den freien neunten Zustand (1+4z). Der Indextausch der beiden gemeinsamen Nebendiagonaltiles und der Winkelklassenflip stimmen. Das wäre bei einer unbedingten Multiplikation zweier Streifenpolynome falsch; dieser Fehler liegt nicht vor.

Mein `reviewer_d4_count.py` baut die Konfliktprädikate unabhängig durch Vervollständigung jeder Klausel zu allen lokalen Zuständen auf. Anschließend enumeriert er das gesamte 3×3-Raster direkt, statt die gemeinsame 2×2-Zerlegung zu verwenden. Er bestätigt

P(z)=1+36z+576z²+5278z³+29262z⁴+97776z⁵+189196z⁶+193714z⁷+87400z⁸+13696z⁹.

Die vier Eckblöcke zerlegen sämtliche 36 Indizes. Für jedes feste Belegungsmaß sind die vier zulässigen lokalen Zustandsmengen unabhängig als **diskrete äußere Zellen** wählbar. Deshalb ist die verbleibende Zahl exakt [z^17]P(z)^4=61822878297866708704. Die ausgeschlossene Zahl beträgt 85880988600018065696, der Anteil exakt 243980081250051323/419613258232627200 ≈ **58,144035361912344 %**. Derselbe Replay bestätigt die ursprüngliche Ein-Ecken-Zählung 16046753489249894400 ≈10,8641390549 %. Receipt: `D4_INDEPENDENT_REPLAY.json`.

Die restlichen Zellen können weitere geometrische Widersprüche enthalten. Keine Laufzeitersparnis, kein entsprechender Anteil eines vollständigen Optimalbeweises und kein Satz für L oberhalb 4,67 folgt aus dieser Zahl. Insbesondere bleibt U≈4,67553 außerhalb dieser Zielseite. Der Zähler setzt keinen erfundenen globalen Restbeweis an die Stelle dieser offenen Zellen.

## Verlustfreie Klauselkompression

Die Quelltuples sind nach dem räumlichen Tileindex `literal % 36` geordnet, **nicht** nach dem ganzen Literalwert. Die vom Produzenten verwendeten Teilfolgen durch `combinations` bewahren daher die richtige kanonische Reihenfolge. Mein unabhängiger Prüfer arbeitet stattdessen mit Mengen und bestätigt für jeden der 967 Einträge einen behaltenen Teilmengenbeweis. Er prüft außerdem, dass keine der 430 behaltenen Klauseln eine kleinere Quellklausel enthält.

Die verbleibenden 51 Dreier- und 379 Viererklauseln ergeben auf allen 15625 lokalen Zuständen exakt dasselbe Konfliktprädikat; 8231 Zustände werden getroffen. Damit bleibt auch jeder transportierte D4-Prädikatwert und die globale Zählung gleich. Zertifikat-Payload der 430 behaltenen Dateien: **1829334 Bytes**, unabhängig nachgezählt. Ein größerer Paketgesamtwert kann zusätzliche Manifest-/Indexdateien einschließen; Payload und Gesamtpaket sind auseinanderzuhalten. CPU der eigenen Mengen-/Vollständigkeitsprüfung: 0,105152 Sekunden. Receipt: `SUBSUMPTION_INDEPENDENT_REPLAY.json`; Skript: `reviewer_subsumption.py`.

## Reproduktion

Vom Wave1-Verzeichnis aus:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 endgame/reviewer_d4_count.py
PYTHONDONTWRITEBYTECODE=1 python3 endgame/reviewer_subsumption.py
```

Der erste Lauf hat ein hartes CPU-Limit von 28/30 Sekunden. Beide Skripte schreiben ausschließlich eigene Receipts unter `endgame/`. Sie importieren keine Produzenten-Zählfunktionen. Die registrierten Quellen bleiben unverändert.
