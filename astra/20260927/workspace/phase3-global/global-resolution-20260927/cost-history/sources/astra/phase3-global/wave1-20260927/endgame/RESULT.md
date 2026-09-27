# W1 ENDGAME: ausführbare Scopeübergabe und echte R034-Blockade

## Resultat

Ein neuer ausführbarer Standardbibliothekschecker `inclusion.py` prüft die **gesamte geschlossene Posebox** gegen den importierten SEMI-E1-Satz C bei Radius 3/100. Die neue Pilotmessung benötigt etwa 0,08 Prozess-CPU-Sekunden. 21 vorab definierte synthetische Kontrollboxen ergeben 7 ACCEPTED, 4 REJECTED und 10 UNRESOLVED; acht fehlerhafte Eingaben und drei strikte-Zell-Grenztests werden wie erwartet behandelt.

**Das ist Infrastrukturvalidierung, kein neuer globaler Deckungsgewinn.** Es wurden bisher keine echten Masterblätter übergeben; entsprechend sind null zuvor offene globale Blätter geschlossen worden. Die reale frühere R034-Restkachel wurde als zusätzliche Scopeprobe aus ihren eingefrorenen exakten Lokalisierungsschranken ausgewertet und bleibt offen.

## Genau importierter Satz

Geprüft wurden die endgültige `semi_e1.tex`, insbesondere Definition des Charts und Theorem C, sowie `slide4status.tex` und die geerbte unabhängige SEMI-Review. Nicht verwendet wird der ältere `semi_e1_v1_draft.tex`, dessen SLIDE-4-Status noch offen steht. Die endgültige Datei und der Statuszusatz dokumentieren die Entlastung durch TF/SLOT, STRUT-4 und SLIDE-4. Dieses Pilotexperiment rechnet diese großen Beweispakete nicht neu; die Abhängigkeit bleibt im Ergebnis ausdrücklich als importierte Beweiskette genannt und durch Inhalts-Hashes fixiert.

Der Chart prüft 13 Kernquadrate `{0,1,3,5,6,7,8,10,11,12,14,15,16}`, jeweils x,y und Winkel, somit 39 Koordinaten. Die vier übrigen Quadrate `{2,4,9,13}` bleiben unbeschränkt bis auf die Voraussetzung einer echten Packung von **17** Quadraten. Sie dürfen nicht aus dem geometrischen Problem entfernt werden; ihre Lokalisierung wird durch die importierten Endspieltheoreme geliefert.

Der hier freigegebene Radius ist ausschließlich **3/100**, obwohl ein gesonderter geerbter Satz bis 17/500 existiert. Eine Eingabe, die den Radius ohne anderen Vertrag auf 17/500 umschaltet, wird vom Guard zurückgewiesen. Das ist keine Behauptung gegen den größeren Satz, sondern die bewusst kleine explizite Schnittstelle dieses Piloten.

Die feste Wahl ist g=id und die angegebene injektive Labelzuordnung. Zentrumabstände werden gegen die **exakte E1-Referenz** im ursprünglichen Containerkoordinatensystem geprüft, ohne Skalierung und ohne freie Translation. Ein anderer gemeinsamer D4-Rahmen muss vor der Übergabe nachweislich transformiert werden. Der Mindestabstand über alle Rahmen/Labelings ist höchstens dieser eine geprüfte Abstand; deshalb reicht die feste Wahl für die Ausschlussfolgerung L≥U.

## Exakte Umsetzung

Alle Eingabeendpunkte sind rationale Zahlen oder beim oberen Containerendpunkt die ausdrücklich algebraische Markierung `U`. Der E1-Loader evaluiert die gepinnten rationalen Polynome auf dem bekannten isolierenden Wurzelintervall und rundet nach jeder Operation nach außen auf 160 Binärstellen. Eingabefloats werden nicht verwendet.

Winkel werden als Master-Halbwinkel t∈[0,1] eingelesen. Für den exakten Referenzhalbwinkel r gilt d=|t−r|/(1+tr)=tan(|θ−φ|/2). Die zwei tatsächlich quadratäquivalenten Repräsentanten liefern Halbwinkeldistanzen d und (1−d)/(1+d). Aus z−z³/3≤atan(z)≤z folgen rein rationale Schranken für den Abstand modulo π/2. Das ist nur eine Vierteldrehung desselben Quadrats, keine individuelle Reflexion oder Komplementärwinkelfaltung. Ein ungeteiltes Intervall [0,1] wird nicht angenommen, nur weil beide Endpunkte denselben Achsenwinkel repräsentieren. Die 39,8°/50,2°-Komplementärfalle wird ausdrücklich zurückgewiesen.

ACCEPTED bedeutet: Jede tatsächliche 17-Quadrat-Packung innerhalb der **gesamten** Box erfüllt die Voraussetzungen des importierten Endspiels und somit L≥U. Es bedeutet weder, dass die Box eine echte Packung enthält, noch dass die gesamte Masterdomäne von diesen Boxen gedeckt ist. REJECTED bedeutet ausschließlich, dass eine Koordinate für die ganze Box außerhalb des festen Identitätscharts liegt. Andere D4-/Labelrahmen können weiterhin helfen; REJECTED ist niemals UNSAT. UNRESOLVED bedeutet, dass die ganze Box nicht eingeschlossen werden konnte.

