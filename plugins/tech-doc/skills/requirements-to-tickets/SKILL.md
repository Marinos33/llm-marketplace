---
name: requirements-to-tickets
description: Turn requirements in any form (spec, requirements document, functional or technical analysis, meeting notes, email thread, issue, or the user's own description) into a validated set of development tickets for any tracker, through a staged process with a human gate between stages — extraction, developer tasks verified against the real codebase, grouping, release slicing, ticket document, then optional ticket creation. Use whenever the user has requirements, written up or not, and wants to plan them or break them down into tickets, tasks, epics, a backlog or a sprint — "split this document into tickets", "break this spec into tasks", "plan the implementation of this document", "create tickets from these notes", "estimate this spec", "I received the requirements for the new version". Also use it to size or sequence work described in a document, or to decide what goes in which release. Prefer it over ad-hoc planning even when the user does not say "ticket".
user-invocable: true
---

# Requirements → tickets

## Why this process exists

**The source**, in this skill, is whatever carries the requirements: a spec, a requirements document, an analysis, meeting notes, an email thread, an existing issue, or the user's own description. It can be several of these.

A source describes intent. A ticket must describe work. The gap between them is where planning fails, and it fails in three specific ways:

1. **The source's technical claims are stale or wrong.** It will say "the client already exists", "see `page.component.html:10-40`", "reuse the shared token". Some of that is true. The parts that are false stay invisible until a developer is three days into a ticket. Every technical claim gets verified against the actual code before it reaches a ticket.
2. **Requirements are listed in document order, not dependency order.** Delivering them in that order produces half-working features and rework.
3. **The person who wrote the requirements is often not the person who will answer the open questions.** Those questions must surface during planning, with a named owner, not during implementation.

The staged process below exists to catch all three before any ticket is created. **Its value is in the gates, not the documents** — the documents are just what each gate reviews.

## The gates — non-negotiable

Stop and get explicit approval after **each** stage. Do not chain stages, even when the next one seems obvious, and even when the user seems in a hurry.

The reason is asymmetric cost: a misread requirement corrected at stage 1 costs a sentence; the same misread requirement found at stage 4 has already propagated into groupings, releases, and ten tickets. The gate is cheap; the propagation is not.

Two gates are stricter than the rest:

- **Never create anything in a ticket tracker until the user explicitly says to.** Stage 4 produces a *document* describing the tickets, and that document is a complete deliverable. Ticket creation is an optional, separately-authorized action. Tickets are outward-facing and awkward to unpick — a team may already have started reading them.
- **Never invent a requirement ID that looks like it came from the source.** If you find work the source does not cover, give it a visibly different prefix such as `TECH-001`. An invented `REQ-021` sitting among real `REQ-0xx` items will be read as a customer commitment by someone downstream.

Offer a stress-test between stages with the `grill-doc` skill. Planning documents are exactly what those are for, and the cheapest moment to break a plan is before it becomes tickets.

**Log every gate.** Each approval goes into a validation table at the top of the document it closes — stage / date / validated by / source (message, meeting, ticket). A blanket "I validate everything" is not verifiable six weeks later; a per-stage row is. When the user approves several stages at once, write one row per stage and quote the wording.

---

## Before stage 0 — Resume check and project rules

Before extracting anything:

1. **List `planning/`.** If documents from earlier stages exist (`01`–`05`, spin-off analyses), this is a resume, not a fresh start. For each stage say: done or not, validation date and validator (from the log), and age. Start at the first stage that is not validated. Never re-run a validated stage silently, and never skip a gate silently because its document exists.
2. **Re-measure stale numbers.** Any counter inherited from an earlier document (file counts, test counts, endpoints, screens) is recounted before it enters a ticket — documents age fast (a count of 100 files can be 130 a few weeks later). A closing condition like "same number of tests as before" must read "same number as measured in the first task".
3. **Read the project's `CLAUDE.md`** for the progress-note location (e.g. `docs/progress/<task>.md`) and any build/test/contract rules. Those rules target code changes; say explicitly which ones do not apply to a planning-only job, instead of applying or ignoring them silently.
4. **Read any previous tickets document** (`05-tickets*.md`) for conventions — see `references/ticket-conventions.md`.

---

## Stage 0 — Extract the requirements

**Ask up front** (each changes later documents, so asking late means rework):

- **Canonical source.** Which copy of the source is authoritative — repo, wiki, shared drive? Record its location and version. When two copies exist they drift (v1.1 in the repo vs "v1.0" in the wiki with renumbered risks); tickets then cite IDs the team cannot find. Check every later citation against the canonical copy. With several sources, also ask which one wins when they disagree.
- **Language.** Language of the documents, and whether technical terms stay in English.
- **Estimation.** Does the team size in S/M/L/XL? If not, drop size and risk-versus-size everywhere (stage 3, stage 4 header, recap table).

**Source already decomposed.** If the document is a technical analysis with its own IDs (`E01`, `S1`, `AC-xx`, `L0`…), keep those IDs as they are and invent none. Do not redo stage 1 from scratch: do the code-versus-document verification, and write only the deltas.

**Source without IDs.** Notes, emails, issues and descriptions rarely number their requirements. Split them into one requirement per observable behavior, number them `R-001`, `R-002`… in source order, and state in the inventory that these IDs were assigned here. Keep the verbatim passage next to each one, so the user can challenge the split at the stage 1 gate.

**Nothing written down.** When the requirements exist only in the conversation, write them in the user's words to `planning/00-source.md`, get the user's confirmation, and treat that file as the canonical source.

Get the full text, **including tables**. Requirements documents carry most of their substance in tables (Goal / Expected behavior / Business rules / UI-UX), and a paragraph-only extraction silently yields requirements that look thin and harmless. If a requirement seems suspiciously sparse, suspect the extraction before suspecting the source.

Extraction recipes per format are in **`references/extraction.md`** — read it for any source other than a single clean text file.

Produce a flat inventory before interpreting anything: **requirement ID, title, verbatim body**. Save it to your scratchpad. You will re-read individual requirements many times across the following stages, and re-extracting is slow and another chance to lose the tables.

Count the requirements and state the number. It anchors every later "is anything missing?" check.

---

## Stage 1 — Requirements → developer tasks

One section per requirement, in source order. This stage answers *what a developer does*, not *which lines they type* — going deeper wastes effort the implementer will redo anyway with better information.

Shape for each requirement:

```markdown
## <ID> — <short title, in the user's language>
**To do:** the observable outcome, one or two sentences.
**How:** the approach — named components, endpoints, patterns. Say what exists and what must be built.
**Projects:** which codebases or services are touched.
**Dependency:** what must exist first — other requirements, decisions, external teams.
**Mockup reference:** mockup URL, if any, verified by actually visiting it.
                          If you could not visit it (no browser), write
                          "URL not visited" or "taken from doc <NN>" — never leave it silent.
```

Then the part that carries the value.

### Verify every technical claim against the code

This is the heart of the process. Read **`references/verification.md`** before starting stage 1 — it catalogues the failure modes with examples, including the expensive ones:

- a client or service whose **name** says it targets the new API while its **wiring** points at the legacy one;
- an auth mechanism the source describes that the real service does not implement;
- file:line references that have moved;
- config that looks like runtime config but is compile-time, so "just change it" means a rebuild and a CI change;
- a dependency the build references but that is not installed at all.

Report contradictions **as contradictions**. When the code disagrees with the source — or with something the user told you — say so plainly and let the user decide. Silently overriding either one relocates the surprise to implementation time, which is the expensive place for it. This holds especially when the user has already answered a question: a stated answer the code contradicts is precisely the finding worth raising.

State *how* you verified something, not just the conclusion. "Confirmed by the comment in `X.cs:42`, which contradicts its own class name" lets the reader judge; "verified" does not.

### Gaps you discover

Real work the source omits — missing i18n infrastructure, an absent migration, no error path — belongs in the plan. Give it a distinct prefix (`TECH-001`, `TECH-002`), say in one line where it came from and why it is required, and flag it at the gate. It changes scope, so it is the user's call, not yours.

### Open questions

When a requirement cannot become a task without a decision, write the question with its options and their consequences, and route it to whoever can answer. Do not guess and move on: an assumption buried in a task description becomes a defect with no author.

Keep **one register** for the whole job, not prose lists scattered across documents (prose lists drop items):

| # | Question | Options | Decider (user / PO / tech direction / infra …) | Status |
|---|---|---|---|---|

Ask the user's own decisions **in one batch** with `AskUserQuestion`, recommended option first. Questions only third parties can settle stay in the register with a named decider; do not ask the user to guess for them.

### Approved artifacts that conflict

When a user decision contradicts an already-approved artifact (an ADR validated by tech direction, a signed-off spec), do not override it and do not drop the decision. Flag the conflict at the gate, name who must validate an addendum, and trace the addendum as a task inside a ticket.

**Deliverable:** `01-dev-tasks.md`. Gate.

---

## Stage 2 — Group

Group tasks that share a feature, a screen, or the same code. Number the groups **in realization order**, so the sequence reads without a separate diagram.

**Ask the splitting criterion for a ticket now**, not at stage 4: per repository, per technical dependency (Redis, SSE…), or per milestone. Groups merged at stage 4 invalidate stages 2 and 3 (stacked dated decisions, stale dependency table, versions that no longer match the tickets).

Per group: member requirement IDs, what it delivers as one coherent thing, what it depends on, which codebases it touches.

Then classify every group by codebase — purely A, purely B, or **cross-cutting**. Cross-cutting groups are where plans go wrong, so resolve them here rather than later:

- **Split** the group when its parts are independent (one part per codebase).
- **Defer** the whole group when it needs a coupling that does not exist yet. Building a temporary bridge you will demolish is worse than waiting — and worse still is shipping a change that removes a working feature before its replacement exists. Deferred items move to the out-of-scope document (see *Scope discipline*); they are not deleted.

Include a dependency diagram, ASCII is fine. Its value is making an impossible ordering visible at a glance.

**Deliverable:** `03-grouping.md`. Gate.

---

## Stage 3 — Slice into releases

Each release is **a coherent deliverable with a perceptible benefit** — not a bucket sorted by dependency or size. Dependency is a hard constraint (never schedule a group before what it requires) but it does not decide the ordering; user-visible value does.

Two things to get right:

**Independent tracks.** When the work splits across codebases with separate deployments, they are separate tracks with independent version numbering. Nothing forces them onto a shared calendar, and pretending otherwise invents dependencies. Verify it: if any group straddles both tracks, go back to stage 2.

**Sizing — only if the team estimates** (asked at stage 0). Relative sizes (S/M/L/XL), never days, unless the team's velocity is actually known — and state that assumption. Then call out any item whose *risk* exceeds its *size*. A data-model migration is often M in effort and the largest risk in the plan. That mismatch is the most useful thing this stage produces.

Per release: what changes for the user, the groups it contains, the mandatory internal sequence, and what it does **not** depend on — so it can be reordered.

**Deliverable:** `04-versions.md`. Gate.

---

## Stage 4 — The ticket document

One document, one section per ticket, written so **a developer who has never opened the source can do the work**. That is the criterion that matters: a ticket pointing at a document instead of containing the work will be misimplemented by whoever cannot find the document.

Default granularity: **one group = one ticket**. Confirm it — some teams want one ticket per requirement, and that changes the whole document.

**Ticket refs are not group IDs.** Number tickets `T01…` in final order, with a correspondence table group → ticket (gaps like G5, G6, G8 are noise). If tickets merge or split groups here, replay stage 3 or mark `03` and `04` as obsolete in their header before the gate. Do not leave them silently wrong.

**Write for the real reader.** The team sees the tickets and the canonical source, nothing else. In ticket text, never put local paths (`docs/planning/*.md`, `docs/mockup/*.png`), planning codes (`C9`, `Q2`, `G7`) or group IDs. Cite the canonical source (its URL, as asked at stage 0); if it has no URL the team can open, quote the relevant passage in the ticket. Define every project-specific acronym ("spike", "AC") in a glossary or inline.

**Before writing, look at one ticket of the previous release** (see `references/ticket-conventions.md`): read it in the tracker if a tool gives access, otherwise ask the user to paste one. Copy issue type, priority, labels and description format. If there is no precedent, ask.

**Every ticket carries these six sections.** They are not optional and not merged into each other — each answers a question a developer asks at a different moment, and a missing one sends them to ask a person instead.

**Clear, precise, concise.** Simple, unambiguous vocabulary: plain words, one term per concept (no synonym rotation), no jargon or vague words ("handle", "improve", "etc.") that two developers could read differently. Short sentences, one idea each. Name the exact endpoint, component, key or file instead of describing it. Cut anything the developer does not need to act. If a section reads like prose, turn it into a list; if it repeats another section, delete it.

```markdown
#### <ref> — <title>
**Ticket title:** <exact title, with the project's prefix convention>
**Project:** <project or repository>   ·   **Requirements:** <requirement IDs>   ·   **Size:** S/M/L/XL (only if the team estimates)

**Context**
Why this exists, and what state the code is in today. Name what already
exists and what does not — this is where verification findings belong.

**Scope — services to change**
Every codebase, service, API and app this ticket touches, named explicitly,
one line each with what changes in it. Say when a service is deliberately
NOT touched if a reader might expect otherwise.

**Tasks**
One merged section: the detailed work AND its checklist. Each task is one
checkable line naming the concrete thing to do — endpoint, component,
migration, config key — with a short sub-detail only when the line alone is
not enough. Concrete enough to start; not line-by-line. Written as a `- [ ]`
checklist in the document.

**Closing conditions**
Observable, checkable statements. Each one is something a reviewer can
confirm without asking the author what was meant.

**Dependencies**
Which tickets block this one, by reference. Say "none" explicitly when
there are none — a blank reads as an oversight.

**Documents, references and useful links**
Technical analysis, if any (exact section number and title), canonical
source (URL or quoted passage), mockup pages deep-linked to the
target screen, and any relevant ADR, ticket or repo path.
```

**Scope** and **Closing conditions** are the two sections most often skipped or written vaguely: `references/ticket-conventions.md` § _Writing a self-sufficient ticket_ says what each one must contain.

**Work with no source requirement** (architecture work, tech gaps). Use a visibly distinct reference (`H0`, `TECH-…`), write `Requirements: —`, and link the source ADR or analysis in the references section. Never reuse an ID that looks like a source ID.

**Revalidate every ticket against the analysis before the gate.** Once the tickets are written, re-read each one against the stage 0 inventory, `01-dev-tasks.md` and the verification findings. For each ticket check: every task traces to a requirement or a `TECH-` gap; no requirement, acceptance criterion or open-question decision was lost or reworded into something different; scope and dependencies match stages 1–3; every technical claim still matches the code verified at stage 1. Report each mismatch and fix it, or flag it, before showing the document. A ticket that drifted from the analysis is the most expensive kind of error here, because a ticket looks authoritative.

Close with:

- a recap table (ref, title, project, size if the team estimates, dependencies);
- a **coverage matrix** requirement → ticket: every stage 0 ID appears in a ticket or in "excluded". Build it from the stage 0 inventory, not from memory;
- an **"excluded on purpose"** section naming what was deferred and why. Without it, the next reader assumes an oversight and re-adds the work.

**Ship a check script** with the document (kept in the scratchpad or `planning/`): coverage (every requirement/AC ID in a ticket or excluded), cited sections exist, link count, orphan group references, dependency cycles, recap-table counters. Run it after every edit of the document.

Ticket conventions — project routing, title prefixes, required links, status, priority, assignee, link types — vary per organization and are the easiest thing to get wrong at scale. Read **`references/ticket-conventions.md`**, and confirm the conventions with the user rather than inferring them. When you have access to the tracker, verify them against existing tickets in the target projects: precedent beats assumption.

**Deliverable:** `05-tickets.md`. Gate.

---

## Stage 4b — Carry decisions back into the source

Before anything becomes real, reconcile the canonical source with the tickets:

1. Produce a **discrepancy report**: what the tickets say that the source does not (and the reverse), including cited IDs that no longer exist.
2. Ask the user **which copy is authoritative** (often "the tickets are").
3. Align the other copy, and bump its version.

**Gate** — then, and only then, stage 5.

---

## Stage 5 — Create the tickets (optional)

Only after the user explicitly approves this specific version of the document, and only if the session has a tool that reaches their tracker (connector or CLI). Otherwise the process ends here: the document is ready to be copied into any tracker.

1. **Verify against the live instance first, on the target project** — never a neighbouring one. Statuses differ per project (one says "To Do", another "Open"); read existing tickets of the project you will create in. Check that the projects exist, the issue type exists there, and the status and priority values are spelled as that instance expects. Localized instances are a common trap — status names are often translated while priority names are not.
2. **Create one test ticket first** and check the rendering: the **Tasks** section must appear as tickable checkboxes when the tracker supports them (convert `- [ ]` to its native format if needed), plus bold and tables. Delete or reuse the test ticket.
3. **Create in two passes.** Tickets cite each other, so keys do not exist yet: create everything with a provisional description, then edit each with the real keys.
4. **Post the links** (`blocks` / `is blocked by`) declared in the document.
5. **Write the created keys back into the document**, with the date.

If a field is rejected, stop and report rather than working around it. A ticket created with a silently-dropped field looks correct and is not.

---

## Scope discipline

**Out-of-scope material gets its own document, never deletion.** When something is excluded — an architecture project, a dependency on another team — move it to a dedicated document with full detail, a banner saying it is out of scope, and a pointer from every document that references it. Deleted context returns three months later as a rediscovery.

**Do not build coupling before its foundation exists.** If two systems must interact but the shared layer is not built, defer the interaction. Temporary flags and bridges are rework by construction; worse, they can remove access to a working feature while its replacement is still hypothetical.

**Track deferrals in both directions** — the out-of-scope document lists what was deferred *into* it, and the main documents note what left. A deferral nobody can find is indistinguishable from an omission.

---

## Recording decisions

Keep **one register**, `planning/decisions.md` (date, decision, reasoning, alternative rejected). Stage documents point to it instead of stacking dated sections that end up contradicting each other. When a decision changes a structure (merged groups, moved items), regenerate the affected tables rather than leaving them stale.

Every decision the user makes goes into that register and into the document it affects, with **the date, the decision, and the reasoning** — plus, when it matters, the alternatives rejected and why. Reasoning is what makes a decision reviewable six months later; a bare verdict just gets re-litigated.

When a decision has architectural consequences, record it in ADR form: Status / Context / Decision / Consequences / Alternatives rejected. The "alternatives rejected" section is the load-bearing one — it stops a discarded option from being proposed again, and it is what any stress-test attacks first.

When new information changes a decision's basis, say so at once and directly — "this fact makes option B cheaper than when we chose C" — rather than quietly re-arguing. New evidence is not the same thing as reopening a settled question, and the user decides which it is.

---

## Document conventions

Numbered files in a `planning/` directory, so reading order matches process order:

| File | Stage |
|---|---|
| `00-source.md` | 0 — only when the requirements were not written down |
| `01-dev-tasks.md` | 1 — requirements → tasks |
| `02-<subject>-out-of-scope.md` | anything excluded |
| `03-grouping.md` | 2 — grouping |
| `04-versions.md` | 3 — releases |
| `05-tickets.md` | 4 — tickets |
| `06+` | deeper analyses spun off later |
| `NN-tickets-<scope>.md` | later pass (part 2 of the source, another release) — or a sub-folder `planning/<release>/` holding its own 01–05 |

**The user edits these files too.** Before any programmatic edit (script, bulk replace), re-read the file. Use tolerant anchors, never exact-line matches. Treat the user's own changes as the truth: never overwrite them, and report any anchor that no longer matches instead of forcing it.

Write in the user's language. Keep cross-references as relative links — these documents are read as a set, and a broken link is how a set becomes a pile.

Maintain a progress note when the work spans sessions (stage status, files touched, last verified build/test result), so an interrupted session resumes from the document rather than from memory. Put it where the project's `CLAUDE.md` says (e.g. `docs/progress/<task>.md`); if it says nothing, use `planning/progress.md`.

---

## References

- **`references/extraction.md`** — pulling full text, tables included, out of `.docx`, `.pdf` and online documents; handling notes, threads and issues. Read at stage 0.
- **`references/verification.md`** — how to verify the source's claims against real code; catalogue of failure modes with examples. Read before stage 1.
- **`references/ticket-conventions.md`** — ticket metadata, project routing, link types, and how to confirm conventions against a live instance. Read at stage 4.
