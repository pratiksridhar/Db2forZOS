# Catalog of released Db2 for z/OS function levels

Every function level IBM has released, as of **2026-12-26**. Function levels began with
Db2 12. The highest released levels are **V13R1M510** for Db2 13 and **V12R1M510** for
Db2 12, which IBM calls the last Db2 12 level.

Data: [Db2 13](data/db2z13-function-levels.json), [Db2 12](data/db2z12-function-levels.json).
Use [function-levels.md](function-levels.md) for Db2 13 capabilities, DDL effects and
APPLCOMPAT gates. The Db2 12 entries are a release inventory, not a source for Db2 13
syntax.

## Db2 13

Sources: `ibm-db2-function-levels`, `ibm-db2-13-catalog-levels`, `ibm-db2-13-prdid` and each
linked level page.

| Function level | IBM release month | Catalog level | Enabling APAR | PTF | APAR closed | PRDID |
|---|---|---|---|---|---|---|
| [V13R1M510](https://www.ibm.com/docs/en/SSEPEK_13.0.0/wnew/src/tpc/db2z_fl_v13r1m510.html) | 2026-10 | V13R1M510 | PH72548 | UO09994 | 2026-10-14 | DSN1301B |
| [V13R1M509](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-509) | 2026-04 | V13R1M509 | PH70028 | UO07568 | 2026-04-22 | DSN1301A |
| [V13R1M508](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-508) | 2025-10 | V13R1M508 | PH66983 | UO05391 | 2025-10-17 | DSN13019 |
| [V13R1M507](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-507) | 2025-04 | V13R1M507 | PH64907 | UO02811 | 2025-04-15 | DSN13018 |
| [V13R1M506](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-506) | 2024-10 | V13R1M505 | PH62635 | UI98821 | 2024-10-18 | DSN13017 |
| [V13R1M505](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-505) | 2024-04 | V13R1M505 | PH59534 | UI96498 | 2024-04-12 | DSN13016 |
| [V13R1M504](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-504) | 2023-10 | V13R1M504 | PH54919 | UI94082 | 2023-10-19 | DSN13015 |
| [V13R1M503](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-503) | 2023-02 | V13R1M501 | PH51469 | UI90502 | 2023-02-13 | DSN13014 |
| [V13R1M502](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-502) | 2022-10 | V13R1M501 | PH47891 | UI82834 | 2022-10-13 | DSN13013 |
| [V13R1M501](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-501-installation-migration-may-2022) | 2022-05 | V13R1M501 | none | none | n/a | DSN13012 |
| [V13R1M500](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-500-migration-may-2022) | 2022-05 | V13R1M100 | none | none | n/a | DSN13011 |
| [V13R1M100](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=levels-function-level-100-migration-may-2022) | 2022-05 | V13R1M100 | none | none | n/a | DSN13010 |

V13R1M511 is not released. IBM names it only as a future level; see
[announced levels](function-levels.md#announced-levels).

## Db2 12

Sources: `ibm-db2-12-function-levels`, `ibm-db2-12-related-levels`, `ibm-db2-12-prdid` and each
linked level page.

| Function level | IBM release month | Catalog level | Enabling APAR | PTF | APAR closed | PRDID |
|---|---|---|---|---|---|---|
| [V12R1M510](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m510.html) | 2021-04 | V12R1M509 | PH33727 | UI75149 | 2021-04-28 | DSN12015 |
| [V12R1M509](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m509.html) | 2021-02 | V12R1M509 | PH33015 | UI73836 | 2021-02-05 | DSN12015 |
| [V12R1M508](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m508.html) | 2020-10 | V12R1M507 | PH29392 | UI71867 | 2020-10-01 | DSN12015 |
| [V12R1M507](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m507.html) | 2020-06 | V12R1M507 | PH24371 | UI70063 | 2020-06-15 | DSN12015 |
| [V12R1M506](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m506.html) | 2019-10 | V12R1M505 | PH16829 | UI65948 | 2019-10-18 | DSN12015 |
| [V12R1M505](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m505.html) | 2019-06 | V12R1M505 | PH09191 | UI63807 | 2019-06-21 | DSN12015 |
| [V12R1M504](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m504.html) | 2019-04 | V12R1M503 | PH07672 | UI61476 | 2019-02-25 | DSN12015 |
| [V12R1M503](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m503.html) | 2018-10 | V12R1M503 | PH00506 | UI58434 | 2018-09-11 | DSN12015 |
| [V12R1M502](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m502.html) | 2018-05 | V12R1M502 | PI95511 | UI55093 | 2018-04-26 | DSN12015 |
| [V12R1M501](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m501.html) | 2017-05 | V12R1M500 | PI70535 | UI45986 | 2017-03-28 | DSN12015 |
| [V12R1M500](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m500.html) | 2016-10 | V12R1M500 | none | none | n/a | DSN12015 |
| [V12R1M100](https://www.ibm.com/docs/en/SSEPEK_12.0.0/wnew/src/tpc/db2z_fl_v12r1m100.html) | 2016-10 | V12R1M500 | none | none | n/a | DSN12010 |

## Reading the tables

- **IBM release month** is the month in IBM's function-level documentation. **APAR closed**
  is the date in the APAR record, which can fall in an earlier month (Db2 12 FL 501,
  502, 503 and 504).
- **Catalog level** is the minimum the level needs before activation. FL 100 and FL 500
  share one in each release. A level that repeats the catalog level below it has no
  catalog update of its own.
- Levels without an enabling APAR arrive with the release itself.
- Db2 12 reports DSN12015 for FL 500 and every higher level, so its PRDID cannot tell
  those levels apart. Each Db2 13 level has its own PRDID.
- On the review date IBM marked the enabling APARs for Db2 13 FL 506 (PH62635) and
  FL 509 (PH70028) `YesPE`, meaning a problem was reported in the PTF. Check the
  current APAR and its fixing PTFs before applying either.

## Where IBM's pages disagree

- The Db2 12 overview table stops at FL 508. FL 509 and FL 510 have their own
  level pages, closed enabling APARs with PTFs, and entries in IBM's activation summary,
  so both are cataloged here.
- The Db2 13 PRDID page stopped at DSN1301A (FL 509) in the copy reviewed. DSN1301B comes
  from the FL 510 page.

## Db2 12 capabilities by level

Titles are IBM's. APARs in parentheses delivered the functional code.

### V12R1M510

Source: `ibm-v12-fl510`.

- No new capabilities. Activation checks that Db2 12 is ready to migrate to Db2 13: all Db2 12 function levels activated, catalog at V12R1M509, and recently used packages rebound recently enough

### V12R1M509

Source: `ibm-v12-fl509`.

- Support for tamper-proof audit policies (PH31180)
- High availability for accelerator-only tables (PH30574)
- Specify a compression algorithm at the table, table space, or partition level (PH31729, PH31730, PH31731)
- Temporal RI allows UPDATE or DELETE on the parent table (PH30208)

### V12R1M508

Source: `ibm-v12-fl508`.

- Migration of multi-table table spaces to partition-by-growth universal table spaces (UTS) (PH27370, PH27658, PH27659, PH27660, PH27661, PH27662, PH27663)
- FTB support for non-unique indexes (PH30978)

### V12R1M507

Source: `ibm-v12-fl507`.

- Application granularity for locking limits (NUMLKUS and NUMLKTS) (PH15342)
- Deletion of old statistics when using profiles (PH16345)
- CREATE OR REPLACE for procedures (PH24324)
- Newly supported passthrough-only expressions with IBM Db2 Analytics Accelerator (PH23042)

### V12R1M506

Source: `ibm-v12-fl506`.

- Alternative function names support (PH14712)
- Support for implicitly dropping explicitly created UTS and LOB table spaces (PH14452)

### V12R1M505

Source: `ibm-v12-fl505`.

- Improved Hybrid Transactional Analytical Processing performance (PI98630)
- Rebind phase-in for packages that are being used for execution (PH12186)
- New built-in functions for encryption and decryption with key labels (PH09506)
- Improved support for DECFLOAT columns (PH09797)
- Improved RUNSTATS performance with automatic page sampling by default (PH07220)
- Temporal and archive transparency support for WHEN clause on triggers (PH09794)

### V12R1M504

Source: `ibm-v12-fl504`.

- IBM z14 Huffman compression (PH04424)
- Prevent creation of new deprecated objects (PH02873)
- Newly supported built-in functions with IBM Db2 Analytics Accelerator (PH00224)
- New SQL syntax alternatives for special registers and NULL predicates (PH02646)

### V12R1M503

Source: `ibm-v12-fl503`.

- Enablement for replication of system-period temporal tables and generated expression columns
- Console message for catalog level or function level change
- Temporal auditing (PI95480)

### V12R1M502

Source: `ibm-v12-fl502`.

- Key label management for z/OS DFSMS data set encryption (PI90288)
- Explicit casting of numeric values to GRAPHIC or VARGRAPHIC (PI88790)
- Db2 12 migration process changes

### V12R1M501

Source: `ibm-v12-fl501`.

- The LISTAGG built-in function

### V12R1M500

Source: `ibm-v12-fl500`.

- Application enablement in the Db2 12 initial release
- Administrator function in the Db2 12 initial release
- Query performance in the Db2 12 initial release
- OLTP performance in the Db2 12 initial release
- Subsystem parameter changes in function level 500
- Command changes in function level 500
- SQL statement changes in Db2 12 function level 500
- Utility changes in function level 500

### V12R1M100

Source: `ibm-v12-fl100`.

- Virtual storage enhancements
- Optimization enhancements
- Subsystem parameters
- Various new-function APARs

## Updating this catalog

1. Read IBM's [Db2 13 function levels](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=db213-function-levels)
   page, then the new level's own page and enabling APAR.
2. Add the level to the JSON file with its source ID, then update this table and
   [function-levels.md](function-levels.md). Tests compare the chapters with the data.
3. Add APPLCOMPAT gates for new DDL syntax, and remove the level from `announced_levels`.
