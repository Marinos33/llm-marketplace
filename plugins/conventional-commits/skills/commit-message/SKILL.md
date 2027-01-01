---
name: commit-message
description: Write a commit message that follows the Conventional Commits specification from the staged changes. Use when the user asks for a commit message, wants to commit, or asks to describe what changed.
argument-hint: "[optional: scope or context to mention]"
---

# Conventional commit message

Extra context from the user, if any: $ARGUMENTS

## Steps

1. Read the staged changes with `git diff --cached`. If nothing is staged, say so and stop: do not stage files yourself.
2. Look at the last commits with `git log -10 --format=%s` to match the project's existing scopes and tone.
3. Pick the type that describes the change as a whole:
   - `feat`: a new feature for the user
   - `fix`: a bug fix
   - `refactor`: a code change that neither fixes a bug nor adds a feature
   - `perf`: a performance improvement
   - `revert`: reverts an earlier commit; give its hash in the footer (`Refs: <hash>`)
   - `docs`, `test`, `build`, `ci`, `style`, `chore`: changes limited to that area
4. Write the message:
   - Header: `type(scope): summary`, scope optional, with `!` before the colon for a breaking change (`feat(api)!: ...`), summary in the imperative mood, lower case, no final period, 72 characters at most.
   - Body (when the change is not obvious): what changed and why, wrapped at 72 characters, as short bullet points when there are several changes.
   - Footer: `BREAKING CHANGE: ...` when the change breaks a public API or behavior (always with the `!`), and issue references such as `Refs #123` when the user gave one.
5. Show the message in a code block. Only run `git commit` if the user asked you to commit.

## Example

```text
feat(auth): add refresh token rotation

- Issue a new refresh token on every refresh and revoke the previous one
- Reject reused refresh tokens to detect token theft

Refs #42
```
