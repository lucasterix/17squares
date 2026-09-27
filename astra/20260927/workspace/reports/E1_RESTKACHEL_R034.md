# Prüfung der engen E1-Restkachel gegen SEMI-E1 mit Radius 17/500

27.09.2026. Ergebnis: **OFFEN; kein neuer Ausschluss und keine neue Packung.** Der unabhängige exakte Replay scheitert auch nach der korrekt begründeten Anhebung der Positionsschwelle von 3/100 auf 17/500. Eine konkrete Ursache wurde gefunden: Die Produzentenzahl misst einen Radius um einen neu gewählten LP-Referenzpunkt, nicht die für SEMI-E1 benötigte Distanz zu E1.

## Geprüfte Domäne

Quelle des neuen Produzenteninputs: `experiments/e1-pocket-pilot/pilot_narrow_raw.jsonl`. Genau eine Kachel, alle Winkelangaben in Grad:

- Hubwinkelzentrum θ_c = 825355829/16777216 ≈ 49,195041°;
- Taschenwinkelzentrum φ_c = 614445175/16777216 ≈ 36,623786°;
- beide Halbbreiten 1/8°;
- alle fünf relativen Blockwinkel und neun Rahmendrehungen in [−1/8°,1/8°];
- 16 verschiedene Quadrate mit dem E1-Wort und **allen 19 offenen forcing cells**;
- Seitenziel T = U_hi + 5/1000000 = 4675535093604551/10¹⁵.

Die 19 Zellen werden als Hypothesen behalten. Weder passende Winkel allein noch die Existenz einer beliebigen Packung implizieren diese räumlichen Bedingungen. Das neue steife Winkelfenster ist halb so breit wie das ursprüngliche 1/4°-Fenster. Selbst ein erfolgreicher Replay würde nur diese Teilregion betreffen, nicht die ursprüngliche ganze Kachel und keinesfalls die ursprünglichen 117 Kacheln.

## Die Anbindung an Radius 0,034 wäre mathematisch erlaubt

Quelle: [semi_e1.tex, Theorem „SEMI-E1 at 17/500“](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s13-semi/tex/semi_e1.tex:437), mit unabhängigem Review [rv-semi-e1/RESULT.md](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-semi-e1/RESULT.md).

Der feste-Seite-Satz gilt für jede echte Packung von 17 Einheitsquadraten bei L≤U mit δ(P)≤17/500. Seine STRUT-/SLIDE-/SLOT-Voraussetzungen sind in der geerbten Beweiskette bei 0,034 entlastet. Die 13 Kernlabels stimmen exakt mit dem Lokalisierungschecker überein: {0,1,3,5,6,7,8,10,11,12,14,15,16}. Die Norm ist das Maximum aus den 26 Kernzentrumskoordinatenabweichungen in Längeneinheiten und den 13 Winkelabweichungen in Radiant, mit verankerten Koordinaten, gemeinsamen D4-Aktionen und injektivem Labeling.

Ein korrekt bewiesener Kernpositionsabstand <0,034 zusammen mit dem unveränderten stärkeren Winkeltest ≤0,03 rad würde δ_id<0,034 ergeben. Deshalb ist die beantragte Schwellenänderung logisch zulässig. Es wäre nicht nötig, die übrigen vier Quadrate bereits nahe E1 zu lokalisieren.

Das Target T liegt über U und deutlich unter U+10⁻³. Für den gewünschten Ausschluss L<U genügt ohnehin der feste-Seite-Satz: Eine solche Packung liegt auch in [0,U]². Eine gültige Lokalisierung auf der größeren Targetdomäne könnte daher übergeben werden. Eine zusätzliche nicht bewiesene L-Annahme entsteht hier nicht.

## Exakt vorgenommene Checkeränderung

[check_loc_r034.py](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-pocket-pilot/check_loc_r034.py) ist eine Kopie des bereits vorhandenen unabhängigen `e1-angular-replay/check_loc.py`. **Genau eine operative Zeile wurde geändert:**

```python
if worst < Fr(3, 100):
```

wurde zu

```python
if worst < Fr(17, 500):
```

Insbesondere bleiben Winkelball-Prüfung, eigener Zeilenaufbau, Einbettung der E1-Daten, alle vier Zweige, Targetbehandlung, Bootstrap und Rundungsrichtung unverändert. Dokumentation und Fehlermeldung des kopierten Checkers enthalten deshalb weiterhin den alten Text „3/100“; das ist ein bekannter, im Patchprotokoll ausdrücklich notierter Anzeigeeffekt. Die tatsächlich verglichene Schwelle ist 17/500.

