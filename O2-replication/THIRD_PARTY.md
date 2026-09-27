# Third-party material

## Kleddamag/17-squares-certified-bound v1.1.0 (MIT)

- Repository: https://github.com/Kleddamag/17-squares-certified-bound, release v1.1.0,
  commit 13821ddfa24133a8d796648383464574404d5fa0.
- Use in this package:
  - Kleddamag's certificate `bounds/4.640020/certificate.json` (SHA-256
    5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda) and its receipts are **not** redistributed here.
    `lib/fetch_kleddamag.py` downloads them from the pinned commit and verifies their SHA-256 (items 09, 10).
  - The FOUR-TILT certificates of item 09 (`phase2/G/g2-sixtilt-charge/certs/fourtilt_*.json` in the data archive)
    take their site and rule shapes partly from Kleddamag v1.1.0. The attribution is stated inside each certificate file.
- Licence text (copied unchanged from the repository's `LICENSE`):

```
MIT License

Copyright (c) 2026 Kleddamag and contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## jlevy/squares

Nothing in this package or in its data archive comes from, or is derived from, github.com/jlevy/squares. The licence of
that repository forbids redistribution. The packaging script refuses paths under `phase2/external/` and any path
containing `jlevy` or `exp-231`.
