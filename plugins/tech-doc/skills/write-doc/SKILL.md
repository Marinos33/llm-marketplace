---
name: write-doc
description: Write the technical documentation of a service (API, background job, or web app) as a Markdown file, from its real code and a fixed template. Use when asked to document a service, write technical documentation for a service/API/background job/web app, or update an existing one.
---

# write-doc

Orchestrate the technical documentation of one service: gather what only the
user can provide, confirm the destination file, then hand the
`technical-writer` agent one self-contained instruction to draft and write it.
This skill holds every step that talks to the user; the agent cannot ask
questions.

## 1. Identify the service type and repo

Ask (unless already stated):
- is the service an **API**, a **background job**, or a **web app**?
- the repo path, if not obvious from context.

## 2. Choose the template and the destination

- **Template**: if the repo has its own documentation template, use it.
  Otherwise use [references/templates.md](references/templates.md).
- **Destination**: follow the repo's existing documentation folder. If there
  is none, propose `docs/<service-slug>.md`.

If the destination file exists, this is an update: read it in full, its
content must be merged (Versioning table, existing diagrams, manual edits).

Show the proposed path and whether it is a creation or an update. For an
update, get an explicit yes before step 4.

## 3. Versioning info

Ask the user for:
- **developer**: real name of whoever did the work (never default to
  "Claude" or leave blank);
- **version**: the version being documented;
- **production release date**.

## 4. Delegate to the agent

Invoke the `technical-writer` agent (Agent tool,
`subagent_type: "tech-doc:technical-writer"`) with a self-contained prompt
containing:
- service type, repo path, and the absolute path of the template file;
- creation, or update with the existing file's path;
- the developer/version/date values from step 3;
- an explicit write instruction with the confirmed destination path.

The agent returns the path written and the gap list (every
`⚠️ TO COMPLETE MANUALLY` item). If something looks wrong, re-run it with
a corrected prompt rather than rewriting its facts yourself.

## 5. Link it from the README

Offer to add a "Documentation" link to the new file in the service repo's
`README.md`. Show the exact diff and get an explicit yes before writing. If
declined or no README exists, skip it and say so.

## 6. Report the path and the gaps

Last message of the run, always:

1. If the gap list is non-empty, lead with it: a `⚠️ MANUAL COMPLETION NEEDED`
   block listing every item and its section. If it is empty, say "no manual
   follow-up needed".
2. Then the path of the file created or updated.
