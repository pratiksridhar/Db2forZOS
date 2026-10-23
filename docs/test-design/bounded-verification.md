# Bounded verification of the tools

[tests/test_bounded_specs.py](../../tests/test_bounded_specs.py) checks the repository's own
Python tools against written properties. It checks every input inside a stated bound,
not a random or hand-picked sample. This document gives the method, each property and
its bound, the trusted base, and what a pass does not mean.

## Where the method comes from

Anthropic's October 2026 post
[LLMs are making formal software verification feasible at a much larger scale](https://www.anthropic.com/research/formal-verification)
described the following method:

- Take a test the developers already trust, such as a fuzz entry point.
- Turn it into a generic specification, for example "this entry point never crashes for
  any input under 64 MB".
- Prove that specification with the Rocq proof checker against formal semantics of the
  compiled RISC-V binary.

The post also warns about four things:

- A proof checker cannot tell whether the specification matches reality.
- A system that is allowed to patch the code can make any property hold. The post's
  remedy is to audit the patches.
- The specification and the assumed machine model form a trusted base that people must
  review.
- "Formally verified" does not mean "bug-free".

That pipeline does not transfer to this repository. The code here is Python, there is
no binary to model, and the repository has no proof assistant. Three ideas do transfer:

1. **Generic specifications from existing entry points.** "`ddl.py lint` reports
   findings and never raises" is the counterpart of "the fuzz entry point never
   crashes". Round-trip and agreement properties fit the same pattern.
2. **Bounded but complete claims.** Each property is checked for every input in a finite
   domain, the way the post's proofs cover every input under 64 MB. Inside its bound
   the result is a proof by enumeration, not a sample.
3. **An explicit, audited trusted base.** Every exception that a property tolerates is
   listed by name, with its reason. The test fails if the list grows or shrinks.

This is still not formal verification in the post's sense. It proves nothing outside the
bounds, and it trusts CPython and the oracles written in the test.

## Properties and bounds

| Property | Domain and bound | Size | Oracle |
|---|---|---|---|
| `tokenize` and `split_script` raise only `ParseError`; `inspect_sql` raises only `ValueError` | Every string of length 5 or less over `' " - / * ; CR LF space A 1` | 177,156 strings | Exception type |
| `tokenize` raises only `ParseError` for any single character | Every Unicode code point except surrogates. Numeric characters are also tried after `1` and after `.` | 1,112,064 code points | Exception type |
| `tokenize` and `split_script` accept the same scripts. Splitting keeps every token except the outer terminators. Statement text is a substring of the script. `inspect_sql` finds the same code semicolons as `tokenize` | The 177,156 strings above. The last check excludes strings with a lone CR (see below) | 177,156 strings | The three lexers checked against each other |
| A statement that passes `validate_statement` comes back from `emit_sql` then `split_script` unchanged, apart from surrounding whitespace and leading `--` lines | The 177,156 strings, for kind `sql` with `;` and kind `sql_pl` with `@` | 177,156 × 2 | Text equality |
| `analyze`, then `diff` of the report with itself, raise nothing for malformed DDL | Every token-prefix truncation and every single-token deletion of every statement in [the varied exemplar](../../examples/varied-schema.sql) and [its product-style regeneration](../../tests/fixtures/varied-schema-regenerated.sql), each run as a one-statement script | 4,274 scripts | Exception type |
| Every valid combination of every compiler model builds a case that passes `validate-case`. Its source lints PASS, and the diff against its reference replay has no `missing` or `different` entry | All valid combinations of all six models, not the pairwise sample | 713 combinations | Case schema, `lint` status, `diff` status |
| The diff tells apart every pair of combinations that differ in exactly one axis, except the listed omitted-versus-default pairs | Every such pair in the four models whose objects the diff compares | 4,584 pairs | `RESOLVED_DEFAULTS`, which must match exactly |
| `select_cases` reports exactly what it covers. `complete` is true exactly when every required interaction is covered. Without a budget it always completes | Every nonempty subset of the 2×2×2, 2×3 and 4-value spaces; every strategy; budgets none, 1 and 2 | 3,996 runs | Coverage recomputed independently in the test |
| `order_nodes` returns a dependency order when one exists, and refuses otherwise | Every dependency graph on 4 labelled nodes, self-loops included | 65,536 graphs | Some permutation respects every edge |
| `derive_status` follows the [product-verification status rule](../workflows/product-verification.md). A case is never `pass` while a required phase lacks a passing latest attempt | Every expected outcome, stored status and probe flag, with every latest result (absent, pass, fail or blocked) for each of the five phases | 57,344 records | The written rule |

The whole module runs in about 15 seconds as part of the normal unit-test run.

On 2026-10-23 the same truncation and deletion mutants were also run, once, over every
`.sql` file under `examples/` and `tests/fixtures/`, including the 1,000-table workload.
That was 416,699 scripts and about four minutes, and no exception occurred after the
fixes below. The run is too slow for the unit suite, so it is recorded here only.

## Checking the specifications themselves

A specification that cannot fail proves nothing. On 2026-10-23 each property was shown
to fail on code that broke it:

- With the tool fixes below reverted, the lexer, framing and entry-point properties
  failed, and each failure named a counterexample.
- With planted faults, the coverage, ordering and status properties failed. The faults
  were: `complete` always true, pairs not tracked, sorting by dependency count,
  `in_progress` reported as `pass`, and the probes phase ignored.
- The diff-sensitivity property failed when the diff ignored LOCKSIZE, SEGSIZE, AUDIT or
  FREEPAGE.

It did not fail when the diff ignored COMPRESS, because no model varies COMPRESS. A
property covers only the axes the models declare.

## Defects found and fixed

| Defect | Input that showed it | Fix |
|---|---|---|
| `ddl.py lint` exited 2 with `error: 'table'` instead of reporting a finding | `CREATE UNIQUE INDEX QAV;` and 161 other truncated or damaged index statements in the 4,274-script corpus | `Checker.index` stops at an index whose parse ended before `ON` |
| Same failure, reported as `error: 'database'` | `CREATE TABLE QAV.T (A INT) IN DATABASE;` and 2 other damaged table statements | `_parse_table` records `IN DATABASE` placement only after it reads the name |
| `tokenize` and `split_script` raised `AttributeError` | Any of 128 non-ASCII digits outside literals and comments, such as `²` | A number starts with an ASCII digit, and `NUMBER` matches ASCII digits only |
| A statement framed by `emit_sql` could disappear when split again | `-- c` followed by a lone CR, then `VALUES 1` | `validate_statement` rejects a lone CR (see below) |

No property was weakened to let a fix pass. Two tolerances were written in after the
behavior was observed: leading `--` lines may drop out in the round trip, and lone-CR
strings are excluded from the semicolon agreement. Both are stated in the table above
and pinned by their own tests. Each fix has a regression test.

### Lone carriage return

The Db2 13 [SQL comments](https://www.ibm.com/docs/en/db2-for-zos/13.0.0?topic=statements-sql-comments)
topic (`ibm-sql-comments`, page last updated 2026-09-03, read on 2026-10-23) says:
"Simple comments are introduced with two consecutive hyphens (`--`) and end with the
end of a line." It does not name the characters that end a line, so it does not say
whether a CR on its own ends one. The repository's lexers disagree on this point:

- `inspect_sql` ends a `--` comment at CR or LF.
- `split_script` and `tokenize` end it only at LF.

No IBM text settles it, so the generator refuses the ambiguous input instead of
choosing a dialect. A CR inside CR LF is accepted. `split_script` still reads a lone CR
inside a `--` comment as part of the comment when it lints arbitrary files.

## Recorded behavior, not changed

The following behaviors are pinned or listed so that changing them is a deliberate
decision. None of them is assessed as a defect against IBM text.

- `split_script` keeps a leading `/* */` comment in the statement text but drops a
  leading `--` line. No model SQL starts with a comment today.
- A script segment that holds only a bracketed comment followed by the terminator, such
  as `/**/;`, becomes a statement with no tokens. `lint` reports it as an unrecognized
  statement. A segment that holds only `--` comments is skipped.
- Under `CURRENT RULES 'DB2'` the diff treats an omitted delete rule and an explicit
  `RESTRICT` as the same definition, without an `equivalent-default` entry. It reads
  both scripts under one profile. If the replay environment used `CURRENT RULES 'STD'`,
  the omitted form would mean `NO ACTION`.

## Trusted base and limits

A pass trusts all of the following:

- CPython and its `re` and `unicodedata` behavior.
- The oracles written in the test module.
- The example profile.
- The KB statements of defaults that `RESOLVED_DEFAULTS` cites.

It proves nothing about:

- Inputs longer than the bound. A defect that needs six or more characters, or a
  character class outside the alphabet such as `#`, `@`, `{` or a non-ASCII letter, can
  pass. This includes the `--#SET TERMINATOR` directive.
- Lint and diff behavior beyond the two corpus files and the two mutation operators.
- Db2 acceptance, product behavior or catalog contents. Those still need the
  [product verification](../workflows/product-verification.md) workflow.

## Extending

- Add a property only together with a planted fault that makes it fail.
- Grow a bound by enlarging the alphabet, the length limit or the corpus. Keep the run
  time of the whole module under about 30 seconds.
- Add a tolerated exception, such as a new omitted-versus-default pair, only with the
  KB or IBM source that justifies it.
