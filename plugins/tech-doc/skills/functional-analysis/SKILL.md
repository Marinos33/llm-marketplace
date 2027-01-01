---
name: functional-analysis
description: Write a functional analysis as one Markdown file from requirements in any form (spec, requirements document, meeting notes, email thread, issue, or the user's own description; .docx, .pdf, .md or plain text) — one user story per requirement, mockups redrawn in editable HTML, every statement tagged with its source, scope and open questions kept in fixed sections. Use when the user wants to "do the functional analysis", "turn this document into user stories", "write a functional spec card", "analyze these requirements before splitting them into tickets", or to rewrite/restructure an existing analysis. Runs before the requirements-to-tickets skill (which turns the validated analysis into tickets).
user-invocable: true
---

# Functional analysis

Output: **one `.md` file** a product owner and a developer can both read. It says _what must change for the user_, not _which lines to type_. Tickets come later (`requirements-to-tickets`).

**The source**, in this skill, is whatever carries the requirements: a spec, a requirements document, meeting notes, an email thread, an issue, or the user's own description. It can be several of these.

## Rules (non-negotiable)

1. **Fixed structure.** Use the skeleton in `references/structure.md` — same sections, same order, same card format for every requirement. Never invent sections, never reorder. Empty section → keep it, write "None."
2. **Concise.** Short sentences, one idea each, plain words, one term per concept. Lists over prose. No intro paragraph, no recap, no repetition between sections. A card that exceeds one screen without mockup is too long: cut.
3. **Cite every source.** Every statement carries a tag (see _Source tags_). A statement with no tag is not allowed. Name the exact artefact: requirement ID and figure number (plus the document when there are several), `file:line` for code, note file for team notes. Never present an inference as a fact.
4. **Mockups are real HTML, inside the `.md`.** Redraw each source figure as a faithful, editable HTML screen under its user story (see _Mockups_). No image links to source screenshots in the final file.
5. **Write in the user's language** (ask once if unclear). Keep requirement IDs and original titles verbatim.
6. **Do exactly what was asked.** One analysis file, plus an out-of-scope file only when something is excluded. No tickets, no unrequested variants.

## Process

### 1. Ask first (one `AskUserQuestion` batch)

- Source location and which copy is canonical (file, URL, version). Several sources → which one wins when they disagree.
- Language of the document.
- Extra inputs: team notes (`note.txt`), mockup folder, repos to check.
- Requirements already done or to exclude (the PO often knows).
- Check code now? (yes → list repos.) Without it, every card says "Code status: not checked".

### 2. Extract

Full text **including tables** — requirements live in tables (Goal / Behavior / Rules / UI-UX). Recipes: `../requirements-to-tickets/references/extraction.md`. For `.docx`, also unzip `word/media/` to get the figures; open each image to read it. Save an inventory (ID, title, verbatim body, figure numbers) in the scratchpad and **state the requirement count**. It anchors every "is anything missing?" check.

Large source (more than ~10 files or docs + code): delegate extraction or code reading to a sub-agent; give short progress updates.

Source without requirement IDs (notes, issue, description) → one requirement per observable behavior, numbered `R-001`, `R-002`… in source order. Say in §6 of the file that these IDs were assigned by the analysis. Requirements only given in the conversation → save them in the user's words to a file, get the user's confirmation, and use that file as the source.

### 3. Check the code (only if asked)

Per requirement, state what exists, what is missing, what contradicts the source. Method and failure modes: `../requirements-to-tickets/references/verification.md`. State **how** you checked (file:line, static read, build, test). Contradiction between source, notes and code → report it as a contradiction and add an open question. Never override silently.

### 4. Write the file, section by section

Follow `references/structure.md`. Write long files section by section, not in one block.

- One card per requirement, **source order**, same ID as the inventory. Group cards under thematic sub-sections (3.1, 3.2…).
- Team notes override the source wording only when the user says so; tag them `[Note]` and write the conflict in the card.
- Excluded requirement (done, duplicate, deferred, other team) → move to section _Out of scope_ with the reason. Also write `Out_of_scope_<project>.md` when it needs more than a table row. Never delete.
- Decision taken during the session (scope change, reinterpretation) → write it in the card **with date and reason**.

### 5. Verify before reporting

Re-read the whole file once. Check: every requirement ID is in a card or in _Out of scope_ (coverage); every statement has a tag; every user story has its mockup or an explicit "No mockup in the source"; every HTML mockup is valid (see _Mockups_); open-question numbers match the references in the cards; links and file names exist. Report what was **verified, assumed, not checked**.

### 6. Gate

Show the file to the user. Fix and re-read after each round of feedback. When the user says it is validated, offer `technical-analysis` (or directly `requirements-to-tickets` when no technical design is needed) as next step — do not start it.

## Source tags

| Tag             | Meaning                                                      |
| --------------- | ------------------------------------------------------------ |
| **[Source]**    | Written in the source. Add ID / figure: `[Source REQ-007, fig. 9]` |
| **[Note]**      | Team notes that complement the source                        |
| **[Code]**      | Verified in code. Add `file:line` and the method             |
| **[Decision]**  | Taken by the user during the analysis. Add date              |
| **[Inference]** | Analyst deduction, to validate                               |
| **[Unknown]**   | Information missing                                          |

A tag covers its sentence. Mixed sentence → split it. Section _Analysis sources_ lists each source, what it was used for and its **limit** (not read, static only, local prototype…). A source not consulted is stated as not consulted.

## Mockups

A mockup is a **real, faithful HTML rendering of the screen**, not a wireframe sketch and not a list of fields. Someone must be able to compare it with the source figure side by side and see the same screen.

Fidelity (required):

- **Reproduce the figure fully:** page header, navigation, page title, filters, tables with realistic rows (3 to 5), badges and status colours, buttons (primary / secondary / disabled), tabs, modals, toggles, checkboxes, selects, empty states. Same layout, same order, same labels **copied verbatim** from the figure (and from the app's i18n files when the code is available).
- **Match the real product look:** when the front code or a screenshot is available, take its colours, font, spacing and component style (read the stylesheet / theme tokens). Otherwise use one neutral palette and say `[Inference] style taken from the source figures`.
- **Show the states the story is about**, each as its own block with a bold caption: default, selected, error, empty, disabled, modal open. Never merge them into one overloaded screen.
- **Realistic sample data** (plausible names, dates, counts), not "Lorem" and not "xxx". Mark data as illustrative in the source line.
- Draw **what the source says**, not a redesign. A change the user decided (`[Decision]`) is drawn as decided, with a one-line note under the mockup.
- Figure unreadable, missing, or contradicting a decision → draw the intended version and add `**To redo / to confirm:** <why>`. Never leave it out. Requirement without figure → "No mockup in the source." — draw one only if the user asks.
- Flows and states stay in ` ```mermaid ` blocks, following the `tech-doc:mermaid-diagram` skill. HTML is for screens.

Technical rules (so it renders and stays editable):

- Under each user story, titled `**Mockup**`, then one source line: `*Source: figure N (<document, date, origin>). Redrawn in HTML, illustrative data.*`
- **Pure HTML, inline `style="…"` only.** No `<script>`, no external CSS / image / font / icon, no `<style>` block (many viewers strip it). Icons: Unicode characters or inline `<svg>`. Images: none.
- **GitHub also strips inline `style`**: the mockup then shows as bare text and tables. The styles render in the VS Code preview and in viewers that keep inline HTML styles. If the document will be read on GitHub, tell the user, and offer to also write the mockups to `Mockups_<project>.html`, next to the document, to open in a browser. Link it under each user story.
- **No blank line inside an HTML block** — Markdown ends the block there and breaks the rendering. Indent with spaces.
- **One container per screen**, `max-width:960px`, wrapped so the page never scrolls sideways (`overflow-x:auto` on tables).
- Flat, readable markup with real text, so a non-developer edits a label or a column by search and replace. Repeat the same style values everywhere (one palette, one font stack) instead of inventing new ones per mockup.
- Check the result: open the Markdown preview, every mockup renders, no raw tags, no blank line inside a block.

Building blocks to copy: `references/structure.md` § _HTML mockup_.

## Style checks before reporting

- No "etc.", "handle", "improve", "if needed" — name the thing.
- One user story = one actor, one goal, one benefit. Several goals → split the card and flag it.
- Acceptance criteria are checkable by someone who never read the source.
- Business rules say what is forbidden as well as what is allowed.
- Numbers (counts, limits, defaults) come from a source; otherwise `[Unknown]`.
- No local paths of the author's machine outside _Sources_. No ticket numbers, no group codes.

## Related

- `../requirements-to-tickets/references/extraction.md`, `verification.md` — extraction and code-check methods.
