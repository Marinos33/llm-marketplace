# LLM Marketplace

Claude Code plugin marketplace for commit messages, code review, .NET, planning and documentation.

## Add the marketplace

```
/plugin marketplace add Marinos33/llm-marketplace
```

## Install a plugin

```
/plugin install conventional-commits@marinos33
/plugin install fullstack-code-review@marinos33
/plugin install dotnet-modernize@marinos33
/plugin install tech-doc@marinos33
```

## Use the skills in another agent

The [skills CLI](https://skills.sh) installs the skills alone, without the agents that come with a plugin:

```sh
npx skills add Marinos33/llm-marketplace --list
npx skills add Marinos33/llm-marketplace --skill commit-message
```

## Plugins

| Plugin | Description |
| --- | --- |
| [conventional-commits](plugins/conventional-commits) | Writes commit messages that follow the [Conventional Commits](https://www.conventionalcommits.org) specification from your staged changes. Skill: `commit-message` (`/conventional-commits:commit-message`). |
| [fullstack-code-review](plugins/fullstack-code-review) | One review workflow for .NET, Angular, React, Vue, Node, Python, PHP, Java/Kotlin, Android, Go and Rust: detect the stack, review, report, then on request place TODOs, write the review document or fix the findings in a tested loop. Other stacks are reported but not reviewed. Skill: `review` (`/fullstack-code-review:review [scope] [report, document or fix]`). Agents: one per stack (`dotnet-engineer`, `react-engineer`, `python-engineer`...), each with a read-only review mode and an implement mode, plus `review-doc-filler`. |
| [dotnet-modernize](plugins/dotnet-modernize) | Write, review and modernize C# for the .NET version the project targets. Detects the target framework and C# version, applies only the features available there (up to C# 14 / .NET 10 and C# 15 / .NET 11), and gives the fallback for newer ones. Skill: `modernize` (`/dotnet-modernize:modernize`). |
| [tech-doc](plugins/tech-doc) | From requirements to tickets to documentation, as Markdown files, no external service. Planning skills: `functional-analysis` (requirements in any form → user stories, HTML mockups), `technical-analysis` (exploration, then a clean implementation guide), `requirements-to-tickets` (staged, gated process to a validated ticket document, for any tracker). Documentation skills: `write-doc` (documents an API, background job or web app from its code), `mermaid-diagram` (adds, fixes or checks diagrams), `grill-doc` (challenges an existing document). Agent: `technical-writer`. See its [README](plugins/tech-doc/README.md). |

## Adding a new plugin

1. Create `plugins/<plugin-name>/.claude-plugin/plugin.json` (only `name` is required). Set `version` there and nowhere else, and change it at each release: installed copies only update when it changes.
2. Drop `agents/`, `commands/`, `skills/` under that same plugin directory — auto-discovered by convention.
3. Register it in [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json) with a `name`, `source` (relative path), and `description`.

## License

[MIT](LICENSE)
