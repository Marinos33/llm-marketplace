# conventional-commits

Writes a commit message that follows the [Conventional Commits](https://www.conventionalcommits.org) specification, from your staged changes and the style of your last commits.

## Install

```
/plugin marketplace add Marinos33/llm-marketplace
/plugin install conventional-commits@marinos33
```

## Use

Stage your changes, then run:

```
/conventional-commits:commit-message [scope or context to mention]
```

The skill reads `git diff --cached`, picks the type and scope, and shows the message. It never stages files, and only commits if you ask for it.

## License

[MIT](../../LICENSE)
