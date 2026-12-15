# GATE Chapter Bank

A static website of GATE previous-year questions, organised chapter by chapter for every paper.
Pick a paper, open a chapter, filter by exam year and read each question as an image on the page.
The Production and Industrial Engineering (PI) paper uses a hand-checked collection.

The finished site is in `outputs/gate-bank/dist/` (plain HTML, CSS, JS, JSON and WebP; no server needed).

## Try it locally

```bash
python3 -m http.server 8792 -d outputs/gate-bank/dist
```

Then open http://localhost:8792.

## Publish with GitHub Pages

1. Push this repository to GitHub.
2. In the repository, open **Settings → Pages** and set **Source** to **GitHub Actions**.
3. Each push to `main` runs `.github/workflows/pages.yml`, which publishes `outputs/gate-bank/dist`.

## Rebuild

Everything at once (skips finished steps; log in `work/rebuild.log`):

```bash
sh work/rebuild-all.sh
```

Step by step:

Needs Python 3 with Pillow, and `pdftotext`/`pdftoppm` (poppler-utils).

```bash
python3 work/fetch-pdfs.py      # download official question papers into work/pdfs (not committed)
python3 work/archive.py         # add 2011-2018 papers from the bulk archive ZIPs in work/qp-zips (not committed)
python3 work/ocr.py             # read scanned papers with Tesseract into work/ocr (needs tesseract-ocr)
python3 work/archive.py         # again, to add the OCR'd papers
python3 work/crop.py            # crop each question into work/crops (not committed)
python3 work/classify/build.py  # match questions to syllabus chapters
python3 work/site.py            # write the site into outputs/gate-bank/dist
python3 work/check-site.py      # check pages, data and images
```

## Known gaps

- Chapter matches for official papers are automatic; unsure ones are listed under "Awaiting chapter review".
- 2011–2018 papers come from the official bulk archive linked on the GATE 2027 site; add them with `python3 work/archive.py` (expects the ZIPs in `work/qp-zips/`) before `crop.py`.
- 2007–2010 (and most of 2011), 2019 and 2021 papers exist only as scanned images and are not split into questions.
- 2015, 2017 and 2020 papers have the question text as images, so most of their questions await chapter review.
- Question images come from the official GATE question papers published by the organising institutes.
