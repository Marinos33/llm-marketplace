# Technical analysis of a technical project (migration, infrastructure, overhaul)

Use instead of `feature-analysis.md` when the work is not a feature with endpoints but a technical project: version upgrade, repository merge, infrastructure change, adoption of a shared library, CI pipeline. The document is then an **execution guide per topic**: each topic corresponds to a work package (usually a ticket), and the developer who opens their topic knows what to do without reading the rest.

## Success criterion

A developer reads only the section of their work package. They know what to change, where, in which order, with which value, how to check that it is finished, what can break, and how to roll back. If they would have to look for information elsewhere, repeat the useful line or refer to it with `§`.

## Document outline

Version table at the top, then the topic index (`## Topic index`), then `## 1. Title` to `## 8. Title`. A section that does not apply contains "None."

| Section | Content | Target size |
| --- | --- | --- |
| Topic index | Table: section number, topic | 1 line per topic |
| 1. Summary | What structures the work, as a list. One important fact = one line, with a `§` reference | 10 lines max |
| 2. Decisions made | Plain list, with no number, date or author ("The admin app stays in its own repository"), including what is out of scope | 1 line per decision |
| 3. Starting point | Comparison table of both sides, then only the inventories that are useful (e.g. browser storage) | 1 page |
| 4. Target architecture | Diagrams (runtime, code, authentication, branches), 6 maximum, with 3 to 6 lines of text each | 1 to 2 pages |
| 5. Execution guide per topic | One subsection per work package, same outline everywhere (see below) | 40 to 80 lines per topic |
| 6. Main risks | Risk and mitigation table | 15 lines max |
| 7. Glossary | Terms specific to the project | 15 terms max |
| 8. Sources | Documents by title, repositories, registries | list |

Sections 2 to 4 stay short: the execution guide (section 5) carries the document.

## Outline of a topic (section 5.x)

One `### 5.x Title` per topic. Same labels in the same order for all topics, in bold at the start of a line (`**Goal**`), kept in English:

1. **Goal**: one or two sentences.
2. **To do**: numbered, ordered list. One action = one sentence: what to change, in which file or repository, with which value. Put the code or configuration snippet in the action it illustrates, only if it saves the developer a question.
3. **Starting point**: the current state needed to act, in 3 to 6 bullets.
4. **Pitfalls**: what breaks if you get it wrong, with the mitigation, one line each.
5. **Done when**: observable criteria (command to run and expected result, check in the browser, test count).
6. **Rollback**: 1 to 3 lines.
7. **Depends on**: by section number (`§ 5.2`), never by ticket. "None." if nothing.
8. **Unblocks**: same.

If a topic exceeds 80 lines, it is too detailed or contains two work packages: split or reduce.

## Simple before complete

The reader is a developer in a hurry. Rules that have proved useful:
- One recommended path per action. Rejected variants fit in one sentence.
- A fallback option belongs only if the user asks for it, in a short block at the end of the topic: when to trigger it, what it changes, what it costs.
- No full script when a one-line command is enough.
- No exhaustive inventory of the current code. What matters: what the developer must change or must not break.
- If the user says a section is "too complicated", rewrite it shorter rather than explaining it: aim for a third fewer lines, keep the title.

## Check every claim in the code

Previous documents are leads, not facts. Before writing an action that depends on them, apply `../../requirements-to-tickets/references/verification.md`. The most frequent traps:
- A name proves nothing: read the real configuration (a "new" client may point to the old service).
- A value that looks like configuration may be compiled in (`define`, `fileReplacements`, `--base-href`): find where it is defined.
- Count (files, tests, call sites) instead of writing "many". Cite the file by its content, not by a line number.
- Look at the deployment scripts and the CI templates: a shared template often assumes one project per repository.
- A wrong fact from old documents is corrected in the section where it is used, as a simple statement. No "corrections to previous documents" section.

What cannot be verified now (cluster, identity provider, behavior of a tool) becomes an action of the topic with its expected result: "In dev, check that the token contains `roles`. If not, add the mapper." No tag, no "to be confirmed".

## Shared components: gaps and adaptations

When the project migrates to a shared library or design system, compare each component with its counterpart: inputs, outputs, types, default values. For each component:
- **At parity**: direct migration.
- **Insufficient** (a function in use is missing): adapting the library is a **task in its own right**, before the migration of the component. Table: component, what is missing with the real usage (number of sites and names), change to make in the library, migration it precedes.
- Library adaptations are additive (the default keeps the current behavior), tested in the library, published and reviewed before being consumed. Other consumers do not change.

## Relationship with tickets

Tickets cite the analysis, the analysis does not cite the tickets.

- **In the analysis**: no ticket identifier, no `H0`, no "ticket", no ticketing tool name. Sections refer to each other with `§`.
- **In a ticket**: cite the analysis by exact section number and title. Everything else about the ticket (sections, other references, links) follows the `requirements-to-tickets` skill. No local `.md` file, no decision number.
- **Stable section titles**: tickets cite them verbatim. Renaming a title requires updating the tickets in the same pass.
- A ticket restates the essentials of the section (goal, tasks, closing criteria) so that it can be read on its own, and refers to the section for details and snippets.
- When a decision changes the shape of the work package, update the section, the ticket concerned, the recap and the dependencies together.

## Writing with subagents

Write directly by default. For a document of several thousand lines, a subagent can preserve the context of the main conversation.
- When delegating, give a complete brief: sources, decisions, imposed outline, referencing rules, final checks to rerun.
- Ask for **writing in blocks to disk** (skeleton, then one section at a time) so that the user sees the file grow and nothing is lost if it is interrupted.
- If the agent is interrupted (usage limit, full context), restart it with an updated brief and tell it where to resume: it rereads its drafts and the file before writing.
- Check the result yourself with grep on the file. A report is not proof.
- Do not have two agents edit the same file in parallel.
