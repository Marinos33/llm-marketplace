---
name: technical-analysis
description: Write a technical analysis as Markdown, from a functional analysis, a requirements document or a technical project (migration, repository merge, pipeline, infrastructure, shared library). Two steps - a tagged exploration file (facts from code and DB, contradictions between documents, brainstorm, open questions, decision log), then a clean implementation guide with no open point left (API contracts, impacted services, data model, HTML mockups, acceptance criteria, Mermaid diagrams, or one execution guide per topic). Use when the user asks for a "technical analysis", a "technical document", a "technical spec", a technical annex, a report of contradictions between documents, to "describe what to do technically for each point", to "brainstorm the storage / the architecture", or to rewrite an existing technical analysis, even without naming this skill. Runs after functional-analysis and before requirements-to-tickets.
user-invocable: true
---

# Technical analysis

Two files, in this order, in the folder agreed with the user (default `docs/`):

1. **Exploration** `Exploration_<project>.md`: working file. Tagged facts, contradictions, brainstorm, open questions, decision log. May be long. Not delivered.
2. **Technical analysis** `Technical_analysis_<project>.md`: deliverable. An implementation guide that reads as if it had always been clear: no tag, no open point, no trace of the discussion.

The evidence lives in the first file so that the second one can stay clean. The user validates every decision and often edits the files by hand, so nothing is guessed and every fact comes from a source that was read.

`python3 "${CLAUDE_SKILL_DIR}/scripts/lint_analysis.py" [--exploration] <file>` checks both files (`python` instead of `python3` on Windows). Tickets come later (`requirements-to-tickets`).

## Guiding principle: a guide for developers

A developer must be able to implement each part without asking another question or rereading the functional analysis.

- **Light current state**: a few lines to a third of a page per service touched. Only what changes how to implement: endpoints, reusable patterns (with the file to copy), constraints of the current code, callers not to break. No exhaustive inventory, no history.
- **Implementation guide**: everything else. For each component, what to create or change, where (project, folder, model file), with which contracts, in which order, and how to verify.
- **Reread test**: for each section, ask "can a developer start coding with this?". If it only describes or justifies, shorten it.
- **Ticket test**: a developer who opens only the section their ticket cites knows what to do, in which order, and how to check that it is finished.

## Two forms

| Form | When | Outline |
| --- | --- | --- |
| Feature | new endpoints, screens, data model | `references/feature-analysis.md` |
| Technical project | version upgrade, repository merge, infrastructure, CI pipeline, adoption of a shared library | `references/project-analysis.md` |

Choose according to the source. If in doubt, ask during framing.

## Rules (non-negotiable)

1. **Fixed outlines.** Same numbered sections, same order as the reference. A section that does not apply stays, with "None."
2. **Tags in the exploration only.** There, every fact carries a tag. `[Code]` was read by you at `file:line`, never copied from an agent report unread. The final file has no tag, no question code, no option code.
3. **Final = decisions only.** Never "to be confirmed", "TBD" or a question. Something that can only be checked later becomes an action with its expected result: "In dev, check that X returns Y. If not, set Z."
4. **Check before you ask.** Anything a tool can answer (code, read-only DB, generated SQL, a sandbox project) is checked first. The user only receives decisions.
5. **Do exactly what was asked.** No ticket, no implementation. Do not run scripts against a database; scripts in the document are drafts, and it says that they were not executed.
6. **Language**: ask once. Requirement IDs, original titles, code identifiers and the topic labels of `project-analysis.md` stay verbatim.

## Process

### 1. Frame (one `AskUserQuestion` batch)

- Source: location, canonical version, official link.
- Project name, version, document author, output folder, language.
- Repos to read and databases reachable (read-only; which environment).
- Imposed technical constraints. Check two in the project: the API versioning rule, and the shared UI library if there is one (where to read its docs and code). Do not add others.
- Mockups location and requirements to exclude.

### 2. Collect the sources and read the code

- Read the source in full (a large file in chunks; if a URL is not accessible, ask for an export), then all linked or provided documents, then the code of the services concerned.
- For each service touched: endpoints, conventions (auth, errors, logging, DI, CI/CD), data model, callers. Search for **all** callers of a modified endpoint: a forgotten caller is the most frequent source of errors.
- Previous documents are leads, not facts. Method and failure modes: `../requirements-to-tickets/references/verification.md`.
- Small scope → read directly. Several large independent areas → read-only sub-agents in parallel, each prompt with the question, the repo path, "cite `file:line`", "say *not found* explicitly" and "no fix proposals". Open the cited line or rerun the count before it enters the document.

### 3. Write the exploration

Copy `references/exploration-template.md`, fill it section by section.

- §3 lists every contradiction instead of settling it, even though the most recent document prevails by default.
- §4 brainstorm **only for complex points**: storage, concurrency, performance, API contract, cross-repo impact.
- §5 every doubt becomes a question. §6 every check you can run becomes a verification.

If the user only asked for a report of contradictions, stop here and deliver this file.

### 4. Close the exploration

Loop until nothing is open:

