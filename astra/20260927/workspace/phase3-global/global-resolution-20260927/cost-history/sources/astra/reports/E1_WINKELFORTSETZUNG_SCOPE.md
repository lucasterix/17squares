# E1-Winkelfortsetzung: mathematischer Geltungsbereich und Übergabe an SEMI-E1

Stand: 27.09.2026. Unabhängige Schnittstellenprüfung durch den Astra-Unteragenten. Quellen ausschließlich aus dem eingefrorenen `baseline-solo` und dem neuen Experiment `experiments/e1-angular-replay`; Originale und Baseline wurden nicht geändert. Keine schweren Zertifikatsreplays durch diesen Unteragenten. Der vom Lead ausgeführte vollständige Checker-Replay wurde strukturell ausgewertet.

## 1. Ergebnis und formal zulässige Aussage

Der vollständige neue Replay meldet:

> SUMMARY tiles 117 verified 74 (localised 30, empty 44) worst core 0.029253 -> ALL CLAIMED VERIFIED

Damit wurden **74 markierte Claims unabhängig bestätigt**: 44 leere Typkacheln, 30 lokalisierte Typkacheln. **43 Kacheln haben weiterhin keinen Claim.** Die 117 sind die Zahl der bearbeiteten Kacheln, nicht die Zahl der mathematisch ausgeschlossenen oder lokalisierten Kacheln.

Unter den unten präzisierten Voraussetzungen darf gefolgert werden:

**Bedingter Ausschluss.** Sei P eine Packung von 17 geschlossenen Einheitsquadraten in `[0,L]²` mit paarweise disjunkten Inneren. Besitzt P im festen E1-Rahmen eine injektive Beschriftung der 16 Wortquadrate, welche alle 19 offenen forcing cells erfüllt, und liegen ihre Baumwinkel in einer der 74 bestätigten Kacheln mit steifem Fenster 1/4°, dann ist **L < U unmöglich**. Für die 44 EMPTY-Kacheln ist sogar jede solche Packung mit `L ≤ Uloc` ausgeschlossen. Für die 30 LOCAL-Kacheln gilt bei `L ≤ Uloc` die notwendige Positions- und Winkellokalisierung für den bestehenden SEMI-E1-Satz mit Radius 3/100.

Das ist ein neuer unabhängig überprüfter **bedingter lokaler Baustein**. Er ist weder eine universelle Winkel-Typ-Erzwingung noch eine globale Bestimmung von s₁₇.

## 2. Welche Koordinaten sind wirklich gemeint?

Die 16 Wortquadrate tragen die Labels

`Q = {0,1,2,3,4,5,6,7,8,10,11,12,13,14,15,16}`.

Quadrat 9 wird nicht im Wortmodell verwendet. Die Kernmenge des SEMI-E1-Charts ist genau

`C = {0,1,3,5,6,7,8,10,11,12,14,15,16}`.

Die 26 geprüften Positionskoordinaten sind x und y dieser 13 Kernquadrate. Zu deren Chartdistanz gehören zusätzlich die 13 Winkeldifferenzen in **Radiant**. Es ist deshalb unzulässig, aus einem reinen Positionsbound ohne Winkelcheck unmittelbar δ < 0,03 zu folgern. Der vorhandene Checker führt beide Teile aus.

Die absoluten Orientierungsrepräsentanten stehen in einem festen, gemeinsam beschrifteten E1-Rahmen. Es gilt

- θ = φ₈;
- r₃₈ = φ₈−φ₃, r₈₀ = φ₀−φ₈, r₃₁₃ = φ₁₃−φ₃, r₄₈ = φ₈−φ₄, r₀₅ = φ₅−φ₀;
- d_q = φ_q für die neun Rahmenquadrate `{1,2,6,10,11,12,14,15,16}`;
- p₇ = φ₇.

Somit beispielsweise φ₅ = θ+r₈₀+r₀₅; maximal zwei relative Winkel addieren sich auf einem Baumpfad. Deshalb verlangt die SEMI-Übergabe die Abschätzung `|θ−θ₀|+2w ≤ 0,03 rad`, nicht nur `|θ−θ₀|+w`.

