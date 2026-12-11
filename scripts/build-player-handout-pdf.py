#!/usr/bin/env python3
"""Build a simple UTF-8 player handout PDF from markdown (headings + bullets + paragraphs)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import Align, XPos, YPos

DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
DEJAVU_BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

MARGIN = 20
BODY = 11
SUBTITLE = 10
H1 = 16
H2 = 13
LEADING = 1.35


def strip_md_inline(text: str) -> str:
    text = text.replace("\u2019", "'")  # typographic apostrophe → ASCII for consistent breaks
    while True:
        n = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
        if n == text:
            break
        text = n
    while True:
        n = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", text)
        if n == text:
            break
        text = n
    text = re.sub(r"_{3,}", "________________", text)
    return text


class HandoutPDF(FPDF):
    def footer(self) -> None:
        return


def write_paragraph(pdf: FPDF, w: float, text: str, *, size: int = BODY, style: str = "") -> None:
    pdf.set_font("DejaVu", style, size)
    pdf.multi_cell(
        w,
        size * 0.45 * LEADING,
        text,
        align=Align.L,
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )


def build_pdf(md_path: Path, pdf_path: Path) -> None:
    raw = md_path.read_text(encoding="utf-8")
    pdf = HandoutPDF()
    pdf.set_auto_page_break(auto=True, margin=MARGIN)
    pdf.set_margins(MARGIN, MARGIN, MARGIN)
    pdf.add_page()
    pdf.add_font("DejaVu", "", str(DEJAVU))
    pdf.add_font("DejaVu", "B", str(DEJAVU_BOLD))

    w = pdf.epw
    bullet_w = w - 6
    lines = raw.splitlines()
    i = 0
    after_h1 = False
    h2_count = 0

    while i < len(lines):
        line = lines[i].rstrip()
        i += 1

        if not line.strip():
            pdf.ln(3)
            after_h1 = False
            continue
        if line.strip() == "---":
            pdf.ln(2)
            after_h1 = False
            continue

        if line.startswith("# "):
            pdf.ln(2)
            pdf.set_font("DejaVu", "B", H1)
            pdf.multi_cell(
                w,
                H1 * 0.5,
                strip_md_inline(line[2:].strip()),
                align=Align.L,
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.ln(2)
            after_h1 = True
            continue

        if after_h1 and line.startswith("**") and line.endswith("**"):
            write_paragraph(pdf, w, strip_md_inline(line), size=SUBTITLE)
            pdf.ln(1)
            after_h1 = False
            continue
        after_h1 = False

        if line.startswith("## "):
            h2_count += 1
            # Second section (player questions) starts on a fresh page when cramped.
            if h2_count >= 2 and pdf.get_y() > MARGIN + 40:
                pdf.add_page()
            pdf.ln(5)
            pdf.set_font("DejaVu", "B", H2)
            pdf.multi_cell(
                w,
                H2 * 0.45,
                strip_md_inline(line[3:].strip()),
                align=Align.L,
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.ln(3)
            continue

        if line.startswith("- "):
            body = strip_md_inline(line[2:].strip())
            pdf.set_font("DejaVu", "", BODY)
            pdf.set_x(MARGIN + 6)
            pdf.multi_cell(
                bullet_w,
                BODY * 0.45 * LEADING,
                "\u2022  " + body,
                align=Align.L,
                new_x=XPos.LMARGIN,
                new_y=YPos.NEXT,
            )
            pdf.ln(1)
            continue

        if re.match(r"^\d+\.\s", line):
            write_paragraph(pdf, w, strip_md_inline(line.strip()))
            pdf.ln(1)
            continue

        if line.strip().startswith("*") and line.strip().endswith("*"):
            if pdf.will_page_break(BODY * 2):
                pdf.add_page()
            write_paragraph(pdf, w, strip_md_inline(line.strip()), size=SUBTITLE)
            continue

        write_paragraph(pdf, w, strip_md_inline(line.strip()))

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(pdf_path))


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: build-player-handout-pdf.py <input.md> <output.pdf>", file=sys.stderr)
        sys.exit(1)
    build_pdf(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()