"""Convert a simple Markdown resume / cover letter into a clean .docx.

The output style mirrors a classic CV template:
  Times New Roman, body 12pt justified, name 20pt bold centered, section
  headings 14pt bold ALL-CAPS in blue (#4472C4), margins 0.5"/0.4".
Tweak the STYLE block below to adjust.

Usage:
    python -m src.docx_export <input.md> <output.docx> [resume|letter]

Markdown: '# Name', '## SECTION', '### Subhead', '- bullet'/'· bullet',
**bold**, *italic* (use *…* for species names). ATS-friendly (no tables).
"""
from __future__ import annotations

import re
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as ALIGN
from docx.shared import Inches, Pt, RGBColor

# ---- STYLE PROFILE (edit to match your own CV) -----------------------
FONT = "Times New Roman"
BODY_PT = 12
NAME_PT = 20
CONTACT_PT = 11
HEAD_PT = 14
SUBHEAD_PT = 12
ACCENT = RGBColor(0x44, 0x72, 0xC4)         # blue used for headings
MARGINS = dict(top=0.5, bottom=0.5, left=0.4, right=0.4)
JUSTIFY_BODY = True
# -----------------------------------------------------------------------------


def _add_runs(p, text: str, size: int | None = None) -> None:
    for part in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("*") and part.endswith("*"):
            r = p.add_run(part[1:-1]); r.italic = True
        else:
            r = p.add_run(part)
        r.font.name = FONT
        if size:
            r.font.size = Pt(size)


def markdown_to_docx(md: str, out_path: str, kind: str = "resume") -> None:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(BODY_PT)
    normal.paragraph_format.space_after = Pt(2)
    normal.paragraph_format.line_spacing = 1.0
    for style_name in ("List Bullet", "List Paragraph"):
        try:
            st = doc.styles[style_name]
            st.font.name = FONT
            st.font.size = Pt(BODY_PT)
        except KeyError:
            pass
    for s in doc.sections:
        s.top_margin = Inches(MARGINS["top"]);   s.bottom_margin = Inches(MARGINS["bottom"])
        s.left_margin = Inches(MARGINS["left"]);  s.right_margin = Inches(MARGINS["right"])

    body_align = ALIGN.JUSTIFY if JUSTIFY_BODY else ALIGN.LEFT
    name_done = False
    expect_contact = False

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            expect_contact = False
            continue

        if line.startswith("# "):                       # name
            p = doc.add_paragraph()
            r = p.add_run(line[2:].strip())
            r.bold = True; r.font.name = FONT; r.font.size = Pt(NAME_PT)
            if kind == "resume" and not name_done:
                p.alignment = ALIGN.CENTER
                name_done = True
                expect_contact = True
            continue

        if line.startswith("## "):                      # section heading
            expect_contact = False
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            r = p.add_run(line[3:].strip().upper())
            r.bold = True; r.font.name = FONT; r.font.size = Pt(HEAD_PT)
            r.font.color.rgb = ACCENT
            continue

        if line.startswith("### "):                     # subhead
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.alignment = body_align
            _add_runs(p, "**" + line[4:].strip() + "**", size=SUBHEAD_PT)
            continue

        if re.match(r"^\s*[-*·•]\s+", line):            # bullet
            p = doc.add_paragraph(style="List Bullet")
            p.alignment = body_align
            _add_runs(p, re.sub(r"^\s*[-*·•]\s+", "", line), size=BODY_PT)
            continue

        p = doc.add_paragraph()                          # plain / contact
        if expect_contact:                               # all lines until a blank
            p.alignment = ALIGN.CENTER
            _add_runs(p, line, size=CONTACT_PT)
        else:
            p.alignment = body_align
            _add_runs(p, line, size=BODY_PT)

    doc.save(out_path)


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    if len(argv) < 2:
        print(__doc__)
        return 1
    src, dst = argv[0], argv[1]
    kind = argv[2] if len(argv) > 2 else "resume"
    with open(src, "r", encoding="utf-8") as f:
        markdown_to_docx(f.read(), dst, kind)
    print(f"Wrote {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
