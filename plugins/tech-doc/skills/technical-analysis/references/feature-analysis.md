# Outline of the technical analysis (feature)

For a technical project (migration, repository merge, pipeline, infrastructure), use `project-analysis.md` instead.

Version table (author, version, date) at the top, then the sections below, as `## 1. Title` to `## 13. Title`. Keep all 13: a section that does not apply contains "None."
Sections 1 to 3 form the current state (short). From section 4 on, the document is an implementation guide: each section answers "what do I have to code, where, with which contracts, how do I verify it". The order of sections 4 and 12 follows the build order (work packages).

| # | Section | Expected content |
| --- | --- | --- |
| 1 | Scope, sources, hierarchy | Components created or changed, glossary (business, data, contracts, technical), sources with date and status, rule "the most recent prevails", requirements out of scope with the reason |
| 2 | Imposed technical constraints | Versioned API (versioning rules), interface (UI library, allowed and forbidden components) |
| 3 | Current state and target architecture | **Light.** What exists and is useful to developers, per service touched (a few lines, model file to copy, callers to protect), then target overview (mermaid), technical stack, environments and deployment |
| 4 | Impacted services and changes | Impact matrix; one subsection per service: changes, common conventions, one block per endpoint (route, parameters, body, result model, errors); infra (cache, identity provider, CI/CD) |
| 5 | Data model | ER diagram (mermaid), creation scripts (drafts, stated as not executed), integrity rules, audit, database delivery |
| 6 | API contracts of the new service | Conventions (`problem+json` errors, 400 validation, 409 business rules with `code`), code catalog, endpoint table, one block per endpoint, real-time stream, mapping between endpoints and handlers |
| 7 | Detailed flows | One mermaid sequence diagram per flow, states, error propagation |
| 8 | Algorithms | Computed status, merging and pagination, period, text construction, configuration |
| 9 | Client application | Principles, architecture (mermaid), routes, mapping between need and component (existing or custom), behaviors, HTML mockups per screen and per state, gaps to address |
| 10 | Security, observability, performance, operations | Authentication and authorizations, logs, volumes, operations |
| 11 | Acceptance criteria | Per function (navigation, content, forms, generation…), then per technical component, definition of done. Coverage table: requirement ID of the source, section that covers it |
| 12 | Plan, tests, risks | Work packages, spikes, test strategy, risks (impact, mitigation), checks to run in an environment with their expected result |
| 13 | Sources | Dated list: documents cited by title and date (never by local file path), code paths (repository, class) |

## Endpoint format

Title `### Exx · Name` (or `#### GET /api/v1/…`), then: route and method; parameters (table: name, location, type, required, default, rule); body (JSON example + field table); response (JSON example + model); HTTP codes and business error codes; related business rules.

## Mockups

Fidelity and technical rules: `../../functional-analysis/SKILL.md`, "Mockups". Reuse the mockups of the functional analysis when they exist.

One inline HTML block per screen, plus the useful states (empty, loading, error, outdated, in progress). Readable fixed width, inline styles. Under each mockup: one sentence on what it shows. A table "screen, existing mockup, components to use, to draw or fix" lists the gaps.
