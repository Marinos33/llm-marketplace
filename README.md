# LLM Marketplace

A plugin marketplace for [Claude Code](https://code.claude.com) and other LLM coding agents: skills, commands and workflows I use for day-to-day development, packaged so anyone can install them.

## Install

Add the marketplace once:

```bash
/plugin marketplace add Marinos33/llm-marketplace
```

Then install any plugin from it:

```bash
/plugin install conventional-commits@marinos33
```

## Plugins

| Plugin | What it does |
| --- | --- |
| [conventional-commits](plugins/conventional-commits) | Writes commit messages that follow the [Conventional Commits](https://www.conventionalcommits.org) specification from your staged changes. |

More plugins will be added over time.

## Structure

```text
.claude-plugin/marketplace.json   # marketplace catalog
plugins/<plugin>/
  .claude-plugin/plugin.json      # plugin manifest
  skills/<skill>/SKILL.md         # skills shipped by the plugin
```

## License

[MIT](LICENSE)
