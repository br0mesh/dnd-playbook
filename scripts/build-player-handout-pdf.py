#!/usr/bin/env python3
"""Build a simple UTF-8 player handout PDF from markdown (headings + bullets + paragraphs)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from fpdf import FPDF

DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
DEJAVU_BOLD = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")


def strip_md_inline(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"_(.+?)_", r"\1", text)
    return text


def build_pdf(md_path: Path, pdf_path: Path) -> None:
    raw = md_path.read_text(encoding="utf-8")
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()
    pdf.add_font("DejaVu", "", str(DEJAVU))
    pdf.add_font("DejaVu", "B", str(DEJAVU_BOLD))

    margin = 18
    pdf.set_left_margin(margin)
    pdf.set_right_margin(margin)
    pdf.set_x(margin)
    w = pdf.epw

    for line in raw.splitlines():
        line = line.rstrip()
        if not line.strip():
            pdf.ln(4)
            continue
        if line.strip() == "---":
            pdf.ln(2)
            continue

        if line.startswith("# "):
            pdf.set_font("DejaVu", "B", 16)
            pdf.multi_cell(w, 9, strip_md_inline(line[2:].strip()))
            pdf.ln(2)
            continue
        if line.startswith("## "):
            pdf.set_font("DejaVu", "B", 13)
            pdf.multi_cell(w, 8, strip_md_inline(line[3:].strip()))
            pdf.ln(1)
            continue
        if line.startswith("- "):
            pdf.set_font("DejaVu", "", 11)
            bullet = "\u2022 " + strip_md_inline(line[2:].strip())
            pdf.multi_cell(w, 6, bullet)
            continue
        if re.match(r"^\d+\.\s", line):
            pdf.set_font("DejaVu", "", 11)
            pdf.multi_cell(w, 6, strip_md_inline(line.strip()))
            continue

        pdf.set_font("DejaVu", "", 11)
        pdf.multi_cell(w, 6, strip_md_inline(line.strip()))

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(pdf_path))


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: build-player-handout-pdf.py <input.md> <output.pdf>", file=sys.stderr)
        sys.exit(1)
    build_pdf(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()