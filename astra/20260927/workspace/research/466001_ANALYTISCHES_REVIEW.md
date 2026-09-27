# Begrenztes analytisches Review des öffentlichen 4.66001-Pakets

Datum: 27.09.2026. Geprüfter Stand: Kleddamag/17-squares-certified-bound, Commit `57519bb74085157cb7047ae94c599bce4a006430`, Paket `bounds/4.66001/`. Zertifikat SHA-256 `280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5`.

**Ergebnis: Bei der zeilenbezogenen Prüfung der mathematischen Reduktion und der entscheidenden Geometrie-/Budgetroutinen fand ich keine blockierende Lücke für dieses feste Zertifikat.** Eine unabhängig geschriebene exakte Teilprüfung bestätigt Budget, absolute Möbiussumme und alle Kernmargen. Die vollständige Zentrumsabdeckung ist weiterhin die Verpflichtung des separat vom Root-Agenten ausgeführten vollständigen Python-/Node-Replays. Dieses Review ist keine externe menschliche Begutachtung und keine vollständige formale Verifikation.

## Gelesene Quellen und Code

Gelesen wurden [PROOF.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/PROOF.md), [METHOD.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/METHOD.md), beide Frontends, `verify.py`, `controls.py` sowie `global_src/exact_general.py`, `boolean_rule.py`, `integer_sweep.py`. Lokale bytegetreue Kopien befinden sich unter `public-kleddamag/bounds/4.66001/`.

## 1. Skalierung und strikter Schluss

Aus 17 Einheitsquadraten im Behälter der Seite `S=466001/100000` entstehen durch Skalierung 17 Elternquadrate der Seite `A=461300/466001` im Behälter `L=4613/1000`. Die Identität `L/A=S` ist exakt und wird vom Launcher gegen den Zielwert geprüft. `validate()` allein prüft diese Normalisierungsidentität nicht; für den bereitgestellten Launcher ist sie jedoch eine explizite Voraussetzung.

Ein Ausschluss einer Packung bei S beweist zunächst nur Nichtzulässigkeit dieses Wertes. Der Übergang zu `s(17)>S` ist berechtigt: Zentren liegen im kompakten Behälter, Orientierungen können modulo π/2 in einem kompakten Intervall repräsentiert werden. Enthaltensein ist abgeschlossen. Paarweises Nichtüberlappen der Inneren ist ebenfalls abgeschlossen: Ein im Grenzwert vorhandener innerer Schnitt enthält einen Punkt mit positivem Abstand zu beiden Rändern und bliebe bei hinreichend kleinen Perturbationen bestehen. Alternativ ist Nichtüberlappen eine endliche Disjunktion abgeschlossener Separationsachsenbedingungen. Das Infimum wird deshalb erreicht; ein nicht erreichbarer offener Grenzfall bei S entsteht nicht.

## 2. Winkeldeckung und Kerne

Mit `t=tan(θ/2)` gibt `trig(t)` exakt rationale Werte `(cos θ,sin θ)`. Der Validator fordert eine Kette mit Start 0, `a==cursor`, `a<b<1` und strikt positivem B<A. Der Endtest `cursor²+2cursor>1` ist äquivalent zu `cursor>√2−1`, weil cursor positiv ist. Damit wird θ bis über π/4 abgedeckt. Vollständige D4-Orbits des Ladungsfunktionals und die Symmetrie des Containers reduzieren alle weiteren Orientierungen darauf. Das ist keine Annahme, alle 17 Quadrate hätten denselben Winkel: Jedem Quadrat wird separat ein Intervall zugeordnet.

Für die relative Drehung δ zwischen Kern und Eltern gilt der Stützbedarf `B(cos δ+|sin δ|)`. Der Code prüft an beiden Endpunkten `dot>0` und `dot>=|cross|`. Daraus folgt |δ|≤π/4 an den Endpunkten und wegen der monotonen Winkelparametrisierung im ganzen Intervall. Auf diesem Bereich wächst `cos|δ|+sin|δ|` mit |δ|, dessen Maximum an einem Intervallende liegt. Die positive Differenz `A−B max(endpoint support)` sichert somit die strikte Enthaltenheit für **jeden** Winkel des Intervalls.

Der Code verlangt nicht ausdrücklich t=(a+b)/2 oder a<t<b. Für die obige Ableitung ist das nicht nötig; die Endpunkt-Spannenkontrolle genügt. Das konkrete Zertifikat erfüllt zusätzlich a<t<b für alle 2.168 Einträge, was unabhängig nachgerechnet wurde.

