# Phase E (Solo, 30.09.2026): Nischen-Satz, SEMI-E1 im Winkel erweitert, Burns-Rand

Details in `phaseE/`.

1. **SEMI-E1 anisotrop erweitert (`phaseE/semi_winkel/`), BEWIESEN mod VERIFIZIERT-EXAKT.** Die Winkel der gekippten Quadrate 0, 3, 5, 7 und 8 dürfen bis **873/10000 rad = 5,002°** von E1 abweichen. Die übrigen Kernwinkel bleiben bis 17/500 rad, die Positionen bis 3/100 (Profil AN873) bzw. 17/500 (Profil AN873P34).
   - Checker A/B/C bestehen je 824/824 bzw. 921/921, bei 105k bzw. 118k Systemen.
   - 19/19 Negativkontrollen werden abgelehnt.
   - Der angepasste Übergabeprüfer liegt bei (`check_aniso_handover.py`).
   - **Wirkung:** Die Winkelscheiben der Kosten um E1 werden zu je einem Übergabeknoten. Die Kosten sinken auf etwa 45 CPU-h je E1-Bild statt ~150 (VERMUTUNG, Spanne 10–200).
   - Offen: H-SLOT-AN auf dem ganzen Gebiet (T3). Bis dahin gilt die Übergabe bedingungslos in Zone Z4 und an Knoten, an denen 13, 4 und 2 lokalisiert sind.
2. **E1-Nischen-Satz (`phaseE/slot/`), BEWIESEN mod VERIFIZIERT-EXAKT, zwei unabhängige Checker.**
   - Voraussetzungen: Die 13 Kernquadrate liegen innerhalb von ±0,051 und ±3,03° um E1; eine Variante erlaubt ±0,1005 für neun Kernquadrate. Die vier freien Quadrate liegen in ihren Rahmenklassen.
   - Dann liegen die Quadrate 2, 9, 4 und 13 in zertifizierten Nischen, als Baumformat-Boxen in `E1_SLOTS.json`, anwendbar mit `apply_slots.py`.
   - Messung: Mit Nischen schließt g10 deutlich mehr Geschwister direkt.
3. **Burns-Rand (`phaseE/burns_rand/`): mit den bisherigen Blättern nicht vollständig schließbar.**
   - Das δ-Band der Burns-Schatten wurde vermessen: gemeinsame Drehung, Gleitbewegungen, bis zu 16 Vorzeichen-Kopien.
   - 447 Randgeschwister bleiben offen.
   - **Deshalb bauen wir jetzt „SEMI-Burns“, einen lokalen Satz um die ganze Burns-Familie analog zu SEMI-E1. Die Marge ist positiv (Burns liegt bei U + 0,0021).** Er soll die Burns-Äste in 2a/2b (f10_c4 r.0.4, f11_c3 r.1/r.2) und die Burns-Umgebung in 2c auf einmal schließen. Eine Notiz folgt.
