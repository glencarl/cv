#!/usr/bin/env bash
# Render the resume PDFs from resume/resume.html with headless Chrome.
#
#   scripts/build_resume.sh            build the three PDFs in the repo root
#   scripts/build_resume.sh --check    build, then check them (needs PyMuPDF)
#   scripts/build_resume.sh --preview  build, check, and write PNG previews
#                                      to resume/preview/ (needs PyMuPDF)
#
# Needs Google Chrome or Chromium (set CHROME to its path if it is not found),
# and PyMuPDF and fontTools for the text fix after rendering:
#   pip install pymupdf fonttools brotli
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
src="$root/resume/resume.html"

if [[ -z "${CHROME:-}" ]]; then
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Chromium.app/Contents/MacOS/Chromium" \
           google-chrome google-chrome-stable chromium chromium-browser; do
    if [[ -x "$c" ]] || command -v "$c" >/dev/null 2>&1; then CHROME="$c"; break; fi
  done
fi
[[ -n "${CHROME:-}" ]] || { echo "Chrome or Chromium not found; set CHROME" >&2; exit 1; }

render() {  # variant output.pdf
  "$CHROME" --headless=new --disable-gpu --no-first-run --no-default-browser-check \
    --user-data-dir="$(mktemp -d)" --allow-file-access-from-files \
    --no-pdf-header-footer --virtual-time-budget=10000 \
    --print-to-pdf="$root/$2" "file://$src?v=$1" 2>/dev/null
  echo "built $2"
}

render full   GlenCarl-Resume-2027.pdf
render 1page  GlenCarl-Resume-2027-1page.pdf
render chrono GlenCarl-Resume-2027-Chronological.pdf

# Map Inter's alternate glyphs to real characters in the text layer, so
# pypdf, pdfminer and ATS parsers read them (see scripts/fix_pdf_text.py).
python3 "$root/scripts/fix_pdf_text.py" "$root"/GlenCarl-Resume-2027.pdf \
  "$root"/GlenCarl-Resume-2027-1page.pdf "$root"/GlenCarl-Resume-2027-Chronological.pdf

case "${1:-}" in
  --check)   python3 "$root/scripts/check_resume.py" ;;
  --preview) python3 "$root/scripts/check_resume.py" --preview "$root/resume/preview" ;;
esac
