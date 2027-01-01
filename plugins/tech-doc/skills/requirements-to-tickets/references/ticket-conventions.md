# Ticket conventions and creation

Conventions vary per organization and per project, and getting them wrong scales badly — ten tickets with the wrong prefix or the wrong status is ten manual corrections plus a confused team. **Confirm, do not infer.**

## Reuse the previous release first

If `planning/` already holds a tickets document from an earlier release (prefix, reference links, status, priority, project routing), read it first. Then ask **one** confirmation question — "same conventions as <doc>?" — and only ask the table below for the points that differ. Do not re-ask seven questions the previous document already answers.

## Confirm with the user before writing stage 4

Ask about these explicitly. Each one changes the document, not just the creation step:

| Question | Why it matters |
|---|---|
| **Which project(s) or board(s)?** And the routing rule when a ticket touches several codebases. | Decides which section a ticket lands in, and the recap table. |
| **Issue type** — Task, Story, Epic? Any hierarchy? | Decides granularity. A flat set of Tasks and an Epic/Story tree are different documents. |
| **Granularity** — one group per ticket, or one requirement per ticket? | The single biggest structural choice. Default to one group per ticket, but confirm. |
| **Title convention** — prefix, release name, casing? | Cheap to apply consistently, tedious to fix afterwards. |
| **Required links** — reference document, mockups, specs? | Tickets must be self-sufficient; links are the fallback, not the content. |
| **Version / sprint / assignee / status / priority at creation?** | Instance-specific and easy to get wrong. See below. |
| **Blocking links** — should dependencies be posted as issue links? | Changes creation order: dependencies first. |

## Verify against the live instance, not from memory

When a tool gives access to the tracker (connector or CLI), check rather than assume. Without access, ask the user for a sample ticket and the exact values. Precedent in the target project beats any convention someone half-remembers.

**Do it before writing stage 4, not at creation.** Read at least one ticket from the previous release and copy its issue type, priority, labels, status and description format. What to collect:

| Need | Where to find it |
|---|---|
| Project identifiers | List of projects or repositories |
| Issue type names, required fields | Project settings or metadata |
| Precedent ticket (type, priority, labels, format) | A ticket of the previous release |
| Accepted statuses | Workflow of the target project |
| Link type names | Links of an existing ticket |

If a read fails (no access, tool unavailable), do not leave a silent "unverified". Put a banner at the top of the stage 4 document — **"Creation blocked until type / priority / status are verified"** — and list each unverified value.

- **Projects exist and the keys are right.** A project's key and its display name differ (key `APP`, name `My Application`). Use the key.
- **Issue type name as that project spells it.** Localized instances use translated type names instead of `Task`. The name must match the project's own metadata.
- **Status values.** A workflow status is not the same thing as a sprint or a board column. If the team says "put it in Next Sprint", find out whether that is a workflow **status** or the Agile **Sprint** field — they are different fields with different APIs, and the phrase is ambiguous in exactly the same way in every organization.
- **Priority values.** Often *not* localized even when statuses are. Check an existing issue and copy the literal name.
- **Title precedent.** Search the target projects for previous releases' tickets. If earlier tickets read `Product 2.3 - ...`, the convention is established and the user's proposed prefix is likely deliberate rather than a slip.

Availability of a status in one project does not imply availability in another — workflows are per-project. If you cannot confirm a value for a given project, say so and let the user decide rather than guessing at creation time.

**A search returning zero results is not proof a value is unavailable.** A filter on a status can legitimately return nothing simply because no current issue is in that state. To enumerate what a project actually accepts, read the project's issue-type metadata or the transitions available on an existing issue of that type.

## Creation order

Tickets that cite each other lack keys at creation: create all with a provisional description, then edit with the real keys (SKILL.md, stage 5). Create one test ticket first to check how bold and tables render, and that **Tasks** appears as tickable checkboxes when the tracker supports them. Verify status and priority on the **target** project, not a neighbouring one.

1. **Tickets with no dependencies first**, then their dependents. Each ticket's links can then be posted as soon as it is created. Only the descriptions need the second pass, to replace provisional references with real keys.
2. **Post the links** declared in the document — `blocks` / `is blocked by`. Check the link type names the instance uses; they are configurable.
3. **Write the created keys back into the document**, with the date. That document becomes the map between the source and the tickets, and it is the only thing that survives the sprint.

## When creation fails

Stop and report. Do not work around a rejected field.

A ticket created without a field the team relies on looks correct in the list and is invisible until someone filters by it. If a status cannot be set at creation, say so and ask whether to create then transition, or hold. If a link type does not exist, report the name it rejected — the instance's own vocabulary is the answer.

## Writing a self-sufficient ticket

The test: **a developer who cannot open the reference document must be able to do the work.** This is not a stylistic preference — it is the difference between a ticket that gets implemented and one that gets implemented wrong by whoever could not find the document, or found the wrong version of it.

The body carries **six sections, always** (the full template is in SKILL.md, stage 4). Write them clear, precise and concise: simple unambiguous vocabulary, exact names, short sentences, nothing the developer does not need.

| Section | What it answers | Failure when missing |
|---|---|---|
| **Context** | Why this exists, what the code looks like today | The developer re-derives the situation, or re-does an investigation already done |
| **Scope — services to change** | Which codebases, services, APIs, apps are touched | Coordination discovered mid-work; estimates that ignore half the repos |
| **Tasks** | The concrete work as one checklist — endpoints, components, migrations | Interpretation gaps; progress invisible; steps forgotten |
| **Closing conditions** | When it is done | Closed subjectively, reopened later |
| **Dependencies** | What blocks this | Started in the wrong order, then blocked |
| **Documents, references and useful links** | Where to check the intent | Guessing at the target screen or behaviour |

Two notes on the ones most often skipped:

**Scope must be its own section, not a sentence inside the context.** It is read *before* the work starts, to decide who to coordinate with and how many pipelines are involved — and it is the field that exposes a wrong estimate early. A ticket whose scope lists an API, an app and a shared library is not S, whatever its description implies. Also say when a service is deliberately **not** touched, if a reader could reasonably expect it to be: an absent mention reads as an omission, not as a decision.

**Closing conditions must be checkable by someone other than the author.** "Zero occurrences of the old term in code and UI" can be confirmed; "vocabulary is consistent" needs the author present to adjudicate, which defeats the purpose.

Deep-link mockups to the specific page or state rather than the site root. A reviewer who has to hunt for the screen will guess, and guessing is exactly what the mockup existed to prevent.

## Recording the result

Once created, update the stage 4 document: created keys, date, and confirmation that links were posted. Keep the document as the reference — it holds the reasoning that the tickets themselves compress away, and it is what the next release's planning starts from.
