"""Check the resume PDFs: page counts, fonts embedded, text order, links,
and that no font's ToUnicode map points at Private Use Area characters.

Usage: python3 scripts/check_resume.py [--preview DIR]
Needs PyMuPDF (pip install pymupdf). With --preview, also writes a PNG of
each page to DIR.
"""
import re
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent

# file: (max pages, min pages, headings that must appear, in this order)
PDFS = {
    "GlenCarl-Resume-2027.pdf": (2, 2, ["Glen D. Carl", "Summary", "New Skills", "Experience",
                                        "Technical Skills", "Education and Certifications",
                                        "Professional Service", "Links"]),
    "GlenCarl-Resume-2027-1page.pdf": (1, 1, ["Glen D. Carl", "Summary", "New Skills", "Experience",
                                              "Technical Skills", "Education and Certifications", "Links"]),
    "GlenCarl-Resume-2027-Chronological.pdf": (99, 2, ["Glen D. Carl", "Profile",
                                                       "Employment History", "Technical Skills",
                                                       "Education and Certifications",
                                                       "Professional Service", "Links"]),
}
# Text that must never reach a PDF.
FORBIDDEN = ["TODO", "MothGames", "SciTech", "resources/"]


def pua_in_tounicode(doc):
    """Count ToUnicode entries that map to U+E000-U+F8FF. Readers that use
    only these maps (pypdf, pdfminer, many ATS parsers) would show those
    characters instead of the text; scripts/fix_pdf_text.py removes them."""
    count, seen = 0, set()
    for xref in range(1, doc.xref_length()):
        kind, val = doc.xref_get_key(xref, "ToUnicode")
        if kind == "xref" and val not in seen:
            seen.add(val)
            cmap = doc.xref_stream(int(val.split()[0])).decode("latin-1")
            for line in cmap.splitlines():
                codes = [int(h, 16) for h in re.findall(r"<([0-9A-Fa-f]+)>", line)]
                if len(codes) == 2:    # bfchar: code, character
                    dests = [codes[1]]
                elif len(codes) == 3:  # bfrange: low, high, first character
                    dests = range(codes[2], codes[2] + codes[1] - codes[0] + 1)
                else:
                    continue
                count += sum(1 for d in dests if 0xE000 <= d <= 0xF8FF)
    return count


def main():
    preview = None
    if "--preview" in sys.argv:
        preview = Path(sys.argv[sys.argv.index("--preview") + 1])
        preview.mkdir(parents=True, exist_ok=True)
    failed = False
    for name, (maxp, minp, headings) in PDFS.items():
        doc = pymupdf.open(ROOT / name)
        text = "\n".join(p.get_text() for p in doc)
        problems = []
        if not minp <= doc.page_count <= maxp:
            problems.append(f"{doc.page_count} pages, expected {minp}-{maxp}")
        pos = -1
        for h in headings:
            i = text.find(h.upper()) if h.upper() in text else text.find(h)
            if i < 0:
                problems.append(f"heading missing: {h}")
            elif i < pos:
                problems.append(f"heading out of order: {h}")
            pos = max(pos, i)
        problems += [f"forbidden text: {w}" for w in FORBIDDEN if w in text]
        fonts = {f[3] for p in doc for f in p.get_fonts()}
        unembedded = [f for p in doc for f in p.get_fonts() if f[1] == "n/a"]
        if unembedded:
            problems.append(f"fonts not embedded: {unembedded}")
        pua = pua_in_tounicode(doc)
        if pua:
            problems.append(f"{pua} ToUnicode entries map to Private Use Area characters")
        links = sorted({l["uri"] for p in doc for l in p.get_links() if l.get("uri")})
        if not links:
            problems.append("no clickable links")
        status = "FAIL" if problems else "ok"
        failed |= bool(problems)
        print(f"{status:4} {name}: {doc.page_count} pages, {len(links)} links, fonts {sorted(fonts)}")
        for p in problems:
            print(f"     - {p}")
        if preview:
            stem = Path(name).stem
            for i, page in enumerate(doc, 1):
                out = preview / f"{stem}-p{i}.png"
                page.get_pixmap(dpi=90).save(out)
                print(f"     preview {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