## Geschlossene Ränder und offene Wortzellen

Zwei synthetische Kinder einer angenommenen Positionsbox enthalten beide ihren gemeinsamen Splitrand; ihr exakter Vereinigungscheck gelingt und beide vollständigen Kinder werden angenommen. Eine exakte rationale Positionsgrenze bei Abstand 3/100 wird angenommen, ein Abstand 3/100+10^-9 wird zurückgewiesen. Eine außen um einen nicht rationalen Referenzwert aufgespannte nominale ±3/100-Box wird vorsichtig UNRESOLVED, wenn die zusätzliche Referenzintervallbreite den Radius übersteigt.

Der direkte SEMI-Chart benötigt nicht zusätzlich die 19 offenen forcing cells des Wortmodells. Diese werden somit weder als globale Eigenschaft vorausgesetzt noch heimlich geschlossen. Die gesonderte rationale Kontrolle zweier achsenparalleler Einheitsquadrate mit Zentrenverschiebung Δ=(0,1) zeigt die Falle: Die Transversalnormale trennt mit Gleichheit; die gewünschten horizontalen Kandidatennormalen trennen nicht. Der abgeschlossene Ersatz |Δ_y|≤1 wäre erfüllt, die benötigte strikte Bedingung |Δ_y|<1 nicht. Der Scopechecker verweigert diesen offenen Worttransfer korrekt. Dies ist eine gezielte Scopekontrolle, keine neue Verifikation aller 19 E1-Zellen.

## Reale R034-Restkachel: exakte Blockade der bisherigen Hüllenübergabe

Die aus `experiments/e1-pocket-pilot` übernommenen `R034_TRACE.json` und `R034_HEADER.json` sind gepinnt. Für jede Kernkoordinate wurde die echte LP-Hülle `[ref_LP−W, ref_LP+W]` gebildet und gegen die unabhängig ausgewertete E1-Referenz geprüft. Kein LP oder alter Sweep wurde erneut gerechnet.

Das maximale naive W liegt ungefähr bei **0,0307739153** und damit unter 0,034. Die LP-Referenzverschiebung darf jedoch nicht weggelassen werden. Die äußere Hülle von Quadrat14, x, reicht ungefähr **0,0554524647** von E1 weg. Ein rationaler **Endpunkt dieser abgeschlossenen Hülle** wurde neu als Gegenzeuge ihrer Inklusion gespeichert: Sein gesamtes rigoroses Abstandsintervall liegt strikt über 17/500. Damit ist nicht nur die gewählte Intervallrechnung zu schwach; die verfügbare rechteckige Hülle selbst ist kein Teil des 0,034-Charts.

Dieser Gegenzeuge ist eine Koordinate einer äußeren Hülle, **kein Zeuge einer tatsächlichen besseren Packung**. Zusätzliche Korrelationen oder stärkere Lokalisierung könnten die echte zulässige Teilmenge noch ins Endspiel überführen. Der bestehende rechteckige Übergang reicht nicht. Ergebnis: eine reale zuvor offene Probe, null neu geschlossene reale Blätter.

## Reproduktion und Artefakte

```sh
PYTHONDONTWRITEBYTECODE=1 python3 run_pilot.py
PYTHONDONTWRITEBYTECODE=1 python3 inclusion.py cases/radius_29_1000_narrow_angles.json
```

`TASK.md` fixiert die Pilotfamilien vor der Rechnung. `cases/` enthält die konkreten vollständigen Masterboxen, `RESULT.json` die genauen rationalen Inklusions-/Blockadedaten, `metrics.json` die Zählungen/CPU/Bytes und `source_pins.json` die importierten Quellen. Für die später hinzugefügte R034-Probe sind zudem deren konkrete Header-/Tracehashes im Runner gebunden. Die erzeugten Kernartefakte haben vor den späteren unabhängigen Minimizer-Auditkopien ungefähr 433KB.

Die Guards prüfen 17 eindeutige Labels, Intervallordnung, t-Domäne, richtigen Radius, Referenzhash, Containerbereich und festen Rahmen. Quellhashänderungen werden abgelehnt. Eine geänderte Herstellerzahl `producer_core=0` beeinflusst keine Annahmeentscheidung; entscheidend sind die tatsächlichen Boxkoordinaten.

Nächster Arbeitsschritt: tatsächliche Masterblätter in dieses Inputformat überführen und die übernommenen Theoremabhängigkeiten im globalen Zertifikatsregister explizit referenzieren. Bis solche Blätter vorliegen, dürfen die sieben synthetischen Annahmen nicht als Suchfortschritt gezählt werden.

## Unabhängiger Root-Receipt

`ROOT_REPLAY.json` bestätigt einen separaten Replay aller 21 synthetischen Boxen mit dem gepinnten Referenzloader: sieben ACCEPTED, vier REJECTED, zehn UNRESOLVED, 0,468621 CPU-Sekunden. Root prüfte zudem die rationalen Winkelbounds und die Theoremreichweite ohne gefundenen Fehler. Dieser Receipt umfasst ausdrücklich keinen erneuten vollständigen Beweis des importierten SEMI-Endspiels; null reale Masterblätter wurden neu geschlossen.