Die Referenzwinkel sind im verwendeten E1-Rahmen

- θ₀ = **50,1950410202322…°**;
- φ₇⁰ = **36,62378638344659…°**.

39,8049589797678…° ist der Komplementärwinkel `90°−θ₀`. Er darf nicht als θ₀ in diese Tabellen eingesetzt werden, solange Wortnormalen, Labels und Rahmen unverändert bleiben. Einzelnes Falten von Winkeln ist keine erlaubte Änderung der verwendeten Typbedingungen. Ein globales D₄-Symmetrieelement und eine korrespondierende Beschriftung können dagegen zur Wahl des Rahmens verwendet werden.

## 3. Die 19 Zellen sind wesentliche Voraussetzungen

Für jeden gerichteten Link j = A→B gilt Δ_j = z_B−z_A und

`ρ_j = (1 + |cos(φ_A−φ_B)| + |sin(φ_A−φ_B)|)/2`.

Seien N_j die in der Worttabelle aufgeführten Kandidatennormalen und T_j die übrigen Quadratnormalen bis auf Vorzeichen. Der geometrische Typ verlangt **streng**

`|m·Δ_j| < ρ_j` für alle m∈T_j und `n·Δ_j > −ρ_j` für alle n∈N_j.

Zusammen mit echter Nichtüberlappung erzwingt dies wenigstens eine gewünschte Kandidatentrennung `n·Δ_j ≥ ρ_j`. Erst daraus folgen die verwendeten S-/M-Zeilen. Die beiden noch verzweigten Parallelpaare sind b313 und b48; der Checker behandelt alle vier Zweige `00,01,10,11`. Sechs weitere Parallelpaare werden durch gültige gemittelte Zeilen relaxiert.

Der neue Strukturguard vergleicht alle 19 Links einschließlich Endpunkten, Arten, Achsen, Vorzeichen und Transversalachsen exakt mit `baseline-solo/.../code/word.py`; außerdem stimmen SQUARES und die gesamte Baumwinkeltabelle überein. Ein Label-, Vorzeichen- oder 39,8°/50,2°-Konventionsfehler wurde hier nicht gefunden.

**Wichtige Grenze:** Die im LP verwendeten T-/N-Ungleichungen sind nichtstreng. Das ist als Relaxation der strikten Zellvoraussetzungen korrekt. Es beweist aber nicht, dass jede geometrische Packung auf dem **Rand** dieser forcing cells die gewünschten Trenntypen realisiert. An einer Transversalgleichheit kann gerade die ausgeschlossene Transversalnormale trennen. Solche degenerierten Grenztypen dürfen daher nicht allein aufgrund des Replay-Erfolgs in den Satz aufgenommen werden.

Auch die 16 Winkel allein erzwingen die 19 Lagebedingungen nicht. Eine erläuternde Passage im unfertigen TeX sagt verkürzt, die absolute ε-Winkelbox liege in T_loc(B,2ε). Diese Aussage benötigt die Zusatzannahme der forcing cells. Der ausgeschriebene Haupttyp und das Korollar enthalten diese Voraussetzung bereits; sie muss in jeder neuen Kurzfassung erhalten bleiben.

## 4. Header, Referenz und Produktionsparameter

`scope_guard.py` rekonstruiert den Referenzvektor exakt nach dem Produktionsschema aus der eingefrorenen `e1_exact.json`:

- dyadische Rundung der gespeicherten Floatpositionen auf Nenner 2³⁰;
- dieselben fünf Slider-Verschiebungen für Quadrat 2, 4 und 13;
- derselbe gerundete L-Referenzwert;
- identische Reihenfolge der 33 Variablen.

Alle 33 rationalen Referenzeinträge stimmen mit dem verwendeten Header überein. Der gesamte Header ist außerdem identisch mit dem eingefrorenen Header von `data/test_check.jsonl`. Die Datei `e1_exact.json` des Experiments ist hashidentisch zur eingefrorenen gemeinsamen Quelle. Der Checker selbst lädt die exakten Positionsintervalle zusätzlich und addiert die Abweichung zwischen dyadischem Referenzvektor und E1 zu seinem abschließenden Kernbound.

