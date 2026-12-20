"""Fix the text layer of the resume PDFs so every PDF reader extracts it.

Usage: python3 scripts/fix_pdf_text.py PDF...
Needs PyMuPDF and fontTools with brotli (pip install pymupdf fonttools brotli).

Why: the resume uses Inter's alternate glyphs (single-storey a from "cv11",
open digits from "ss01", tabular digits, and the raised "case" forms of
brackets, dashes and colons). Inter gives those glyphs Private Use Area code
points (U+E000 to U+F8FF), and Chrome copies them into each font's ToUnicode
map, so an "a" is recorded as U+E02C. Chrome also writes the right text as
/ActualText, which Apple PDFKit and MuPDF read, but pypdf, pdfminer and many
ATS parsers read only the ToUnicode map and get the PUA characters.

This script rewrites every PUA entry in the ToUnicode maps to the character
the glyph stands for (a.1 -> a, nine.tf.ss01 -> 9, parenleft.case -> "("),
taken from the glyph names in resume/fonts. Only the text layer changes; the
pages look exactly the same.
"""
import re
import sys
from pathlib import Path

import pymupdf
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parent.parent / "resume" / "fonts"


def is_pua(cp):
    return 0xE000 <= cp <= 0xF8FF


def pua_table():
    """Map each PUA code point in the Inter fonts to its standard character."""
    table = {}
    for path in sorted(FONTS.glob("*.woff2")):
        cmap = TTFont(path).getBestCmap()
        by_glyph = {}
        for cp, glyph in sorted(cmap.items()):
            if not is_pua(cp):
                by_glyph.setdefault(glyph, cp)
        for cp, glyph in cmap.items():
            if not is_pua(cp):
                continue
            base = glyph.split(".")[0]  # a.1 -> a, nine.tf.ss01 -> nine
            real = by_glyph.get(glyph) or by_glyph.get(base)
            if real is None:
                continue  # an icon or symbol with no standard character
            if table.get(cp, real) != real:
                sys.exit(f"{path.name}: U+{cp:04X} maps to two characters")
            table[cp] = real
    return table


def fix_cmap(text, table):
    """Rewrite PUA destinations in a ToUnicode CMap; return (text, count)."""
    count = 0

    def dest(hexstr):
        nonlocal count
        cp = int(hexstr, 16)
        if is_pua(cp) and cp in table:
            count += 1
            return f"{table[cp]:04X}"
        return hexstr

    def bfchar(m):
        lines = re.sub(r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]{4})>",
                       lambda l: f"<{l[1]}> <{dest(l[2])}>", m[2])
        return f"{m[1]}{lines}endbfchar"

    def bfrange(m):
        # A range maps consecutive codes to consecutive characters, which a
        # fixed PUA entry breaks, so expand any range that touches the PUA.
        out_char, out_range = [], []
        for lo, hi, start in re.findall(
                r"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]{4})>", m[2]):
            lo_i, hi_i, s = int(lo, 16), int(hi, 16), int(start, 16)
            if any(is_pua(s + i) for i in range(hi_i - lo_i + 1)):
                w = len(lo)
                out_char += [f"<{lo_i + i:0{w}X}> <{dest(f'{s + i:04X}')}>"
                             for i in range(hi_i - lo_i + 1)]
            else:
                out_range.append(f"<{lo}> <{hi}> <{start}>")
        parts = []
        if out_range:
            parts.append(f"{len(out_range)} beginbfrange\n" + "\n".join(out_range) + "\nendbfrange")
        for i in range(0, len(out_char), 100):  # at most 100 entries per block
            chunk = out_char[i:i + 100]
            parts.append(f"{len(chunk)} beginbfchar\n" + "\n".join(chunk) + "\nendbfchar")
        return "\n".join(parts)

    text = re.sub(r"(\d+\s+beginbfchar)(.*?)endbfchar", bfchar, text, flags=re.S)
    text = re.sub(r"(\d+)\s+beginbfrange(.*?)endbfrange", bfrange, text, flags=re.S)
    return text, count


def fix_pdf(path, table):
    doc = pymupdf.open(path)
    fixed = 0
    seen = set()
    for xref in range(1, doc.xref_length()):
        kind, val = doc.xref_get_key(xref, "ToUnicode")
        if kind != "xref":
            continue
        ref = int(val.split()[0])
        if ref in seen:
            continue
        seen.add(ref)
        text, count = fix_cmap(doc.xref_stream(ref).decode("latin-1"), table)
        if count:
            doc.update_stream(ref, text.encode("latin-1"))
            fixed += count
    if fixed:
        # A full rewrite (not an incremental save) so the old maps are gone.
        tmp = Path(str(path) + ".tmp")
        doc.save(tmp, garbage=1, deflate=True)
        doc.close()
        tmp.replace(path)
    else:
        doc.close()
    print(f"fixed {fixed} ToUnicode entries in {Path(path).name}")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    table = pua_table()
    for path in sys.argv[1:]:
        fix_pdf(path, table)


if __name__ == "__main__":
    main()