Die legale Zentrenmenge bei Winkel θ ist `[rθ,L−rθ]²` mit `rθ=A(cos θ+sin θ)/2`. Auf [0,π/2] ist cos θ+sin θ konkav, daher ist sein Minimum auf jedem Intervall am Rand. Mit dem kleineren Endwert r wird die Menge legaler Zentren konservativ **vergrößert**. Die zusätzliche Bedingung `B(cos θt+sin θt)/2<=r<L/2` macht die erzeugte Kern-Zentrenhülle nicht leer und im Container liegend. Sie verengt keine zulässige Elternposition.

## 3. Globale Budgets und Symmetrie

Ein Punkt kann in höchstens einem geschlossenen Kern liegen, da die Kerne strikt in den paarweise disjunkten Elterninneren liegen. Das rechtfertigt Punktbudget eins trotz erlaubter Randkontakte der Eltern.

Eine Schwellenregel auf verschiedenen Sites mit positiven Koeffizienten a_i benötigt pro erfolgreichem Kern mindestens k Ressourcen. Disjunkte Kerne verwenden disjunkte Site-Mengen; daher können höchstens floor(sum a_i/k) Kerne erfolgreich sein. Ein Intersecting-Rule-Feature hat Budget eins, weil je zwei Gewinnerteilmengen einen Site gemeinsam haben. Der Code prüft tatsächliche Masken, Positivität, Eindeutigkeit und paarweises Schneiden einschließlich identischer Masken. Überlappung von Sites zwischen verschiedenen Features ist unschädlich: Jedes Feature liefert separat eine gültige Ungleichung; ihre nichtnegative gewichtete Summe bleibt gültig.

`expand()` rekonstruiert die Punktorbits, prüft globale Site-Eindeutigkeit und die vollständigen Symmetrieorbits der Features. Bei Schwellen werden Sites zusammen mit den zugehörigen Koeffizienten kanonisiert; bei Gewinnerregeln wird die Reihenfolge erhalten, weil die Bitmasken darauf Bezug nehmen. Symmetrische Mehrfachbilder werden innerhalb eines Orbits dedupliziert. Weitere gleichartige Features würden nur weitere separat gültige Summanden erzeugen.

## 4. Rechteckereignisse und kontinuierliche Zentrumsabdeckung

In den gedrehten Koordinaten ist die Menge von Zentren, deren Kern eine feste Site-Menge enthält, die Schnittmenge achsenparalleler Rechtecke. `geometry()` bildet sie als `[max u_i−h,min u_i+h] × [max v_i−h,min v_i+h]`. `C=q²−p²`, `S=2pq`, `R=q²+p²` und der gemeinsame ganzzahlige Maßstab vermeiden Rundung der Koordinaten vollständig. Dieselbe Transformation wird auf die Zentrenhülle angewendet.

Die Sweep-x-Liste enthält sämtliche Rechteckkanten sowie alle Polygonvertex-x-Werte. In jedem offenen Streifen liegen daher zwei feste Polygonkanten. Ihre vier Endwerte begrenzen die gesamte Polygonhöhe im Streifen; deren globales Minimum/Maximum liefert eine rechteckige Überdeckung, keine Unterdeckung. `floor`/`ceil` mit bisect vergrößern die abgefragte y-Zellmenge bei Bedarf. Das kann den zertifizierten Mindestwert verschlechtern, aber keine echte zulässige Zelle auslassen.

Die Ereignisse werden an einer x-Koordinate vollständig verarbeitet, bevor der folgende offene Streifen ausgewertet wird. y-Indizes repräsentieren offene Zellen zwischen benachbarten Endpunkten. Dadurch ist der Rechteckstatus dort konstant. Die signierten Möbiussummen ergeben auf diesen Zellen exakt die ursprünglichen Booleschen Einfangregeln.

## 5. Der subtile Randfall: signierte Expansion und degenerierte Rechtecke

`geometry()` verwirft Rechtecke ohne positives Inneres; der Sweep besucht auch keine isolierten Ereignislinien. Das wäre für eine beliebige signierte Funktion unzulässig. Hier kann es durch die **ursprüngliche monotone Ladung** gerechtfertigt werden, nicht durch die Vorzeichen der expandierten Terme.

Begründung: Für einen festen Grenzpunkt der Zentrenhülle ist jede dort nicht eingefangene Site auch in einer ausreichend kleinen Umgebung nicht eingefangen, da es nur endlich viele Sites gibt und die Einfangregion geschlossen ist. Die Einfangmenge eines nahen generischen Zentrums ist deshalb eine Teilmenge der Einfangmenge am Grenzpunkt. Alle ursprünglichen Features sind monoton und haben nichtnegative Gewichte. Die Ladung am Grenzpunkt ist somit mindestens die eines solchen nahen Zentrums. Die Zentrenhülle hat wegen r<L/2 positives Inneres; jeder Randpunkt ist durch generische innere Punkte approximierbar. Ein unterer Wert auf allen offenen Zellen genügt daher auch auf dem Rand.

