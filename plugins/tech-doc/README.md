# tech-doc

From requirements to tickets to documentation, as Markdown files. It needs no server, account or configuration. The checks of `technical-analysis` need Python 3.

## Install

```
/plugin marketplace add Marinos33/llm-marketplace
/plugin install tech-doc@marinos33
```

## Planning

Each step produces a file that the next one reads. You validate it before moving on, and you can start at any step.

| Step | Skill | Output |
| --- | --- | --- |
| 1 | `functional-analysis` | User stories, rules and HTML mockups, from requirements in any form (spec, notes, email thread, issue, plain description) |
| 2 | `technical-analysis` | An exploration file (tagged facts, contradictions, questions, decisions), then a clean implementation guide for a feature or a technical project |
| 3 | `requirements-to-tickets` | A ticket document usable with any tracker, checked against the code, grouped and sliced into releases |

## Documentation

- `write-doc`: documents an API, a background job or a web app from its real code, using the bundled templates.
- `mermaid-diagram`: adds, fixes or checks Mermaid diagrams against one set of conventions (colors, shapes, arrows, labels).
- `grill-doc`: challenges an existing document, prints the questions in chat and, on confirmation, adds them to the file in bold.

Agent:
- `technical-writer`: drafts the documentation and the diagrams for `write-doc` and `mermaid-diagram`.

## Use your own template

`write-doc` uses `skills/write-doc/references/templates.md` by default. If the target repository has its own documentation template, give its path when asked: it takes precedence.
