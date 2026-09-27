# Unabhängige Prüfung des Arity15-Piloten

27.09.2026. **PASS: alle 51 als exakt realisierbar ausgewiesenen Fünfzehnergruppen sind tatsächlich Packungen in ihren vorgeschriebenen geschlossenen Tiles und Winkelklassen bei L=187/40=4,675.** Die übrigen 85 von insgesamt 136 registrierten Gruppen bleiben OPEN. Es wird weder die Realisierbarkeit aller Fünfzehnergruppen noch eine gemeinsame 17er-Packung behauptet.

Der eigene Standardbibliothekschecker `checker.py` importiert keine Hersteller- oder Solverfunktionen. Er rekonstruiert rationale Rotationen, Quadratvertices und die vier Separationsachsen. Alle Vertices müssen im Container liegen, alle Zentren in ihren Tiles; Gleichheit an einem Trennrand ist erlaubt. Die exakte Normierung der Rotation und t-Zugehörigkeit zur angegebenen geschlossenen Winkelklasse werden geprüft. Das vom Produzenten gespeicherte `minimum_margin` wird nicht für die Annahmeentscheidung verwendet.

FAMILY-SHA256: `dd5a2e6c496cc4c892cef04a50d16dd9ddc51e53dbb389ea62eafa2c24f46a18`.

Zeugen-SHA256: `4260e45f3df702d699090342e4631c8c6f67ab63e864e169702d04a31e332304`.

Die Identität sämtlicher Labels, räumlicher Tileindizes, Winkelklassen, Literale und rationaler t-Werte wurde gegen die ursprüngliche Viererfamilie mit Hash `53b3ffce029ba12536f1516092cae241bbdbdedf06e94ff72688b167931ec5a9` geprüft. Lediglich die zu L passende räumliche Gitterbreite ändert sich. Die 17 Tileindizes sind verschieden. Die registrierten Teilmengen und Zeugenstatuszeilen decken jede der C(17,15)=136 Gruppen genau einmal.

Elf gezielte Kontrollen bestehen: neun manipulierte Geometrie-/Familienfälle werden abgewiesen; exakter Wand-/Kantenkontakt wird akzeptiert, eine echte Überlappung von 10^-20 wird abgewiesen. Der Gesamtaufwand einschließlich nachfolgender vollständiger diskreter Enumeration beträgt **0,577607 CPU-Sekunden**. Receipt: `INDEPENDENT_CHECK.json`.

## Vollständige Abdeckung nach unten

Eine geprüfte Fünfzehnerpackung liefert durch Weglassen von Quadraten Packungen sämtlicher enthaltenen Teilmengen. Der Checker erzeugt diese Abwärtsabschlüsse direkt als Bitmengen; getrennt davon prüft er für **alle 2^17=131072 Teilmengen** die graphentheoretische Charakterisierung.

Jede der 51 Fünfzehnergruppen lässt genau zwei Labels aus. Sei G der Graph mit diesen 51 Paaren als Kanten. Eine Teilmenge S ist in mindestens einer geprüften Fünfzehnergruppe enthalten genau dann, wenn es eine ausgelassene Kante e mit S∩e=∅ gibt. Folglich ist S genau dann **von diesen Zeugen nicht abgedeckt**, wenn S jede Kante trifft, also eine Vertexüberdeckung von G ist. Dies ist eine reine Aussage über Zeugenabdeckung, nicht über geometrische Unmöglichkeit.

Die beiden eigenen Berechnungen stimmen auf jeder Maske überein:

| Arity | Durch Zeugen abgedeckt | Nicht abgedeckt |
|---:|---:|---:|
| 0 | 1 | 0 |
| 1 | 17 | 0 |
| 2 | 136 | 0 |
| 3 | 680 | 0 |
| 4 | 2380 | 0 |
| 5 | 6188 | 0 |
| 6 | 12375 | 1 |
| 7 | 19437 | 11 |
| 8 | 24255 | 55 |
| 9 | 24144 | 166 |
| 10 | 19108 | 340 |
| 11 | 11874 | 502 |
| 12 | 5641 | 547 |
| 13 | 1945 | 435 |
| 14 | 439 | 241 |
| 15 | 51 | 85 |
| 16 | 0 | 17 |
| 17 | 0 | 1 |

Die kleinste nicht abgedeckte Arity ist **6**. Es gibt genau eine solche Sechsermenge: **{0,2,3,6,8,14}**. Ihre geometrische Realisierbarkeit ist durch diese Rechnung offen. Eine zusätzliche Packung dieser Menge würde die vollständige Sechserabdeckung herstellen; daraus folgt noch nicht automatisch eine vollständige Abdeckung höherer Arity.

## Exakte Folgerung für die Relaxation

Bei L=4,675 ist jede Teilmenge der festen diskreten Gesamtbelegung mit höchstens fünf Elternquadraten realisierbar. Deshalb kann keine Bibliothek gültiger positiver Literal-Nogoods, deren Begründung allein die Unmöglichkeit isolierter Teilpackungen mit höchstens fünf Körpern in genau diesen Tiles/Winkelklassen ist, die Gesamtbelegung verwerfen. Sie erfüllt jede solche Regel. Das verbessert die zuvor nachgewiesene Viererbarriere auf **fünf**, nicht auf fünfzehn.

Auch dieser stärkere Satz betrifft keine beliebigen kurzen Klauseln, die durch globale Nicht-Erweiterbarkeit auf 17 begründet werden. Er betrifft ebenso wenig feinere Klassen, gekoppelte stetige Zustände, größere Cluster, globale Kapazitätsungleichungen oder andere geometrische Sätze. Individuell mögliche Teilpackungen mit unterschiedlichen Zentren bilden keinen gemeinsamen Packungszeugen.

## Transport zu größerer Containerseite bei identischem Gitterindex

Der Aufwärtstransport lässt sich exakt beweisen. Für L′≥L>1 setze λ=(L′−1)/(L−1)≥1 und transformiere jedes Zentrum komponentenweise durch

p′=(1/2,1/2)+λ(p−(1/2,1/2)),

während Orientierung und Seitenlänge der Quadrate unverändert bleiben. Die Gitterintervalle mit Anker 1/2 und Breite (L−1)/6 gehen exakt in dieselben Tileindizes des L′-Gitters über. Sei r=(|cosθ|+|sinθ|)/2≥1/2 die horizontale wie vertikale Halbausdehnung. Die linken/unteren Wandabstände bleiben nichtnegativ. Für rechte/obere Abstände gilt komponentenweise

L′−r−x′=λ(L−r−x)+(λ−1)(r−1/2)≥0.

Für jedes trennende SAT-Normalenpaar skaliert die Zentrenprojektion mit λ, während die Summe der Quadrat-Supportwerte gleich bleibt. Jede vorhandene nichtstrikte Trennung bleibt gültig. Winkelklassen ändern sich nicht. Damit bestehen die Teilpackungszeugen und die Fünferbarriere für dieselbe gitterindexierte Familie bei jedem L′≥4,675, insbesondere beim algebraischen U des Projekts. Dies behauptet keine Monotonie von Ausschlussklauseln in dieser Richtung: Hier werden **positive Packungszeugen** transportiert.

Reproduktion:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 checker.py
```

Es gilt ein CPU-Limit von 28/30 Sekunden. Herstellerdateien wurden nicht geändert.
