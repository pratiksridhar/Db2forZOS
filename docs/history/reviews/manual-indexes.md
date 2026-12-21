# Db2 13 for z/OS manual indexes, 2026-12-21

## Source editions

| IBM source | Edition inspected | Indexed scope | PDF pages |
|---|---|---|---:|
| `ibm-utility-guide-pdf`, SC28-2774-00 | 2026-12-17 | [560 headings](../../../kb/data/db2z13-utility-guide.json) in chapters 1–47 and appendixes A–G | 1,170 |
| `ibm-sql-reference-pdf`, SC28-2773-00 | [2022-05-18 Publications Center edition](https://publibfp.dhe.ibm.com/epubs/pdf/c2827730.pdf) | [1,201 headings](../../../kb/data/db2z13-sql-reference.json) in chapters 1–8 and appendix A | 3,026 |

The [current SQL PDF](https://www.ibm.com/docs/en/SSEPEK_13.0.0/pdf/db2z_13_sqlrefbook.pdf)
returned HTTP 403 during this review. The SQL index is an **archival baseline**.
It can miss newer syntax. The edition matches the [prior ALTER review](alter-table-manual.md).
Use current IBM documentation for syntax decisions. Existing reviews retain
their own editions, source scope and function-level gates.

Each index records the PDF SHA-256 and one-based printed page numbers.
Add the recorded offset to get the physical PDF page. A new edition at the
same IBM URL can change pagination. No PDF or extracted body text is vendored.

## Checks and boundaries

- Compared the utility inventory with chapter 1, p. 3, and the opening descriptions
  of chapters 9–35 and 37–47. The [utility chapter](../../../kb/utilities.md)
  identifies the additional sections reviewed for invocation, monitoring,
  availability, allocation, checking and materialization. Appendix programs
  remain separate from the packaging list.
- Extracted bookmarks from both PDFs and checked the chapter boundaries. Retained
  shared page numbers and repeated headings. Excluded front matter, part dividers,
  notices, glossary and alphabetical back indexes.
- Counted 158 chapter 7 statement headings from ALLOCATE CURSOR through WHENEVER,
  including family overviews and variants. The 11 explicit CREATE forms in the
  [normalized inventory](../../../kb/data/db2z13-create-ddl.json) all resolve to
  headings across seven object families. Implicit placement has no separate
  statement. The other 147 headings include DML, authorization and ALTER forms.
  A missing CREATE link says nothing about partial checker or trigger support.
- This audit covers navigation and inventory links. It does not establish
  coverage of every syntax diagram, clause, default, restriction or combination.
  See [checker gaps](../../roadmap.md#current-checker-gaps). No Db2, utility or
  product execution took place.

## Rebuild from IBM PDFs

Save an official PDF locally under the ignored `generated/utilities/` directory.
The optional indexer used pypdf 6.21.4. Normal queries and CI read the JSON
with the Python standard library. Rebuild each book independently.

```sh
.venv/bin/python -m pip install pypdf==6.21.4
.venv/bin/python tools/index_manuals.py utilities generated/utilities/manual.pdf
.venv/bin/python tools/index_manuals.py sql generated/utilities/c2827730.pdf
.venv/bin/python -m unittest tests.test_manuals -v
```

For a replacement edition, inspect its cover and notes, compare the bookmark
diff with the printed contents, revisit packaging and purpose summaries, and
update the tests and dated review. Check the chapter 7 boundaries before
changing the expected heading count. A new bookmark alone provides no basis
for changing a SQL model or checker rule.
