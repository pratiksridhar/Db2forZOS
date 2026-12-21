# Db2 13 for z/OS utilities

Use the [utility inventory](data/db2z13-utilities.json) to choose a utility and
the [manual index](data/db2z13-utility-guide.json) to find its options, prerequisites,
examples and restart guidance. The source is IBM's [Utility Guide and Reference](https://www.ibm.com/docs/en/SSEPEK_13.0.0/pdf/db2z_13_ugrefbook.pdf)
(`ibm-utility-guide-pdf`, SC28-2774-00, 2026-12-17). Pages below are printed pages.
Add 22 for the PDF viewer in this edition.

```sh
python3 tools/kb.py utilities
python3 tools/kb.py utilities --type stand-alone
python3 tools/kb.py utilities "REORG TABLESPACE"
python3 tools/kb.py utilities LOAD --json
python3 tools/kb.py search "CHECK-pending"
```

## What can run

**Online** means Db2 must be running. Application access during processing depends
on the utility, options and target. For example, check the access and concurrency
topics before choosing a REORG. Invocation paths include DB2I, the DSNU CLIST,
DSNUPROC or other JCL, and calls to DSNUTILV or DSNUTILU (pp. 1, 15–17, 1011).
The online inventory includes the control statements IBM lists alongside utilities.

**Stand-alone** programs run independently as JCL batch jobs. Inspect each
program's environment and data set requirements. For example, DSNJCNVU requires
Db2 down, while DSNJU008 can run with Db2 up or down (pp. 865–868, 873, 919).

**Packaging** on p. 3 distinguishes core functions from those requiring the
Db2 Utilities Suite for z/OS for general use. IBM exempts work on catalog,
directory and sample objects from the purchase requirement. Verify product
enablement, authority, maintenance level, function level, data sets and
concurrent access separately (pp. 5–7, 17). A listing here grants no authority.

### Online selection guide

| Goal | Core | Suite for general use |
|---|---|---|
| Define lists, data sets and processing options | LISTDEF, TEMPLATE, OPTIONS | |
| Move rows or supply a cursor | | UNLOAD, LOAD, EXEC SQL |
| Check data and structures | | CHECK INDEX, CHECK DATA, CHECK LOB |
| Maintain layout, access paths and space statistics | | REORG TABLESPACE, REORG INDEX, REBUILD INDEX, RUNSTATS, STOSPACE |
| Inspect dependencies or establish a consistency point | REPORT, QUIESCE | |
| Create, duplicate or consolidate recovery copies | | COPY, COPYTOCOPY, MERGECOPY |
| Recover objects or protect a subsystem or group | | RECOVER, BACKUP SYSTEM, RESTORE SYSTEM |
| Prune history | | MODIFY RECOVERY, MODIFY STATISTICS |
| Service the catalog, diagnose problems or repair data | CATMAINT, DIAGNOSE, REPAIR | |

### Stand-alone selection guide

All eleven programs in chapters 37–47 are core utilities.

| Goal | Programs | Printed pages |
|---|---|---|
| Convert bootstrap data sets (BSDS) | DSNJCNVB, DSNJCNVU | 871, 873 |
| Preformat active logs, change inventory or print the log map | DSNJLOGF, DSNJU003, DSNJU004 | 875, 877, 903 |
| Print the compression dictionary data set or estimate compression savings | DSNJU008, DSN1COMP | 919, 925 |
| Copy data sets or inspect pages | DSN1COPY, DSN1PRNT | 947, 989 |
| Format recovery logs or collect selective dumps | DSN1LOGP, DSN1SDMP | 971, 999 |

The appendix programs are searchable separately. DSN1SMFP reports on trace
records, DSNADMSB collects environment information for diagnosis, and DSNTSMFD
decompresses trace records (appendixes C–E).

## Checks that matter for DDL recreation

| Question | What to inspect | IBM pages |
|---|---|---|
| Did the utility actually touch an empty object? | On an unallocated DEFINE NO object, utilities such as CHECK DATA and COPY can issue DSNU185I and skip it. LOAD can allocate all partitions even when loading just one. Record allocation and messages before interpreting the result. | 11 |
| Does the index agree with its table? | IBM recommends CHECK INDEX before CHECK DATA. CHECK DATA checks enforced relationships and table checks. It skips informational referential constraints, so compare their definitions separately. | 83, 109 |
| Is the LOB itself sound? | Check LOB structure and values with CHECK LOB before CHECK DATA on a base table space with LOB columns. Use CHECK DATA for consistency across spaces. | 83, 125 |
| Has an ALTER taken effect? | For pending column alterations, materialization requires REORG TABLESPACE on the whole space with SHRLEVEL REFERENCE or CHANGE. FASTSWITCH NO precludes materializing pending changes. Separate before and after snapshots. | 543, 634 |
| Is the artifact for reload or recovery? | UNLOAD emits records for LOAD. COPY preserves pages for recovery. Preserve the load mapping or the image copy identity according to the test. | 135, 233, 805 |
| Did statistics change between runs? | RUNSTATS TABLESPACE can include table, column and index statistics. RUNSTATS INDEX focuses on indexes. Keep statistics changes separate from changes to DDL. | 727, 729, 742 |

For an online job, retain the control statements, utility ID, output, return
code, affected objects and before/after status. DISPLAY UTILITY reports job
status and phase. A stopped job can retain control of objects. Consult the
specific restart and termination sections before acting (pp. 41–50).
DISPLAY DATABASE shows object states (appendix B, p. 1013). When collection is
enabled, SYSIBM.SYSUTILITIES provides utility history from FL 501 and
SYSIBM.SYSOBJEVENTS provides object history from FL 504. Coverage varies by
utility (pp. 51–52).

The [product verification workflow](../docs/workflows/product-verification.md)
still requires catalog and behavioral evidence. These lookups do not generate,
validate or submit utility control statements or JCL.
