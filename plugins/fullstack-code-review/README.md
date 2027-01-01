# fullstack-code-review

One code review workflow for .NET, Angular, React, Vue, Node, Python, PHP, Java/Kotlin, Android, Go and Rust. It detects the stacks in scope and reviews each one with its own agent. Other stacks are reported but not reviewed.

## Install

```
/plugin marketplace add Marinos33/llm-marketplace
/plugin install fullstack-code-review@marinos33
```

## Use

```
/fullstack-code-review:review [branch | diff | folder | codebase] [report | document | fix]
```

| Mode | Result |
| --- | --- |
| none | Reports the verified findings, then asks what to do next |
| `report` | Reports the findings and stops |
| `document` | Also places `TODO` comments in the code and writes a review document in `docs/reviews/` |
| `fix` | Also fixes the findings, with a test for each one, then reviews the fixes again (3 loops at most before asking you) |

## What it does to your repository

- Every mode runs your project's build and tests, so use it on code you trust.
- `document` and `fix` edit files in your working tree. The review itself is read-only by instruction: the agents hold edit tools, and the workflow checks that nothing changed.
- It asks before fixing on a branch, and never pushes or switches branches without your go-ahead.

## License

[MIT](../../LICENSE)
