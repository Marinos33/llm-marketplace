---
name: review
description: Complete code review workflow for .NET, Angular, React, Vue, Node, Python, PHP, Java/Kotlin, Android, Go and Rust. Detects the stack, reviews with the matching agents, reports verified findings, then on request places `// TODO:` comments, writes the review document, or fixes the findings in a tested loop. Use when the user asks to review code, a branch, a PR or a diff, to review and fix, to place review TODOs, or to fill or generate the review document from existing TODOs.
argument-hint: "[branch | diff | folder | codebase] [report | document | fix]"
---

# Review

One workflow: scope → stack → review → report → choice → document and/or fix.

Request: $ARGUMENTS

## Where to start and stop

| The request asks for | Steps |
| --- | --- |
| A review, nothing more | 1-5: report, then ask what to do next |
| `report`: only the findings | 1-4 |
| `document`: a review with TODOs and/or a review document | 1-4, then 6 |
| `fix`: review and fix | 1-4, then 7 |
| Both a document and fixes | 1-4, 6, then 7 |
| A document from the TODOs already in the code ("fill the review doc") | 1, then the document part of step 6 only |

Never edit code before step 6 or 7, and only enter those steps if the request or the answer in step 5 asks for it.

## 1. Scope

- Confirm the repository and state the branch (`git branch --show-current`). For a branch review, also state the base branch and whether the branch is already merged.
- Use the scope given in the request. If there is none, use the uncommitted changes (staged, unstaged and new files). If there are none, use the branch diff against its base. If the branch is the base branch itself, ask once which scope to use.

## 2. Stack

Read [references/stack-detection.md](references/stack-detection.md) and apply it to the files in scope. It gives the agent, build and test commands of each stack. State the result before continuing.

If several repos are in scope, run the next steps once per repo, independently.

## 3. Review

- Start the agent of each supported stack in scope in **review mode**, in parallel, each on its own files. Tell it to look for:
  - functional bugs, unhandled null paths and exceptions, security problems,
  - missing tests for the business logic touched,
  - race conditions, resource and subscription leaks, architecture violations,
  - front end and mobile: missing translation keys or hardcoded strings in an i18n project,
  - the other points of its own checklist, but no formatting or cosmetic naming nits.
- The agents can edit files, so take a fingerprint of the working tree before and after, from the repo root, and compare the two. `git status` is not enough: it prints the same thing when a file that was already modified changes again.

  ```bash
  { git diff HEAD; git ls-files -o --exclude-standard -z | xargs -0 -r sha256sum; } | sha256sum
  ```

  If a review changed anything, tell the user and do not revert it yourself.
- Check every finding against the code yourself, and drop those you cannot confirm.
- List the TODOs already in the files in scope: `git grep -nIiE --untracked '(//|#|<!--|\{\{--|/\*|@\*)[[:space:]]*TODO' -- <files in scope>` (it skips ignored folders such as `node_modules` and `bin`). Mark the obsolete ones.

## 4. Report

Give one numbered list for all stacks, ranked by severity (Critical, Major, Minor), each with `file:line`, its stack and a suggested fix. Convert the agents' markers: Must Fix is Critical for a security problem, data loss or a crash in production, otherwise Major; Should Improve is Major if it causes wrong behavior, otherwise Minor; Consider is Minor. Then list the existing TODOs, and the files skipped because their stack has no agent.

## 5. Choice

If the request did not already say what to do next, ask with `AskUserQuestion`: fix all, fix some (which ones), place TODOs and write the document, or stop. Do not edit anything before the answer.

## 6. TODOs and document

**Place the TODOs.** For each confirmed finding, insert a line just above the faulty line, in the source file itself:

```
// TODO: <factual description of the problem, in English>
```

- Use the comment syntax of the file: `//` in C#, TypeScript, JavaScript, Java, Kotlin, Go, Rust, PHP and SCSS, `/* TODO: ... */` in CSS, `# TODO:` in Python, YAML and Dockerfiles.
- In markup, put it above the element, never inside a tag: `{/* TODO: ... */}` between JSX tags (`//` there is displayed as text), `<!-- TODO: ... -->` in HTML, XML and Vue or Angular templates, `@* TODO: ... *@` in Razor, `{{-- TODO: ... --}}` in Blade, `{# TODO: ... #}` in Twig and Jinja.
- JSON has no comments: place the TODO where the value is used (e.g. above the template line that uses a missing translation key).
- A missing test has no faulty line: put its TODO above the untested method. The document only contains problems that have a TODO.
- One TODO per problem, 3 lines maximum. Do not repeat a problem that a valid TODO already describes.

**Check the build.** Run the build and the affected tests of each stack in scope. Report the actual pass and fail counts per stack, never "the tests pass". Report a failure as it is.

**Write the document.** Delegate to the `fullstack-code-review:review-doc-filler` agent. Give it the target path (`docs/reviews/review-<yyyy-MM-dd>.md` in the repo unless the user gave one), the branch, the project name, the files in scope, the findings of step 4 with their severity, and the TODOs marked obsolete in step 3, to leave out. For a document made from TODOs already in the code, there are no findings to give, and the scope is the whole repo unless the user gave one. It documents only the TODOs really present in the code: do not scan them or write the document yourself, and never add a TODO just to fill a section.

## 7. Fix loop

Write the findings to fix to `review-fix-loop.md` at the repo root, ranked by severity, with `file:line` and stack. If that file already exists and does not come from an earlier loop, use another name. Never write to or delete a `REVIEW.md`: it can belong to the project. The file tracks the loop and is not the review document of step 6.

Before the first fix, once per repo:

- **Branch.** State the current branch. If the user has not already said to fix on it, ask once. Then write in every implement mode prompt: "The user confirmed branch `<name>`". Without it, the agents stop on `main`.
- **Baseline.** Run the final build and the full test suite of each stack in scope, and note the warnings, lint errors and failing tests that already exist in the tracking file. They do not block the loop: only new ones do. List them in the final report.

Then:

1. For each finding, in order:
   - Write or update a test that fails because of the issue.
   - Fix the issue. For multi-file fixes, use the agent of the finding's stack in **implement mode**.
   - Run the build and the affected tests of that stack. If the fix changes an API contract used by another stack, build and test both.
   - Mark the finding fixed only when both pass (apart from the failures in the baseline), and remove its `TODO` if there is one.
2. When every finding is closed, run the final build and the full test suite of each stack in scope, and compare them with the baseline.
3. Review the changes made by the fixes, with the agent of each stack touched, in **review mode**. Always start a new one: the agent that wrote a fix never reviews it. Look for bugs, security problems and regressions they introduced; ignore style nits. If there are any, start again from 1.
   - **Hard cap: 3 loops per repo.** State "loop N/3" at each re-review.
   - After the 3rd loop, if findings remain, ask with `AskUserQuestion` (continue / stop) and list them. Ask again before every additional loop.
4. Stop when the re-review is clean and the final build and full test suite of every stack in scope show nothing new compared with the baseline, or when the user declines another loop. Delete the tracking file you created once clean; otherwise keep it with the remaining findings.

If the user chose only some findings, leave the others alone and list them at the end.

## Final report

List the files changed, the findings fixed and remaining, the exact pass counts per stack (e.g. ".NET 160/160, Angular 84/84"), what was not verified, and the stacks that were skipped.