Das legitimiert insbesondere das Weglassen degenerierter Rechtecke in der **offenen** Zellberechnung. Es legitimiert nicht pauschal das Weglassen von Randfällen bei anderen signierten Zertifikaten. Die zitierte Monotonie muss auf dem unexpandierten Feature-System beruhen; das vorliegende System erfüllt sie.

## 6. Exakte Arithmetik und Overflow

Geometrische Vergleiche bleiben in Python bei beliebig großen Integern/Fractions und in JavaScript bei BigInt-Rationalen. Sweep-Ladungen werden hingegen in NumPy/Numba int64 und JavaScript Float64Array gespeichert. Float64 ist hier nur als exakter kleiner Ganzzahlspeicher zulässig.

Eine unabhängige direkte Inklusions-Exklusionsrechnung bestätigt für das konkrete Zertifikat die absolute Summe aller expandierten gewichteten Terme `176068035720`, deutlich unter 2^50. Jeder aktive Rechteckterm trägt höchstens einmal zu einer Zellladung bei. Segmentbaum-Lazywerte sind Summen aktiver Updates; identische Rechtecke werden mit derselben Baumzerlegung hinzugefügt und entfernt. Die Schranke begrenzt daher auch die Zwischenwerte. Beim Python-Abfragesentinel 2^60 bleibt selbst nach Addition negativer Lazywerte ein großer Abstand zu jedem realen Ladungswert; int64 läuft nicht über. JavaScript verwendet Infinity als Sentinel.

Die JavaScript-Implementierung wandelt einzelne Gewichte früh nach Number um, bevor die globale Schranke geprüft wird. Als allgemeiner adversarial-input-Checker wäre diese Grenze gründlicher zu härten: späteres BigInt(Number(...)) könnte bei extremen fremden Eingaben bereits verlorene Bits nicht rekonstruieren. **Für dieses feste Zertifikat ist das kein Fehler**: Unabhängig gelesen sind alle Featuregewichte höchstens 24870028, Koeffizientensummen höchstens 10 und Regelgrößen höchstens 10. Alle relevanten Konversionen und Booleschen Zwischenwerte sind daher exakt. Der Python-Pfad prüft die absolute Schranke vor dem int64-Sweep.

## 7. Eigenständige exakte Teilprüfung

Die separat geschriebene Standardbibliotheksprüfung nutzte Fractions und direkte Summen über alle Teilmengen (kein Import aus den publizierten Kernen, kein identischer iterativer Möbiustransform). Resultat in `466001-independent-budget-core-audit.json`:

- 20.856 physische und 20.856 eindeutige Sites.
- 86 verschiedene Feature-Regeltypen; Budget M exakt 17.000.402.008.
- Absolute Summe der Möbiusterme exakt 176.068.035.720 < 2^50.
- Alle 2.168 Intervalle lückenlos; Endhalbwinkel 207107/500000 > √2−1.
- Jede strikte Kernmarge positiv; kleinste Marge sogar >1/10^10.
- Zielidentität L/A = 466001/100000 exakt.

Die Prüfung bestimmt **nicht** Γ neu und ersetzt den vollständigen Sweep nicht. Sie prüft außerdem nicht sämtliche Featureorbits mit einer eigenen Symmetrieroutine; dafür wurden Quellcode und Übernahmebedingung analysiert und die Paketkontrollen separat angesetzt.

## 8. Verbleibende Grenzen und Schluss

Die beiden vollständigen Implementierungen verwenden dieselbe geometrische Ereignissweep-Idee; übereinstimmende Ergebnisse schließen gemeinsame Modellfehler nicht logisch aus. Die analytischen Transferpunkte wurden oben deshalb separat begründet. Ein unabhängiger Intervall-Branch-and-Bound oder eine formale Gesamtverifikation wären zusätzliche Sicherungen, sind aber keine hier behaupteten Resultate.

`controls.py` prüft alle aktiven endlichen Booleschen Regeltypen, aber nur vier Winkelintervalle mit einem direkten Akkumulator gegen den Segmentbaum. Diese Stichprobenkontrolle ist ergänzend. Ausschlaggebend sind der vollständige Sweep aller Intervalle, die hier überprüfte Reduktion und die Ganzzahlschranken.

Wenn der frische vollständige Lauf die publizierten Werte für Γ und M reproduziert, stützen dieses Review und die Rechnungen die konkrete Aussage `s(17)>4.66001`. Daraus folgen weder Bidwell-Optimalität noch 4.67 noch eine bessere Packung. Ein Fehler des geprüften Pakets ist in diesem begrenzten Review nicht festgestellt worden.
