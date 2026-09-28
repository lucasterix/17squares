# Eigene exakte Nachrechnung der Kleddamag-Schranke s(17) > 4,66001

- **Quelle:** Kleddamag, `bounds/4.66001/certificate.json`, Commit 57519bb, SHA-256 280af3d4…e6e5. Gewichte, Budget und Winkelkette (2168 Intervalle) wurden unverändert übernommen.
- **Form:** gebundenes Klassenprofil mit einer Klasse („alle Quadrate“, ganzer Container, alle Winkel), Profil [17], Zielseite 466001/100000.
- **Prüfer:** `verify_classprofile.py`, die eigene exakte Implementierung (schnelle exakte Geometrie, FRAMEWORK §6). Der Kleddamag-Code wird dafür nicht benutzt.
- **Ergebnis:** PASS. Klassenminimum Γ = 1000026844, Budget M = 17000402008, 17·Γ − M = 54340.
  - Kleddamag gibt als Minimum 1000023648 an (Überschuss 8). Unser exaktes Minimum liegt 3196 Einheiten höher.
  - Beide Werte liefern 17·Γ > M. Die Abweichung passt dazu, dass Kleddamag die Einhüllende konservativer rundet. Eine unabhängige Prüfung dieser Erklärung steht aus.
- **Verwendung:** In Schritt 2c (Skalierung, FRAMEWORK §8) wird L ≥ 4,66001 benutzt. Evidenzstufe: externe Schranke mit eigener exakter Nachrechnung (Autor-Prüfung). Die Gültigkeit der Ladungssemantik ist dieselbe Voraussetzung wie für alle Zertifikate hier.
