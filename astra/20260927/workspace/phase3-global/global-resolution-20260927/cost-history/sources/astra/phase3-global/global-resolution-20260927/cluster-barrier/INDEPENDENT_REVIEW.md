# Unabhängiger Replay und präzise Reichweite der Vierercluster-Barriere

Datum: 27.09.2026. **PASS: sämtliche C(17,4)=2380 Viererunterklassen besitzen den angegebenen exakten Packungszeugen.** Unabhängiger Standalone-Checker `independent_check.py`, ausschließlich Python-Standardbibliothek, 1,146612 CPU-Sekunden. Kein Import von `produce.py`, des Solvers oder der E1-Referenzgeometrie. Der Herstellerlauf und sein `minimum_margin` sind für die Annahmeentscheidung nicht maßgeblich.

Die Familie ist fest gebunden an SHA-256 `53b3ffce029ba12536f1516092cae241bbdbdedf06e94ff72688b167931ec5a9`. Die tatsächliche Zeugenliste hat SHA-256 `8708b36e6147f6d3de974c33a16ae501adde3aa186bc8512de115262d97719ed`. Receipt: `INDEPENDENT_CHECK.json`.

## Tatsächlich geprüfte Geometrie und Deckung

Der Checker rekonstruiert L=467/100, das gesamte 6×6-Gitter und die vier geschlossenen Halbwinkelintervalle aus rationalen Konstanten. Er prüft 17 verschiedene räumliche Tileindizes, die Labels 0 bis 16, das korrekte Literalencoding, die angegebenen räumlichen Boxen und jeden festen rationalen t-Wert in seiner Winkelklasse. Die E1-inspirierte Herkunft ist für den Satz unerheblich; die explizit gepinnte Familie ist die ganze Voraussetzung.

Für jeden Zeugen werden die vier rationalen Vertices jedes Quadrats neu aufgebaut und gegen alle Containerwände geprüft. Die Zentren müssen in ihren jeweiligen geschlossenen Tiles liegen. Nichtüberlappung wird unabhängig über die Projektionen aller Vertices auf die vier SAT-Normalen geprüft; eine nichtstrikte Trennung reicht und erlaubt Randkontakt. Die Normierung cos²+sin²=1 wird exakt geprüft. Dies verifiziert vollständige Einheitsquadrate, keine Kerne und keine lineare äußere Relaxation.

Die registrierte Familie muss exakt die lexikografische Liste aller 2380 Viererunterklassen enthalten. Die Zeugenliste muss jede dieser Unterklassen genau einmal enthalten; zusätzliche, fehlende oder doppelte Unterklassen werden verworfen.

Elf negative Kontrollen wurden abgelehnt: Containerverletzung, kollabierte Zentren, falsche Punktdimension, NaN, doppeltes Label, doppeltes Tile, falsche Winkelklasse, falsche räumliche Box, unvollständige Familienliste, doppelter und fehlender Zeuge. Zusätzlich wird ein exakter Kanten-/Wandkontakt zweier Quadrate akzeptiert und eine Überlappung von 10^-20 abgewiesen. Insgesamt 13 erfolgreiche Kontrollen. Der Checker verwendet für seine Bedingungen explizite Fehler statt durch `-O` deaktivierbarer Assertions.

## Der bewiesene methodische Satz

Sei A die festgelegte Belegung der 17 räumlichen Tiles mit ihren Winkelklassen. Betrachte ausschließlich Nogoods der Form „diese höchstens vier **positiven Belegungsliterale** können nicht gleichzeitig vorliegen“, deren Gültigkeit durch die Unmöglichkeit der entsprechenden **isolierten Teilpackung** mit denselben Containment-/Tile-/Winkelbedingungen begründet ist.

Jede Viererteilmenge von A ist nach dem Replay realisierbar. Jede kleinere Teilmenge ist ebenfalls realisierbar: Man erweitert sie zu einer Viererteilmenge und entfernt aus deren Packungszeugen die übrigen Quadrate. Folglich enthält A kein gültiges Nogood dieser Art. Auch eine vollständige Bibliothek aller solcher Nogoods lässt A als diskreten Kandidaten zu.

Zusammen mit gewöhnlichen diskreten Zuordnungsbedingungen – 17 belegte unterschiedliche Tiles und jeweils genau eine Winkelklasse – ist A ein Modell dieser Relaxation. Logisch korrekte SAT-Schlussfolgerungen allein können ein Modell ihrer Prämissen nicht widerlegen. Daher kann auch beliebig lange logische Ableitung aus **genau diesen** Voraussetzungen A nicht ausschließen.

## Wichtige Einschränkung gegenüber einer zu weiten Formulierung

Der Satz gilt **nicht für beliebige gültige Klauseln mit höchstens vier Literalen im vollen 17er-Problem**. Eine geometrisch mögliche Viererpackung kann nicht zu 17 Quadraten erweiterbar sein. Ein zusätzlicher globaler Satz über diese Nicht-Erweiterbarkeit könnte ein kurzes, sogar unäres Nogood rechtfertigen. Die Wortzahl/Literalzahl allein charakterisiert die Barriere daher nicht; entscheidend ist die alleinige Ableitung aus isolierter Teilpackungsunmöglichkeit.

Ebenso nicht ausgeschlossen sind feinere räumliche oder Winkelklassen, gekoppelte stetige Konsistenzvariablen, größere Cluster, globale Kapazitäts-/Ladungsungleichungen, kontaktbasierte Strukturtheoreme und uniform geprüfte Minimiererausschlüsse. Die Zeugen verwenden für verschiedene Viererteilmengen im Allgemeinen unterschiedliche Zentren. Es existiert dadurch keine nachgewiesene gemeinsame 17er-Packung. Die Aussage ist weder ein Gegenbeispiel zur Kandidatenoptimalität noch ein neuer s₁₇-Bound.

Reproduktion aus diesem Ordner:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 independent_check.py
```

Der Lauf besitzt ein CPU-Limit von 28/30 Sekunden und schreibt nur `INDEPENDENT_CHECK.json`.
