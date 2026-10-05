# Geometrische Hüllen der notwendigen Niedrigladung

**BEWIESEN unter dem gültigen ursprünglichen Ladungszertifikat.**
Seien M und Gamma_i die geprüfte Kappe und Klassenminima eines
nichtnegativen Ladungssystems, mit Delta=M-Sum n_i Gamma_i>=0.
In jeder Packung mit diesem Inventar besitzt jedes Quadrat der Klasse i
Ladung höchstens Gamma_i+Delta: Die übrigen Quadrate besitzen insgesamt
wenigstens Sum n_i Gamma_i-Gamma_i Ladung.

Die Intervallgeometrie des vorhandenen Prüfers ordnet jedem tatsächlichen
Quadrat in einem vollständig überdeckten Neigungsintervall einen strikt
enthaltenen Kern mit rationaler fester Orientierung und Größe zu.
Punkt- und monotone Regelindikatoren des Kerns sind höchstens diejenigen
des tatsächlichen Quadrats. Deren nichtnegative Gewichte ergeben also
ebenfalls Kernladung höchstens Gamma_i+Delta.

Die exakte Ereignisanordnung dieses Kerns zerlegt den Mittelpunktbereich
in Rechteckzellen konstanter ganzzahliger Ladung. Alle Zellen mit Ladung
höchstens Gamma_i+Delta werden erhalten. Zusammenhängende y-Zellläufe
dürfen zu Rechtecken vereinigt werden, wenn jede enthaltene Zelle die
Schwelle erfüllt. Die Vereinigungsrechtecke werden rational in physische
Zentrumkoordinaten zurückgedreht; ihre achsenparallelen äußeren Hüllen
werden mit der ursprünglichen Klassenbox geschnitten. Dies ist eine
Überapproximation und verliert keinen nötigen Mittelpunkt.

Für eine geschlossene physische Rasterkachel wird die Hülle aller sie
treffenden Niedrigladungsrechtecke gebildet. Untere Grenzen werden auf
einem rationalen feineren Raster nach unten, obere nach oben gerundet.
Schnitt mit der ursprünglichen geschlossenen Kachel bleibt gültig.
Ist die Vereinigung leer, kann keine Packung eine solche Pose besetzen.

Alle nativen Intervalle, welche ein behauptetes Neigungsband treffen,
müssen verarbeitet werden. Die Vereinigung ihrer Hüllen erhält alle
Mittelpunkte des ganzen Bands. Negative Winkel werden für die Ladung durch
Spiegelung abgedeckt und die vier gemeinsamen Rotationen ergänzen die
physische Klassenüberdeckung. Die geometrische Zuordnung einer Packung
wird dabei nicht individuell gefaltet; die Hüllen werden wieder in die
physischen Koordinaten abgebildet.

**Teilüberdeckung:** Verarbeitet man nur die beiden Randbänder nahe ±45°,
dürfen ausschließlich diese beiden Bänder verengt werden. Andere Bänder
bleiben unverändert, selbst wenn verarbeitete native Randintervalle sie
teilweise treffen. Ein solcher Pilot besitzt keine vollständige globale
Neigungsüberdeckung und ist kein Ausschluss des ganzen Testknotens.

**Prüfbedarf:** Die neuen rationalen Hüllen brauchen eine unabhängige
Rekonstruktion der Ereigniszellen, Rundungen, Winkelketten und D4-Bilder.
Bis zu diesem Replay ist die konkrete geometrische Verengung ausdrücklich
NUMERISCH/rational erzeugt, kein beidseitig geprüftes Hauptbaumblatt.