1. Run the checks of §6 yourself; record result and method.
2. Ask the rest with `AskUserQuestion`, up to 4 questions per batch grouped by theme: the problem in 2-3 plain sentences, 2-4 options with their consequences, recommended option first. A free answer is a decision in its own right: use it as is.
3. Apply each answer at once: question → `closed`, line in the decision log (§7), update of the facts, findings and brainstorm it changes. An answer can open new questions. "Later" or "do nothing" is a valid decision: the subject goes out of scope.
4. Queries only the user can run (production): write them in §6 with the expected shape, and tag the pasted result `[Prod]`. Dev and prod data differ: compare, never mix.
5. Stop when `python3 "${CLAUDE_SKILL_DIR}/scripts/lint_analysis.py" --exploration <file>` prints `OK` **and** the user has no more point. Say "0 open points", then wait for a go before writing the final file.

### 5. Write the technical analysis

Follow the outline of the chosen form. Write to disk in blocks: skeleton, then one section at a time. For a very long document, see `project-analysis.md`, "Writing with subagents".

Every requirement ID of the source is covered by a section or listed as out of scope.

If the user changes their mind later, log it in the exploration, then replace the old plan everywhere (analysis, tickets, recap, dependencies). Keep no trace of it, except as a short fallback block (trigger, effect, cost) if the user asks for one.

Annexes only on request (e.g. SSE: principle, setup, examples): separate file, same rules.

### 6. Verify before reporting

1. `python3 "${CLAUDE_SKILL_DIR}/scripts/lint_analysis.py" <file>` must print `OK`. Read its `WARN` lines and settle each one. It fails on English phrases and only warns on the common French ones ("à confirmer", "point ouvert"...): for another language, also search for the equivalents of "to be confirmed", "open point", "as of".
2. Reread the whole file once. Check: every requirement ID is covered; each endpoint of the table exists in detail; each service of the matrix has its section; every number and claim is in the exploration with its source; nothing is left over from an earlier version.
3. If tickets already cite the analysis: every section number and title they cite exists identically (compare with a script, not by eye).
4. Report **verified**, **assumed** and **not checked** (build, tests, runtime, execution of scripts). Never call it validated on static checks alone, and never rely on a sub-agent's report.

### 7. Gate

Show the path of each file. Offer `grill-doc` to stress-test the analysis; its questions go into §5 of the exploration, not into the final file. After each round of feedback: edit, lint again, check the changed sections and the references to them. When the user validates, set version 1.0 and offer `requirements-to-tickets`. Do not start it. Publishing the document elsewhere is external: confirm the location first.

## Writing style

Simple, direct, short. The reader is a developer in a hurry.

- Simple, common words. One term per concept, everywhere.
- Technical terms in English, never translated, even in a document written in another language: `string`, `flag`, `token`, `payload`, `endpoint`, `handler`, `cache`, `timeout`, `retry`, `worker`, `queue`, `lock`… Contract tables use the types of the code (`string`, `int`, `boolean`, `guid`, `datetime`), not "text" or "yes/no".
- Short sentences, one idea each, active verb. No introduction, conclusion or repetition.
- Table, list or code snippet rather than a paragraph. A paragraph is 3 sentences at most.
- One recommended path per action. Justify a choice in one sentence, only if the developer needs it. A rejected variant fits in one sentence; the full comparison stays in the exploration.
- If a section becomes complex, split or simplify it before showing it. If the user finds it "too complicated", rewrite it much shorter, without changing its title.

## Content of the final file

- **Version table** at the very top, before the first section:

  | Author | Version | Date |
  | --- | --- | --- |
  | First name Last name (with Claude) | 1.0 | DD/MM/YYYY |

  The author owns the document (given by the user, never guessed). One line per version, most recent last, no "changes" column. 0.x before validation; minor (1.1) for a correction or an integrated decision; major (2.0) for a change of scope or contract.
- **Complete API contracts**: route with version, method, parameters, body, response model (fields, types, nullability), HTTP codes, business error codes. Justify search POSTs.
- **Impacted services**: only those where work is really done.
- **Acceptance criteria** that can be checked, with edge cases and errors.
- **Mockups in HTML in the document**, no image and no link in their place. Fictitious data. Technical rules: `../functional-analysis/SKILL.md`, "Mockups".
- **Mermaid diagrams**: follow the conventions of the `tech-doc:mermaid-diagram` skill.
- **Self-contained**: the document is often shared alone. No local `.md` file, no local path. Documents are cited by title and date, with their official link if there is one. Repository paths and classes may be cited, without line numbers: they age within days.
- **Annexes**: write `[SSE annex](<<LINK: SSE annex>>)` until the final location is known. A placeholder left in the shared document is an error.
- **No survey dates or attribution**: no "as of DD/MM", no "decided by X on Y". Only the version table and the dates of the sources remain.
- **No ticket cited**: tickets cite the analysis, never the reverse. Details in `project-analysis.md`, "Relationship with tickets".
- **No invented action**: never write that a person has been informed or that an action is decided if no source says so.
- **No secret and no personal data**: do not copy a secret found in a source; remove session or identity parameters from links.

## Editing an existing file

- Reread it before any change: the user edits by hand. Never rewrite it in full unless asked, and do not undo their changes. When they say they are done, check for broken references.
- Keep the line endings of the file (CRLF or LF).

## Related

- `functional-analysis`: produces the input.
- `requirements-to-tickets`: turns the validated analysis into tickets.
- `mermaid-diagram`, `grill-doc`: diagrams and stress-test.