Der eigene Zertifikatsheader besitzt `mode="loc"`, das oben angegebene neue Target und **den `ref` aus `pilot_narrow_raw.jsonl`**. Der einzelne Record besitzt `kind="tree"`, `claim=true`. Der globale Testreferenzpunkt wurde nicht eingesetzt. Die daneben nötige `e1_exact.json` wurde unverändert aus dem Audit-Replayordner kopiert. Ein erster Start scheiterte nur am noch fehlenden lokalen Datenpfad; nach der Kopie wurde der vollständige Replay ausgeführt.

## Frisches Rechenergebnis

Der neue Replay meldet **Exit 1, REJECTED**. Die unabhängig neu berechnete erforderliche Kernhülle zu E1 ist

287925658105424426771200051529013 / 5192296858534827628530496329220096

≈ **0,05545246467026384**, also wesentlich größer als 0,034. Die Winkel-/Domänenprüfungen werden passiert; der abschließende Kernpositionsvergleich scheitert. Es handelt sich nicht um ein Zertifikat dafür, dass eine echte Packung in dieser Domäne existiert. Der Checker kann den benötigten Ausschluss bzw. die benötigte Nähe nur nicht beweisen.

Die größte Komponente ist **x des Kernquadrats 14**, Koordinatenindex 26. Der Trace zerlegt sie in:

- neu berechnete Bootstrap-Hülle um den verwendeten Referenzpunkt: 71990997454850569679314965321393 / 2596148429267413814265248164610048;
- Abstand dieses Referenzpunkts zur E1-Koordinate, sicher nach oben eingeschlossen: 143943663195723287412570120886227 / 5192296858534827628530496329220096;
- Summe: der oben angegebene Wert 0,05545246… .

Die vollständigen Komponenten stehen in [R034_TRACE.json](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/e1-pocket-pilot/R034_TRACE.json).

## Ursache der scheinbaren Aussicht auf einen neuen Ausschluss

`code/pocket.py` bestimmt `ref` mit `centre_ref(lo,hi)` aus einer LP-Lösung im Kachelzentrum. Dieser Referenzpunkt ist nicht E1. `code/prod.py:59` meldet anschließend

```python
core = max(W[loc.VI[(q, c)]] for q in loc.CORE for c in 'xy')
```

also nur die Hülle **um diesen `ref`**. Die Produzentenzahl 16904790937/549755813888 ≈0,03074964 ist folglich nicht die E1-Chartdistanz. Für die Übergabe ist pro Koordinate mindestens die sichere Kombination W_j+|ref_j−E1_j| erforderlich. Der unabhängige Checker führt diese Kombination korrekt aus.

Das ist kein Nachweis, dass die zugrundeliegenden Dual-/Bootstrap-Ungleichungen falsch seien. Es ist ein konkreter **Scope-/Referenzpunktfehler bei der Interpretation der angezeigten Produzentenzahl**. Der Produzent wurde ursprünglich für Leerheitsversuche verwendet; das zusätzliche Wort „core“ darf in dieser Variante nicht ungeprüft als Abstand zum E1-Kern gelesen werden.

## Manipulationskontrollen

1. Die steifen Winkel wurden fälschlich wieder auf ±1/4° verbreitert, bei denselben Multiplikatoren und unverändertem Target. Die Boxparameter und `w` wurden konsistent geändert. Der unabhängige Replay verwirft die so überdehnte Behauptung ebenfalls; gemeldete Kernhülle ≈0,055460, Exit 1.
2. In einer weiteren Kopie wurden lediglich die Produzentenfelder `core` auf 0 und `empty` auf true gesetzt. Der Checker berechnet die Hülle aus den tatsächlichen Multiplikatoren neu und übernimmt diese Felder nicht als Beweis. Das Ergebnis ist in `control_fake_claim_r034.log` und `R034_RESULT.json` festgehalten.

Da bereits das unveränderte engere Zertifikat die neue Schwelle nicht besteht, sind dies Prüfungen gegen falsche Promotion, keine positive Kalibrierung eines erfolgreichen neuen lokalen Satzes.

## Schlussfolgerung

**Keine neue bedingte Teilregion ist durch diesen Versuch nachweislich ausgeschlossen.** Die frühere 74/117-Zählung bleibt unverändert. Es gibt keine Aussage über die ganze ursprüngliche Restkachel. Ein nächster Versuch müsste tatsächlich stärkere Zentrenhüllen **relativ zu E1** oder eine alternative direkte Leerheitsbegründung liefern. Ein größerer zulässiger Radius allein behebt den gefundenen Referenzpunktversatz nicht.

Maschinenlesbar: `experiments/e1-pocket-pilot/R034_RESULT.json`, `R034_PATCH.json`, `R034_TRACE.json`. Die Originalproduzenteninputs, ursprünglichen Checker und bestehenden Summarydateien wurden nicht geändert.
