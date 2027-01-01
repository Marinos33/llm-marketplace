---
name: mermaid-diagram
description: Add, fix, or check a Mermaid diagram in a Markdown document against a fixed set of conventions (color code, shapes, arrows, labels, subgraphs, links). Use when asked to diagram an architecture or a flow, or to review/fix the diagrams of an existing document, outside the full write-doc flow.
user-invocable: true
---

# mermaid-diagram

Thin orchestrator: gather the target, then delegate the diagram work to the
`technical-writer` agent, which owns the full Mermaid convention set. Never
build or judge a diagram yourself.

## 1. Resolve the target

- **Fixing/checking an existing document**: take the given file path. If it
  does not exist, say so and stop; don't guess a nearby path.
- **Building a new diagram**: get the components and the flow from the user or
  from the code (service names, exchanges, and their order), plus the target
  file if there is one.

If the user says where the document is displayed (GitHub, GitLab, a wiki, an
IDE preview), pass it on: some renderers lag behind the latest Mermaid.

## 2. Delegate the draft to the agent

Invoke the `technical-writer` agent (Agent tool,
`subagent_type: "tech-doc:technical-writer"`) with a self-contained prompt:
either the file path ("check/fix every Mermaid diagram in this file against
convention") or the components/flow description ("build a new diagram for this
flow"). Draft only: give no write instruction at this point.

## 3. Show the result

Print the returned diagram(s) in chat. If the agent flagged deviations or
ambiguous block categories, list them and resolve each ambiguous category with
the user before treating the diagram as final.

## 4. Write only on explicit approval

- No target file: stop here, the diagram is the deliverable.
- Target file identified: ask before touching it. On yes, invoke the agent
  again with the approved diagram, the file path, and an explicit write
  instruction. It replaces only the diagram block(s), never the prose around.

## 5. Report

Give the path of the updated file, or say plainly that nothing was written.