Die Schwelle ist exakt

`UHI = 4675530093604551 / 10^15`,

`Uloc = UHI + 1/1600 = 4676155093604551 / 10^15 = 4,676155093604551`.

Der Guard bestätigt anhand des vom Checker geladenen U-Intervalls `U ≤ UHI < Uloc`. Die primäre `loc.py`-Konstante und der Header verwenden denselben rationalen Wert. Ein verwechseltes U−ε oder eine niedrigere Schwelle liegt nicht vor.

**Absicherung:** Der alte Checkerkommentar bezeichnet die Prüfung „Uloc muss über U liegen“ als informativ, führt sie im Hauptprogramm jedoch nicht als eigenen Guard aus. Das ist für die vorliegenden Daten kein Fehler, könnte bei später verändertem Header aber eine überzogene Folgerung erlauben. Der neue Guard fixiert Uloc ausdrücklich und prüft die Intervallrelation. Ebenso prüft der neue Guard die Übereinstimmung zwischen Tile-Metadaten und tatsächlichen lo/hi-Boxen, positive Boxbreiten und Claim-Klassifikation. Diese Eigenschaften sind wichtig, wenn Tabellen aus den Metadaten statt aus den wirklich geprüften Boxen erzeugt werden.

## 5. Endpunkte, Raster und tatsächliche Deckung

Die Produktion hat exakt ein 9×13-Raster:

- θ-Mittelpunktsverschiebungen −1, −3/4, …, 1 Grad;
- φ₇-Mittelpunktsverschiebungen −3/2, −5/4, …, 3/2 Grad;
- halbe Kachelbreite jeweils a = 1/8°;
- alle 14 steifen Parameter liegen in `[-1/4°,1/4°]`.

Die gemeinsamen Rasterzentren cθ und c₇ sind rationale, auf 2⁻²⁴ Grad gerundete E1-Winkel; die **tatsächlichen** lo/hi-Werte sind maßgeblich. Alle 117 Schlüssel sind eindeutig, vollständig und konsistent. Die Winkelkacheln sind geschlossen; benachbarte Kacheln überlappen auf der gemeinsamen Kante. Es gibt daher keine durch die Rasterteilung verursachten offenen Zwischenstreifen. Das ist von den offenen geometrischen forcing cells zu unterscheiden.

74 Kacheln tragen gültige Claims. Die 43 übrigen Kachel-Inneren werden hier nicht gedeckt; einige ihrer Randpunkte können zugleich in einer benachbarten bestätigten Kachel liegen. „43 offen“ bedeutet nicht, dass jeder Randpunkt dieser Kacheln unbewiesen wäre, und erst recht nicht, dass dort eine bessere Packung existiert.

### Besonders einfacher neuer Teilbereich

28 der 30 LOCAL-Kacheln bilden ohne Lücken das geschlossene Rechteck

`θ ∈ [cθ−3/8°, cθ+5/8°]`,

`φ₇ ∈ [c₇−7/8°, c₇+7/8°]`,

jeweils mit dem steifen Fenster 1/4°. Es sind die vier θ-Mittelpunkte −1/4, 0, 1/4, 1/2 und die sieben φ₇-Mittelpunkte −3/4 bis 3/4. Alle 28 tragen im vollständigen Replay einen LOCAL-Erfolg. Die zwei zusätzlichen LOCAL-Kacheln liegen bei den Mittelpunktverschiebungen `(−1/2,−3/4)` und `(−1/4,−1)` Grad.

**Absolutwinkel-Korollar.** Wenn alle 16 Wortorientierungen im festen E1-Rahmen höchstens **1/8° = π/1440 rad ≈ 0,00218166 rad** von ihren E1-Winkeln abweichen und sämtliche 19 strikten forcing cells erfüllt sind, gilt der bedingte Ausschluss L<U. Denn die fünf relativen Blockwinkel sind dann höchstens 2·1/8° = 1/4°, die Rahmenwinkel höchstens 1/8°. Die echten θ₀-/φ₇⁰-Intervalle ±1/8° liegen innerhalb des obigen größeren Rechtecks; der Guard prüft das rational mit rigorosen E1-Winkelintervallen. Die dyadische Mittelpunkt-Rundung verursacht daher keine Randlücke.

