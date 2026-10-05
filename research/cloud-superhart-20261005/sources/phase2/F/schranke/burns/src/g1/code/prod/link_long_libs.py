"""Kompatibilität Nachtrag 5: lib-Dateien, die vor tbnb_names unter der vollen ID (121..255 Zeichen) gespeichert
wurden, zusätzlich unter fname(id) verfügbar machen (Hardlink/Kopie, rein additiv).  python3 link_long_libs.py DIR..."""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbnb_names import fname
for d in sys.argv[1:]:
    lib = os.path.join(d, 'lib'); n = 0
    if not os.path.isdir(lib):
        print(d, 'kein lib/'); continue
    for f in os.listdir(lib):
        if not f.endswith('.npy'): continue
        nid = f[:-4]
        if len(nid) > 120 and '~' not in nid:
            tgt = os.path.join(lib, fname(nid) + '.npy')
            if not os.path.exists(tgt):
                try: os.link(os.path.join(lib, f), tgt)
                except OSError: shutil.copy(os.path.join(lib, f), tgt)
                n += 1
    print(d, 'neu verknüpft:', n)
