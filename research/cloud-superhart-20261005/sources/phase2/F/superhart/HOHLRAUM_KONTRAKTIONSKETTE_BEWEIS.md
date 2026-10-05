# BEWIESEN: Komposition notwendiger Hohlraumrestriktionen

`core_constraint_chain_cover_v1` bezeichnet einen geschlossenen freien
Produktkörper aus Zentren und Halbwinkelparametern von n verschiedenen
Einheitsquadraten im festen Behälter `[0,T]^2`. Es benutzt keine
zusätzlichen Wandkontakt- oder Klassenhypothesen. Die Rollen tragen die
Labels `0,...,n-1`.

Der Beleg enthält den ursprünglichen Produktkörper, eine endliche
geordnete Liste von hashgebundenen Winkel- oder Lagebelegen und einen
hashgebundenen geschlossenen Polynomkörper für den verbleibenden Rest.
Jeder Restriktionsbeleg muss mit seinem vollständigen Ausgangskörper
genau dem Rest seines Vorgängers entsprechen.

Eine Winkelrestriktion ist ein frisch geprüfter
`tilt_core_angle_cover_v1`-Beleg. Garantiert enthaltene konvexe Kerne und
rationale Minkowski-Regionen schließen einige Winkelzellen aus. Die
konservativ gespeicherte Intervallhülle der anderen Zellen enthält daher
jede verbleibende Packung. Eine Lagerestriktion ist ein frisch geprüfter
`tilt_core_box_propagation_v1`-Beleg. Seine rationalen Polygon-
Differenzen und nach außen gerundeten Lagehüllen erhalten ebenfalls
jede verbleibende Packung. Die Grundbeweise stehen in
`NEIGUNGS_KERN_HOHLRAUM_BEWEIS.md` und den bisherigen
Hohlraum-Kompositionsabschnitten von `RESULT.md`.

Induktion über die Liste zeigt: Jede Packung des ursprünglichen Körpers
liegt auch im letzten Restkörper. Dieser Rest muss vollständig im
unbedingten Endkörper eines frisch ausgeführten Polynom-Replays liegen.
Hat dessen Replay kein offenes Blatt, gibt es auch keine ursprüngliche
Packung. Gleiche Labels, Dimensionen und sämtliche Lage- und
Winkelintervalle werden an jedem Übergang geprüft. Bloße engere
Zwischenkörper oder eine ungebundene Prüfquittung genügen nicht.

Die unabhängigen Prüfer sind `tools/core_constraint_chain_cover.py`
und `tools/verify_core_constraint_chain_cover.js`. Beide rekonstruieren
alle Hohlraumübergänge und den vollständigen Endkörper neu. Die
Zertifikatsform bleibt ein freier Geometriekörper: Sie behauptet weder
einen ganzen Klassenprofilabschluss noch eine ganze Wurzel. Erst eine
zusätzlich vollständig geprüfte D4-Auswahlüberdeckung kann ihn als
Profilblatt verwenden.

Ein kleiner echter Zweiquadratkörper in
`data/core_chain_control_valid.json` dient als positiver Prüferpilot.
Die n=17-Anwendung auf Fokusprofil 6 bleibt solange OFFEN, wie ihre
Endkarte offene Blätter enthält. Ein gültiger neuer Zertifikatstyp ist
kein Nachweis, dass dieser konkrete schwierige Rest schon ausgeschlossen
ist.