Es wäre ungenau, dafür nur die zentrale Kachel zu nennen: Ihre Mitte ist gerundet, sodass das genau um den echten algebraischen E1-Winkel zentrierte ±1/8°-Intervall eine winzige Seite überragen kann. Der Nachweis über die größere bestätigte Vereinigung löst dies ohne Verkleinerung von ε.

## 6. Übergabe an SEMI-E1: 0,03 genügt, 0,034 nicht automatisch nutzen

SEMI-E1 definiert die Chartdistanz als Supremum über Positionsabweichungen in Längeneinheiten und repräsentativen Winkeldifferenzen in Radiant der 13 Kernquadrate, minimiert über globale D₄-Symmetrien und injektive Beschriftungen. Der hier verwendete konkrete Rahmen und die feste Wortbeschriftung liefern eine zulässige Wahl, daher `δ(P) ≤ δ_id(P)`.

Der le5a-Checker bestätigt für jede LOCAL-Kachel alle 26 Positionsabweichungen **streng kleiner als 3/100**, einschließlich Referenzrundung. Zusätzlich bestätigt er die drei Winkelbedingungen

`|θ−θ₀|+2w ≤ 0,03 rad`, `|φ₇−φ₇⁰| ≤ 0,03 rad`, `w ≤ 0,03 rad`.

Damit gilt `δ_id(P) ≤ 3/100`. Für L<U kann P unverändert als Packung in `[0,U]²` betrachtet werden; es wird **nicht skaliert**. Theorem C von SEMI-E1 schließt eine bessere Packung innerhalb dieses Charts aus. STRUT-4/SLIDE-4 und die übrigen Voraussetzungen werden dabei aus den bestehenden, dort als entlastet dokumentierten Sätzen übernommen; diese großen Beweise wurden hier nicht erneut auditiert.

Die spätere SEMI-Erweiterung auf `17/500 = 0,034` existiert im übernommenen Text. Sie ist für die vorliegenden 74 Claims **nicht erforderlich**. Die 43 Noclaims dürfen nicht allein durch eine Änderung ihrer Claim-Flags oder der gedruckten Radiuszahl in Erfolge umgewandelt werden. Dazu wären ein angepasster, erneut überprüfter Lokalisierungschecker und eine explizite Übergabe an den erweiterten Satz nötig. Eine neue Rechnung könnte einige der bisher zwischen 0,03 und 0,034 liegenden Schranken nutzbar machen; das ist hier nicht nachgewiesen.

Der gedruckte globale „worst core 0.029253“ ist auf sechs Nachkommastellen gerundet. Die sichere Hauptaussage lautet `<0,03`, wie intern exakt geprüft. Wer eine zusätzliche Dezimalschranke nennen will, muss die Druckrundung berücksichtigen; `≤0,029253` folgt aus dieser Ausgabe allein nicht. `≤0,029254` wäre aus der sechsstelligen Rundung konservativ ableitbar, ist für die Übergabe aber unnötig.

## 7. Aktive Fehlersuche: Befunde und Nichtbefunde

**Keine tragende Inkonsistenz gefunden** bei den hier untersuchten Schnittstellen: Referenz, Uloc, Winkelkonvention, Variablenreihenfolge, Kernlabels, 19 Linktabellen, vier Zweige, Rastergrenzen und Übergabe an Radius 0,03 stimmen für die vorliegenden Daten zusammen.

Folgende Dokumentations-/Verwendungspunkte müssen dennoch korrigiert oder ausdrücklich erhalten werden:

