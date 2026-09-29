# JS-Offload (steps/js_offload/README.md) – Stand Server

Gestartet 29.09.2026 19:12 UTC auf dem Hetzner-Server (32 vCPU), Code = Cloud-Branch 57a6b2c8 (`steps/local`), Eingaben = `steps/js_offload` desselben Stands.

- Zertifikate + JS-Eingaben mit `tbnb_certify.py … --partial --js` und `JS_RUN=0` gebaut (tbnb_3333: JS_SAMPLE=1; übrige: 0.25),
  danach `node verify_box.js <cert_js> <js_out>` parallel über 10 Kerne (identischer Aufruf wie in tbnb_certify.py), tbnb_3333 zuerst.
- 244 JS-Eingaben: tbnb_3333 50 (alle), Cloud-Familien und f10_c1..c4 (Momentaufnahme 19:05 UTC) je Stichprobe 0.25.
- Rückgabe: `js_results/cloud/<familie>/`, `js_results/local-results/<familie>/`, stündlich; Laufprotokoll `js_results/js_run.log`.

## Befund: Kompatibilitätsfehler aus Nachtrag 5 (tbnb_names)
`fname()` bildet IDs mit **mehr als 120 Zeichen** auf `prefix~sha256` ab. Knoten mit 121–255 Zeichen, die **vor** Nachtrag 5
gerechnet wurden, liegen aber unter ihrer vollen ID in `lib/`. Folge: `tbnb_certify.py` bricht mit FileNotFoundError ab
(beobachtet: `tbnb_f9_c4` aus js_offload, 8 Dateien; lokal f10_c4 219, f10_c2 2579, f10_c1 59), und `tbnb.py` überspringt
diese Vorfahren-Bibliotheken still (`os.path.exists(lib_path(lid))`).
Behelf in den Arbeitskopien: zusätzlicher Hardlink unter `fname(id).npy` (`link_long_libs.py`, rein additiv).
Vorschlag: `lib_path` mit Rückfall auf den vollen Namen, falls die gehashte Datei fehlt (tbnb.py und tbnb_certify.py),
oder einmalige Migration wie oben in allen Läufen. Die Cloud-eigene Zertifizierung von f9_c4 ist vermutlich ebenso betroffen.
