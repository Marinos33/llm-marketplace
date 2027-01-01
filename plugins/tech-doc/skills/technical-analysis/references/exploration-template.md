# Exploration – template

Working file. Long is fine; every fact has a tag and a source. Copy, fill, keep the order. Empty section → "None." In another language, translate everything except the `Status` header and its values (`open`, `closed`, `to do`, `done`), the tags and the word `Legend`: the lint reads them.

````markdown
# Exploration – <Project> v<version>

Legend: **[Code]** read in the code (`file:line`) · **[DB]** read-only query (environment, date) · **[Prod]** result provided by the team · **[Source]** written in a document (title, section, date) · **[Decision]** · **[Inference]** · **[Proposal]** · **[Unknown]**

## 1. Scope and sources
| Source | Use | Limit |
| --- | --- | --- |

Repositories: … · Databases: … (environment, read-only) · Functional analysis or requirements document: link, version.

## 2. Facts collected
| # | Fact | Tag | Source |
| --- | --- | --- | --- |
| F1 | | [Code] | `file:line` |

## 3. Contradictions and gaps
| # | Family | Finding: what each source says | Sources | Impact | Recommendation | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C1 | documents | | F3, F5 | | | open |

Family: `documents` (two documents disagree) · `not covered` (no source answers) · `code` (a document and the code disagree). State which source is the most recent: it prevails by default, but the finding stays listed until the user confirms.

Status: `open` · `closed`.

## 4. Brainstorm (complex points only)
### 4.1 <Subject> (<ID>)
**Problem**: one sentence.
**Constraints**: facts (reference F#).

| Option | Description | + | − |
| --- | --- | --- | --- |
| A | | | |

**Recommendation**: option, reason in one sentence.

## 5. Open points
| # | Question | Subject | Options | Status | Answer | Date |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | | 4.1 | A / B | open | | |

Status: `open` · `closed`.

## 6. Checks
| # | To check | Method | Result | Status |
| --- | --- | --- | --- | --- |
| V1 | | code / read-only database / generated SQL / query run by the team | | to do |

Status: `to do` · `done`. Queries for the team to run: full text below the table, expected result.

## 7. Decision log
| # | Date | Decision | Reason | Decided by | Affects |
| --- | --- | --- | --- | --- | --- |
| D1 | | | | | section of the analysis |
````

End of exploration: no `open` or `to do` cell left, no `[Unknown]` left (`lint_analysis.py --exploration`).
