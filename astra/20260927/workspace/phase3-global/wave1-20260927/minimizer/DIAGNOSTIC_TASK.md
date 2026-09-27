# Vorab registrierte Folge-Diagnose nach dem ersten Pilot

Die 32 primären Zielboxen blieben offen; 11/12 engen Transitkalibrierungen erhielten NO_MINIMIZER. Die ursprüngliche Familie, Produktionsdaten und checker.py bleiben unverändert.

Zusatzfrage: Ist das konservative Vereinen aller potentiell aktiven Rows in den breiten Zielboxen selbst bereits linear zu stark? Für jede der 32 primären Boxen wird am rationalen Mittelpunkt ein nichtnegativer Stress auf GENAU der im Filter geschützten Rowliste gesucht und exakt geprüft: Σλ grad g=e_L. Ein solcher Stress beweist, dass KEIN einheitlicher Vektor mit Ldot=-1 alle diese Rows strikt verbessern kann, auch ohne die numerische Geschwindigkeitsgrenze20.

Dies ist nur eine Obstruktion des uniformen Rowcovers: Der Mittelpunkt muss keine echte Packung sein, und die geschützten Rows müssen dort nicht gleichzeitig aktiv/als ein gültiger Zweig ausgewählt sein. Es wird daher ausdrücklich KEINE Existenz eines geometrischen Minimierers und KEIN No-go für verzweigte oder punktabhängige Abstiegsfilter behauptet.

Maximal4CPUmin für den sequentiellen Zusatzlauf, maximal1schwererWorker. Erfolge benötigen exakt rationale Gleichheit und nichtnegative Koeffizienten. Fehlgeschlagene rationale Rekonstruktionen bleiben offen. Kein Wechsel/Erweitern der primären Poseboxfamilie.
