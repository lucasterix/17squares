# Stützdominanz für die obere linke Ecke

**BEWIESEN.** Ein Eckquadrat C mit Halbwinkelparameter `t∈[0,1/100]` kann durch
das achsenparallele Quadrat C′ mit Mittelpunkt `(1/2,T−1/2)` ersetzt werden,
wenn sämtliche Nachbarn entweder universell von C′ getrennt sind oder ihre
einzige mögliche Trennachse `−u_B` von B nach C ist, mit `t_B∈[−1/2,0]`.
Diese Voraussetzungen werden über die gesamten freien Poseboxen exakt geprüft.

Sei `w=(wx,−k)` mit `wx>0`, `0≤k≤2wx`. Setze `co=(1−t²)/(1+t²)`,
`si=2t/(1+t²)`, `h=(co+si)/2`. Wände geben `C_x≥h`, `C_y≤T−h`.
Da `w·u_C=wx co−k si≥wx(co−2si)>0` und `w·v_C<0`, folgt

`max_C w·x ≥ −kT+wx(co+si)+k co`.

Für das neue Eckquadrat ist `max_C′ w·x=−kT+wx+k`. Die Differenz beträgt
mindestens

`2t/(1+t²) [wx−t(wx+k)] ≥ 2t wx/(1+t²) (1−3t) ≥0`.

Für einen kritischen Nachbarn ist `w=u_B`, also
`wx=(1−t_B²)/(1+t_B²)>0`, `k=−2t_B/(1+t_B²)≥0`.
`2wx−k=2(1−t_B²+t_B)/(1+t_B²)>0`, weil der Zählerfaktor auf
`[−1/2,0]` mindestens 1/4 ist. Die ursprüngliche Trennachse ergibt somit
`min_B w·x≥max_C w·x≥max_C′ w·x`. Universelle x-/y-Abstände sichern die
übrigen Nachbarn. C′ liegt für T≥1 im Behälter. Damit ist die Ersetzung gültig.

`upper_left_corner_normalform_v1` bindet seinen freien Eingang mit SHA-256,
enthält alle ausgeschlossenen Achsenoptionen samt rationalen Taylorobergrenzen
und sämtliche universellen Abstände. Python und JS bauen diese Daten unabhängig
neu auf. Der Endpunktkasten setzt nur C auf die angegebene feste Pose.
Es handelt sich um eine notwendige Normalform, **kein Ausschlussblatt**.
Ein Ausschluss erfordert zusätzlich einen vollständig geprüften Endpunktbeleg.