1. **74 statt 117.** ALL CLAIMED VERIFIED darf nur die markierten Claims bezeichnen. Die 43 Fehlversuche sind keine Widerlegungen des mathematischen Satzes und keine Deckung.
2. **Strikte forcing cells.** Sie dürfen in Kurzfassung oder Absolutwinkel-Korollar nicht verschwinden. Die TeX-Abkürzung „absolute ε-box lies in T_loc“ braucht sie ausdrücklich.
3. **Offene Zellränder.** Geschlossene Winkelboxen erweitern die offenen geometrischen Zellen nicht automatisch zu ihren Abschlüssen.
4. **Headerguard.** Der historische Checker erzwingt Uloc>U nicht selbst; der neue Strukturguard tut dies für diesen Replay.
5. **Tabellenanker.** Kachelmetadaten werden im historischen Checker nicht vollständig mit lo/hi abgeglichen. Der neue Guard schließt diese Statement-/Zertifikat-Verwechslung für alle 117 Records aus.
6. **Unfertiges TeX.** Der historische Text enthält noch generierte Platzhalter/Tabellenreferenzen. Sein angekündigter allgemeiner WCORE-Chartbound sollte aus `max(Positionbound, Winkelbound)` erzeugt werden, nicht automatisch nur aus Positionswerten. Die schwächere und ausreichende Aussage `δ_id ≤0,03` ist unmittelbar verifiziert.
7. **Kleine Beweistextkorrektur im geerbten Merge-Lemma.** Bei r=0 ist die im S1.6-Beweis geschriebene Zwischenrelation `>`, die aus einem mit |sin(r/2)| multiplizierten strikten Zellbound gewonnen wird, nur `≥`. Der behauptete schwache Schluss `n_m·Δ ≥ cos(r)/cos(r/2)` bleibt richtig; es entsteht kein Fehler der verwendeten Zeile. Den strengeren Zwischenschritt sollte man nicht als eigenständigen strikten Satz zitieren.
8. **Minimierendes D₄/Labelpaar.** Theorem C spricht vom minimierenden Rahmen/Labelpaar. Der kurze le5a-Beweis formuliert anschließend so, als müsse dies genau die vorherige Wortbeschriftung sein. Das ist nicht nötig: die ausdrücklich im SEMI-Satz enthaltene „kein L<U“-Folgerung liefert den Ausschluss unabhängig davon. Eine saubere neue Darstellung verwendet direkt diese Folgerung.

Die geometrischen LP-/Intervallableitungen des Checkers wurden gelesen, aber hier nicht Zeile für Zeile als neue unabhängige Implementierung reproduziert. Dieser Bericht beansprucht einen Schnittstellen- und Deckungs-Audit, keine vierte vollständige arithmetische Vertrauensbasis.

## 8. Neue leichte Prüfartefakte

- `experiments/e1-angular-replay/scope_guard.py`: nur lesende Struktur-/Schnittstellenprüfung; schreibt ausschließlich ihre eigene JSON-Zusammenfassung neben das Skript.
- `experiments/e1-angular-replay/scope_guard.json`: PASS, Header-/Referenz-/Link-/Rasterprüfung, Uloc-Relation, 1/8°-Deckung, Counts, Inputhashes.

Laufzeit ungefähr 3,8 Sekunden. Fünf absichtlich manipulierte In-Memory-Eingaben wurden abgewehrt: verändertes Uloc, veränderte Referenz, fehlende Kachel, Claim-Promotion und umgekehrte Winkelbox. Diese Kontrollen testen die ergänzten Scope-Guards; sie ersetzen nicht die mathematischen Negativkontrollen des ursprünglichen Checkers.

## 9. Konkretes nächstes mathematisches Stück

Zuerst die nun präzise bestätigte Vereinigung samt Bedingung der 19 forcing cells in ein neues Resultat übernehmen. Danach zwei getrennte Optionen:

- den bestehenden 0,03-Ansatz auf ausgewählten Noclaims mit feineren `(θ,φ₇)`-Boxen fortsetzen;
- die exakt bereits berechneten Bounds in `(0,03,0,034]` durch einen ausdrücklich auf 17/500 umgestellten Checker prüfen und anschließend den erweiterten SEMI-Satz korrekt anwenden.

Keine dieser Optionen löst die globale Frage, warum jede mögliche Packung die 19 forcing cells erfüllen muss. Dieser Typ-Erzwingungsschritt bleibt eine eigene, deutlich größere offene Aufgabe.
