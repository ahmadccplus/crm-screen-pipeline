#!/usr/bin/env python3
"""Convert the BRD from Word to Markdown, preserving heading numbers.

Fallback for when pandoc is unavailable or drops Word's automatic list numbering.
Lower fidelity on tables and images; correct on numbering — which is what the
traceability chain depends on. See docs/02-convert-requirements.md.

    python tools/convert_brd.py requirements/source/brd.docx requirements/brd.md
"""
import argparse
import re
import sys

try:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
except ImportError:
    sys.exit("error: pip install -r tools/requirements.txt")

HEADING = re.compile(r"^Heading (\d)$")
# A leading "4.2.1" already present in the text means Word numbering was flattened.
LEADING_NUMBER = re.compile(r"^\s*\d+(\.\d+)*\.?\s")


def iter_blocks(doc):
    """Yield paragraphs and tables in document order."""
    body = doc.element.body
    for child in body.iterchildren():
        tag = child.tag.split("}")[-1]
        if tag == "p":
            yield Paragraph(child, doc)
        elif tag == "tbl":
            yield Table(child, doc)


def render_table(table):
    rows = [[cell.text.strip().replace("|", "\\|") for cell in row.cells]
            for row in table.rows]
    if not rows:
        return []

    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]

    out = ["| " + " | ".join(rows[0]) + " |",
           "|" + "|".join([" --- "] * width) + "|"]
    out += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return out + [""]


def convert(src, dest):
    doc = Document(src)
    lines, counters, unnumbered = [], [0] * 10, 0

    for block in iter_blocks(doc):
        if isinstance(block, Table):
            lines += render_table(block)
            continue

        text = block.text.strip()
        if not text:
            continue

        match = HEADING.match(block.style.name or "")
        if match:
            level = int(match.group(1))

            if LEADING_NUMBER.match(text):
                number = ""  # already numbered in the text — leave it alone
            else:
                counters[level] += 1
                counters[level + 1:] = [0] * (len(counters) - level - 1)
                number = ".".join(str(c) for c in counters[1:level + 1]) + " "
                unnumbered += 1

            lines += [f"{'#' * level} {number}{text}", ""]
        else:
            lines += [text, ""]

    with open(dest, "w") as fh:
        fh.write("\n".join(lines))

    return unnumbered


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("dest")
    args = ap.parse_args()

    reconstructed = convert(args.source, args.dest)
    print(f"wrote {args.dest}")

    if reconstructed:
        print(f"\n  NOTE: reconstructed numbering for {reconstructed} heading(s) — Word's")
        print("  automatic numbering was not in the text. Verify the numbers match the")
        print("  original document before relying on them for traceability:")
        print(f"\n    grep -E '^#{{1,4}} ' {args.dest} | head -30")


if __name__ == "__main__":
    main()
