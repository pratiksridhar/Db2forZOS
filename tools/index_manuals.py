#!/usr/bin/env python3
"""Rebuild a Db2 13 bookmark index from a local IBM manual (requires pypdf)."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

from pypdf import PdfReader

import paths


def bookmarks(reader, outline):
    for item in outline:
        if isinstance(item, list):
            yield from bookmarks(reader, item)
        else:
            yield reader.get_destination_page_number(item) + 1, " ".join(item.title.split())


def index(path: Path, title: str, source: str) -> str:
    reader = PdfReader(path)
    if reader.metadata.title != f"Db2 13 for z/OS: {title}":
        raise ValueError(f"Unexpected PDF title for {path}")
    cover = reader.pages[0].extract_text()
    notes = reader.pages[1].extract_text()
    publication = re.search(r"SC28-\d{4}-\d{2}", cover)
    edition = re.search(r"(\d{4}-\d{2}-\d{2}) edition", notes)
    if not publication or not edition:
        raise ValueError(f"Cannot identify the publication and edition of {path}")
    outline = list(bookmarks(reader, reader.outline))
    # The utility book begins with Part 1, the SQL book with Chapter 1.
    offset = next(p for p, t in outline if t.startswith(("Part 1.", "Chapter 1."))) - 1
    rows = []
    section = None
    for pdf_page, heading in outline:
        if heading.startswith("Information resources for Db2"):
            break
        if heading.startswith("Part "):
            continue
        match = re.fullmatch(r"(Chapter \d+|Appendix [A-Z])\. (.+)", heading)
        if match:
            section, heading = match.groups()
        if section:
            row = {"section": section, "page": pdf_page - offset, "title": heading}
            rows.append(json.dumps(row, ensure_ascii=False))
    if not rows or section is None or not section.startswith("Appendix"):
        raise ValueError(f"Incomplete chapter and appendix outline in {path}")
    metadata = {
        "source_ref": source, "publication": publication.group(), "edition": edition.group(1),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "pdf_pages": len(reader.pages), "pdf_page_offset": offset,
    }
    if source == "ibm-sql-reference-pdf" and metadata["edition"] == "2022-05-18":
        metadata["edition_url"] = "https://publibfp.dhe.ibm.com/epubs/pdf/c2827730.pdf"
    # Keep each bookmark on one line, including repeated titles and shared pages.
    header = json.dumps(metadata, indent=2).removesuffix("\n}")
    return header + ',\n  "entries": [\n    ' + ",\n    ".join(rows) + "\n  ]\n}\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", choices=("utilities", "sql"))
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    if args.book == "utilities":
        output, title, source = paths.UTILITY_GUIDE, "Utility Guide and Reference", "ibm-utility-guide-pdf"
    else:
        output, title, source = paths.SQL_REFERENCE, "SQL Reference", "ibm-sql-reference-pdf"
    contents = index(args.pdf, title, source)
    output.write_text(contents, encoding="utf-8")


if __name__ == "__main__":
    main()
