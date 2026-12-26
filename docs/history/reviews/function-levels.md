# Released function levels, 2026-12-26

## Sources read

- IBM's Db2 13 overview table and all 12 Db2 13 level pages.
- IBM's Db2 12 overview table, its activation summary, and all 12 Db2 12 level pages.
- The catalog-level and PRDID pages for both releases.
- The 19 enabling APAR records, for PTF numbers and close dates.
- The V13R1Mnnn APPLCOMPAT table, rows for V13R1M509 and V13R1M510 only.

URLs are in [the source manifest](../../../kb/sources.md). The pages were read through a web
reader that can serve copies a few days or weeks old. The Db2 13 overview was dated
2026-11-10, and a request for a function level 511 page returned no such page.

## Findings

- IBM's Db2 12 overview table omits FL 509 and FL 510. Their own pages and APARs confirm both.
- V13R1M510 was recorded as announced in October. IBM released it that month (PH72548).
- The FL 100 capability list was partial and held an FL 500 item, reduced ECSA storage for
  IFI buffers. It now lists IBM's titles.
- Every catalog level in the tables appears in IBM's catalog-level lists.

## Boundaries

The object chapters and other APPLCOMPAT rows were not rereviewed. The TRANSFER OWNERSHIP
statement page available on the review date predated FL 510, so the new keywords come from
the APPLCOMPAT table. The linter treats `PUBLIC` as the start of a public alias
designator; that spelling is inferred, not read in a diagram. No Db2 or product
execution took place.
