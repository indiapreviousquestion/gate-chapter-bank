#!/bin/sh
# Full local rebuild: OCR scanned papers, add archive papers, crop, index chapters, write the site, check it.
# Run from the project root:  sh work/rebuild-all.sh   (log: work/rebuild.log). Every step skips work already done.
set -e
python3 -I work/archive.py | head -1
python3 work/ocr.py | tail -1
python3 -I work/archive.py | head -1
python3 work/crop.py 2>/dev/null | grep -vc cached || true
python3 work/ocr-crops.py | wc -l
python3 work/classify/build.py | tail -1
python3 work/site.py
python3 work/check-site.py
echo DONE $(date '+%H:%M')
