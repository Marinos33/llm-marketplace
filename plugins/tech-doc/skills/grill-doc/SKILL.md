---
name: grill-doc
description: Challenge an existing Markdown document with a relentless set of questions, show them in chat, and add them to the file in bold on confirmation. Use when asked to grill/stress-test/challenge a documentation file, or to review technical documentation critically.
---

# grill-doc

Stress-test an existing document by questioning its content, then leave the
questions both in chat and, if the user agrees, in the file.

## 1. Resolve the document

Take the given file path and read the whole file. If it does not exist, say so
and stop; don't guess a nearby path.

## 2. Grill the content

Be relentless: for every claim, ask "how do you know", "what if this is
wrong", "what breaks this". When the code is available, look the answer up
first and keep only the questions it does not settle.

Focus on:

- Every `⚠️ TO COMPLETE MANUALLY` marker left by `write-doc`: grill those
  first, they're known gaps.
- Unsupported claims: anything stated as fact with no evidence in the document
  (config, code reference, link).
- Versioning table: does the latest row's version/date match what the rest of
  the document describes?
- Manual testing procedure: are the steps concrete enough to execute, or do
  they hand-wave ("test that it works")?
- Missing failure modes: error responses, retry/backoff, what happens when a
  dependency is down. Look for sections that describe only the happy path.

## 3. Show the questions in chat

Print the full list, grouped by section, so the user sees it regardless of
what happens next.

## 4. Offer to add them to the file

Exception: a final technical analysis has no open point. Add the questions to
§5 of its exploration file (`Exploration_<project>.md`) instead.

Ask the user before touching the file. If they agree:

- Read the file again (it may have changed since step 1).
- Add a **"Open questions"** section (create it if missing, append to it
  if it exists) with every question as a **bold** bullet, e.g.
  `- **What happens if the token expires during a call?**`
- Where a question targets one specific spot (e.g. an
  `⚠️ TO COMPLETE MANUALLY` marker), also put the same bold question right
  after that spot. This duplication is intentional.
- Only insert. Never remove or reword existing content.

If the user declines, stop after step 3.

## 5. Report

Give the path of the file if it was updated, or say that nothing was written.
